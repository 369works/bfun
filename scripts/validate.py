#!/usr/bin/env python3
"""
validate.py — Validador determinista de bóvedas Obsidian.

Lee vault.config.yaml en la raíz de la bóveda y ejecuta los chequeos
que el manifiesto habilite. El mismo script sirve para todas las bóvedas.

Uso:
    python scripts/validate.py [--root RUTA] [--write-report] [--diff-base REF]

    --root         Raíz de la bóveda (default: directorio padre de scripts/)
    --write-report Escribe la nota de salud definida en report.health_note
    --diff-base    Ref de git contra el cual verificar never_delete_fields
                   (en CI: origin/main~1 o github.event.before)

Salida: reporte en consola + exit code 1 si hay errores (nivel según fail_on).
Dependencias: pyyaml
"""

import argparse
import fnmatch
import re
import subprocess
import sys
import unicodedata
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: falta pyyaml. Instala con: pip install pyyaml")
    sys.exit(2)

FM_DELIM = re.compile(r"^---\s*$")
WIKILINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
FENCE = re.compile(r"^(```|~~~).*?^\1", re.MULTILINE | re.DOTALL)
INLINE_CODE = re.compile(r"`[^`\n]*`")
ATTACHMENT_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".pdf", ".mp3", ".mp4",
    ".wav", ".mov", ".zip", ".csv", ".xlsx", ".docx",
}


def strip_code(body: str) -> str:
    """Quita bloques ``` y code spans `...` para no confundir sintaxis de
    código (ej. Mermaid `[["texto"]]`) o ejemplos documentales con wikilinks reales."""
    body = FENCE.sub("", body or "")
    body = INLINE_CODE.sub("", body)
    return body


# ---------------------------------------------------------------- helpers
class Issue:
    def __init__(self, level, path, rule, msg):
        self.level = level  # "error" | "warning"
        self.path = path
        self.rule = rule
        self.msg = msg

    def __str__(self):
        icon = "❌" if self.level == "error" else "⚠️"
        return f"{icon} [{self.rule}] {self.path}: {self.msg}"


def load_config(root: Path) -> dict:
    cfg_path = root / "vault.config.yaml"
    if not cfg_path.exists():
        print(f"ERROR: no existe {cfg_path}")
        sys.exit(2)
    with open(cfg_path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def is_excluded(rel: str, patterns) -> bool:
    rel_posix = rel.replace("\\", "/")
    for pat in patterns or []:
        if fnmatch.fnmatch(rel_posix, pat) or rel_posix.startswith(pat.rstrip("*/") + "/"):
            return True
    return False


def parse_frontmatter(text: str):
    """Devuelve (frontmatter_dict | None, error | None, body)."""
    lines = text.splitlines()
    if not lines or not FM_DELIM.match(lines[0]):
        return None, None, text  # sin frontmatter
    for i in range(1, len(lines)):
        if FM_DELIM.match(lines[i]):
            raw = "\n".join(lines[1:i])
            body = "\n".join(lines[i + 1:])
            try:
                fm = yaml.safe_load(raw)
                if not isinstance(fm, dict):
                    return None, "frontmatter no es un mapeo YAML", body
                return fm, None, body
            except yaml.YAMLError as e:
                return None, f"YAML inválido: {e}", body
    return None, "frontmatter sin cierre '---'", text


def has_accents(name: str) -> bool:
    nfkd = unicodedata.normalize("NFKD", name)
    return any(unicodedata.combining(c) for c in nfkd) or "ñ" in name.lower()


def as_date(v):
    if isinstance(v, date):
        return v
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, str):
        try:
            return datetime.strptime(v.strip(), "%Y-%m-%d").date()
        except ValueError:
            return None
    return None


# ---------------------------------------------------------------- checks
def collect_notes(root: Path, cfg):
    excl = (cfg.get("filenames", {}).get("exclude") or []) + [".git/**", ".obsidian/**", ".trash/**"]
    notes = []
    for p in root.rglob("*.md"):
        rel = str(p.relative_to(root))
        if is_excluded(rel, excl):
            continue
        notes.append((rel, p))
    return sorted(notes)


def collect_all_files(root: Path, cfg):
    """Todos los archivos de la bóveda (notas + adjuntos), para resolver
    embeds tipo ![[imagen.png]] que Obsidian busca por nombre en todo el árbol."""
    excl = [".git/**", ".obsidian/**", ".trash/**"]
    files = []
    for p in root.rglob("*"):
        if p.is_dir():
            continue
        rel = str(p.relative_to(root))
        if is_excluded(rel, excl):
            continue
        files.append((rel, p))
    return sorted(files)


def build_resolve_index(all_files):
    """Mapa (clave en minúscula) -> [rutas relativas] para resolver wikilinks
    tal como lo hace Obsidian: por nombre de archivo (con o sin extensión
    para notas .md) o por ruta relativa completa (para desambiguar cuando el
    autor escribió 'Carpeta/Sub/Nombre')."""
    idx = defaultdict(list)
    for rel, _p in all_files:
        rel_posix = rel.replace("\\", "/")
        name = Path(rel).name
        keys = {rel_posix.lower(), name.lower()}
        if Path(rel).suffix.lower() == ".md":
            keys.add(Path(rel).stem.lower())
            keys.add(rel_posix[: -len(".md")].lower())
        for k in keys:
            if rel_posix not in idx[k]:
                idx[k].append(rel_posix)
    return idx


def resolve_link(target: str, resolve_index) -> bool:
    t = target.strip().lstrip("./").replace("\\", "/")
    if not t:
        return False
    candidates = {t.lower(), Path(t).name.lower()}
    return any(c in resolve_index for c in candidates)


def check_structure(root: Path, cfg, issues):
    st = cfg.get("structure", {}) or {}
    for folder in st.get("required_folders") or []:
        if not (root / folder).is_dir():
            issues.append(Issue("error", folder, "structure", "carpeta obligatoria ausente"))
    for f in st.get("required_files") or []:
        if not (root / f).is_file():
            issues.append(Issue("error", f, "structure", "archivo raíz obligatorio ausente"))


def check_vault_name(root: Path, cfg, issues):
    """El nombre de la bóveda sigue la convención `369w-vault-<cliente>`
    (vault.name_pattern). El nombre del directorio de trabajo debe coincidir:
    en GitHub Actions el checkout se llama igual que el repo."""
    v = cfg.get("vault", {}) or {}
    pattern = v.get("name_pattern")
    name = v.get("name")
    if not pattern:
        return
    if not name or not re.match(pattern, str(name)):
        issues.append(Issue("error", "vault.config.yaml", "vault-name",
                            f"vault.name '{name}' no cumple {pattern} "
                            f"(formato: 369w-vault-<nombre-cliente>, minúsculas, sin tildes)"))
        return
    if root.resolve().name != name:
        issues.append(Issue("warning", "vault.config.yaml", "vault-name",
                            f"el directorio '{root.resolve().name}' no coincide con vault.name '{name}'"))


def check_fm_order(rel, fm, order_cfg, issues):
    """Las claves del frontmatter deben seguir el orden canónico
    (frontmatter.order.fields). Claves no listadas van al final."""
    fields = order_cfg.get("fields") or []
    if not fields:
        return
    level = order_cfg.get("level", "error")
    rank = {f: i for i, f in enumerate(fields)}
    keys = list(fm.keys())
    expected = sorted(keys, key=lambda k: rank.get(k, len(fields)))  # sorted es estable
    if keys != expected:
        issues.append(Issue(level, rel, "fm-order",
                            "frontmatter fuera de orden. Esperado: " + ", ".join(expected)))


def check_filenames(notes, cfg, issues):
    fn = cfg.get("filenames", {}) or {}
    forbid = fn.get("forbid_chars")
    rx = re.compile(forbid) if forbid else None
    for rel, _ in notes:
        name = Path(rel).name
        if fn.get("forbid_accents") and has_accents(name):
            issues.append(Issue("error", rel, "filename", "nombre con tildes/ñ"))
        if rx and rx.search(name):
            issues.append(Issue("error", rel, "filename", "caracter prohibido en el nombre"))


def check_notes(root, notes, cfg, issues):
    fm_cfg = cfg.get("frontmatter", {}) or {}
    uid_cfg = cfg.get("uid", {}) or {}
    ver = fm_cfg.get("verification", {}) or {}
    conf = fm_cfg.get("confidentiality", {}) or {}
    links_cfg = cfg.get("links", {}) or {}
    uid_rx = re.compile(uid_cfg.get("pattern", ".*"))
    pid_rx = re.compile(cfg.get("projects", {}).get("pid_pattern") or ".*")

    fm_exclude = fm_cfg.get("no_validar") or []
    uids = defaultdict(list)
    parsed = {}

    for rel, p in notes:
        text = p.read_text(encoding="utf-8-sig", errors="replace")
        fm, err, body = parse_frontmatter(text)
        parsed[rel] = (fm, body)
        if is_excluded(rel, fm_exclude) or Path(rel).name in fm_exclude:
            continue  # exenta de validación de frontmatter
        if err:
            issues.append(Issue("error", rel, "frontmatter", err))
            continue
        if fm is None:
            issues.append(Issue("error", rel, "frontmatter", "nota sin frontmatter"))
            continue

        # obligatorios
        for field in fm_cfg.get("required") or []:
            if field == "uid" and not uid_cfg.get("required", True):
                continue
            if field not in fm or fm[field] in (None, ""):
                issues.append(Issue("error", rel, "required", f"falta campo '{field}'"))

        # orden canónico de claves
        check_fm_order(rel, fm, fm_cfg.get("order") or {}, issues)

        # enums
        for field, allowed in (fm_cfg.get("enums") or {}).items():
            if field in fm and fm[field] is not None and fm[field] not in allowed:
                issues.append(Issue("error", rel, "enum",
                                    f"'{field}: {fm[field]}' no está en {allowed}"))

        # uid
        uid = fm.get("uid")
        if uid is not None:
            if not uid_rx.match(str(uid)):
                issues.append(Issue("error", rel, "uid", f"uid '{uid}' no cumple patrón"))
            uids[str(uid)].append(rel)

        # pid
        if fm.get("pid") and not pid_rx.match(str(fm["pid"])):
            issues.append(Issue("error", rel, "pid", f"pid '{fm['pid']}' no cumple patrón"))

        # fechas
        c, u = as_date(fm.get("created")), as_date(fm.get("updated"))
        if fm.get("created") and c is None:
            issues.append(Issue("error", rel, "date", "created no es YYYY-MM-DD"))
        if fm.get("updated") and u is None:
            issues.append(Issue("error", rel, "date", "updated no es YYYY-MM-DD"))
        if c and u and u < c:
            issues.append(Issue("error", rel, "date", "updated anterior a created"))

        # condicionales por ruta
        for cond in fm_cfg.get("conditional") or []:
            if rel.replace("\\", "/").startswith(cond.get("path", "")):
                t = cond.get("applies_to_type")
                if t and fm.get("type") != t:
                    continue
                # `when: {field: X, equals: Y}` restringe la regla a notas
                # cuyo frontmatter cumpla la condición (ej. status: active).
                when = cond.get("when") or {}
                if when and fm.get(when.get("field")) != when.get("equals"):
                    continue
                ctx = cond["path"] + (
                    f" cuando {when.get('field')}: {when.get('equals')}" if when else ""
                )
                for field in cond.get("required") or []:
                    if field not in fm:
                        issues.append(Issue("error", rel, "conditional",
                                            f"falta '{field}' (obligatorio en {ctx})"))
                for field in cond.get("required_nonempty") or []:
                    if fm.get(field) in (None, "", []):
                        issues.append(Issue("error", rel, "conditional",
                                            f"'{field}' ausente o vacío (obligatorio en {ctx})"))

        # confidencialidad
        if conf.get("required"):
            cf = conf.get("field", "confidentiality")
            if cf not in fm:
                issues.append(Issue("error", rel, "confidentiality", f"falta '{cf}'"))
            elif conf.get("values") and fm[cf] not in conf["values"]:
                issues.append(Issue("error", rel, "confidentiality",
                                    f"'{cf}: {fm[cf]}' no está en {conf['values']}"))

        # verificabilidad (BC)
        if ver.get("enabled") and rel.replace("\\", "/").startswith(ver.get("scope_path", "")):
            if fm.get("verificado") is True and ver.get("verified_requires_sources"):
                if not fm.get("fuentes"):
                    issues.append(Issue("error", rel, "verification",
                                        "verificado: true sin 'fuentes' en frontmatter"))
            if fm.get("maturity") == "mature" and ver.get("mature_requires_verified"):
                if fm.get("verificado") is not True:
                    issues.append(Issue("error", rel, "verification",
                                        "maturity: mature exige verificado: true"))
            sec = ver.get("required_section")
            if sec and sec not in body:
                issues.append(Issue("warning", rel, "verification",
                                    f"falta sección '{sec}'"))

        # sección Relacionado
        req_sec = links_cfg.get("required_related_section")
        if (req_sec and fm.get("type") in (links_cfg.get("related_section_scope") or [])
                and fm.get("status") not in (None, "to-triage")
                and not is_excluded(rel, links_cfg.get("exclude"))):
            if req_sec not in body:
                issues.append(Issue("warning", rel, "related",
                                    f"falta sección '{req_sec}'"))

    # uid duplicados
    if uid_cfg.get("unique", True):
        for uid, paths in uids.items():
            if uid and len(paths) > 1:
                issues.append(Issue("error", "; ".join(paths), "uid",
                                    f"uid duplicado '{uid}'"))

    # wikilinks rotos (resuelve por nombre de archivo o por ruta completa,
    # incluye adjuntos no-.md, e ignora bloques de código/inline code donde
    # `[[...]]` suele ser sintaxis de ejemplo o de otro lenguaje, ej. Mermaid)
    if links_cfg.get("check_broken_wikilinks"):
        all_files = collect_all_files(root, cfg)
        resolve_index = build_resolve_index(all_files)
        for rel, (fm, body) in parsed.items():
            if is_excluded(rel, links_cfg.get("exclude")):
                continue
            clean_body = strip_code(body or "").replace("\\|", "|")
            for m in WIKILINK.finditer(clean_body):
                target = m.group(1).strip()
                if target and not resolve_link(target, resolve_index):
                    issues.append(Issue("warning", rel, "link",
                                        f"wikilink roto: [[{target}]]"))


def check_duplicate_titles(notes, cfg, issues):
    """Dos notas con el mismo nombre de archivo (stem) en carpetas distintas
    hacen que un wikilink por título corto ([[Nombre]]) sea ambiguo — Obsidian
    resuelve a una de las dos sin avisar, lo cual es un riesgo real para el
    grafo/RAG (que indexa por uid, pero los humanos enlazan por título)."""
    st = cfg.get("structure", {}) or {}
    repeatable = st.get("repeatable_filenames") or []
    by_stem = defaultdict(list)
    for rel, _p in notes:
        name = Path(rel).name
        if any(fnmatch.fnmatch(name, pat) for pat in repeatable):
            continue  # nombre repetible por convención (ej. AGENTS.md por proyecto)
        by_stem[Path(rel).stem.lower()].append(rel)
    for stem, paths in by_stem.items():
        if len(paths) > 1:
            issues.append(Issue("warning", "; ".join(sorted(paths)), "duplicate-title",
                                f"título de nota duplicado '{stem}' — un wikilink "
                                f"[[{stem}]] por nombre corto sería ambiguo"))


def check_duplicate_business_ids(notes, cfg, issues):
    """Dos notas con el mismo ID de negocio (ej. `id: BLK-12` repetido) generan
    ambiguedad real: campos como `bloquea`/`cierra_con` no saben a cual nota
    apuntan, y queda libre para reusarse sin que nadie lo note (bug real
    encontrado en 369W_57WEST-Onboarding: BLK-12 duplicado, silencioso hasta
    que se audito a mano). Opt-in vía structure.duplicate_id_field: nombre de
    campo (string) o lista de nombres; vacío/ausente = no aplica."""
    raw = (cfg.get("structure", {}) or {}).get("duplicate_id_field")
    if not raw:
        return
    fields = [raw] if isinstance(raw, str) else list(raw)
    for field in fields:
        by_id = defaultdict(list)
        for rel, p in notes:
            text = p.read_text(encoding="utf-8-sig", errors="replace")
            fm, err, _body = parse_frontmatter(text)
            if not fm or err:
                continue
            value = fm.get(field)
            if value:
                by_id[str(value)].append(rel)
        for value, paths in by_id.items():
            if len(paths) > 1:
                issues.append(Issue("error", "; ".join(sorted(paths)), "duplicate-id",
                                    f"'{field}: {value}' repetido en {len(paths)} notas"))


def check_index_completeness(root: Path, notes, cfg, issues):
    """Toda carpeta con notas de contenido bajo una ruta configurada debe
    tener su propio índice (_MOC*.md o _Indice*.md) — evita dominios/carpetas
    huérfanas de un punto de entrada de navegación."""
    st = cfg.get("structure", {}) or {}
    req_paths = st.get("index_required_paths") or []
    if not req_paths:
        return
    patterns = st.get("index_patterns") or ["_MOC*.md", "_Indice*.md"]
    min_notes = st.get("index_min_notes", 1)

    by_dir = defaultdict(list)
    for rel, _p in notes:
        by_dir[str(Path(rel).parent)].append(Path(rel).name)

    for dirname, filenames in by_dir.items():
        dir_posix = (dirname + "/").replace("\\", "/")
        if dir_posix == "./":
            continue
        if Path(dirname).name.startswith("_"):
            continue  # carpetas de archivo/sistema (ej. _archivo/) no exigen su propio indice
        if not any(dir_posix.startswith(rp.replace("\\", "/")) for rp in req_paths):
            continue
        content_files = [f for f in filenames if not is_excluded(f, patterns)]
        if len(content_files) < min_notes:
            continue
        has_index = any(is_excluded(f, patterns) for f in filenames)
        if not has_index:
            issues.append(Issue("warning", dirname, "index-missing",
                                f"carpeta con {len(content_files)} nota(s) sin "
                                f"índice ({'/'.join(patterns)})"))


def check_deleted_fields(root, cfg, diff_base, issues):
    """Compara frontmatter contra diff_base y detecta campos protegidos eliminados.

    Usa --name-status -M (detección de renames, incluso con contenido muy
    modificado) en vez de --name-only: un archivo renombrado + editado en el
    mismo commit aparecía como D (ruta vieja) + A (ruta nueva) sin -M, y la
    ruta vieja —que ya no existe— se leía como "todos los campos borrados".

    El umbral -M20% es un heurístico de similitud de contenido que varía
    entre versiones de git (un archivo movido + reescrito puede caer justo
    debajo del corte en un runner y justo encima en otro, dando falsos
    positivos no reproducibles localmente). Como red de seguridad adicional,
    los D "puros" (sin match de rename) se intentan reconciliar con algún A
    que tenga el mismo 'uid' en frontmatter — el campo que precisamente
    nunca debería cambiar entre un archivo y su continuación.
    """
    fields = (cfg.get("frontmatter", {}) or {}).get("never_delete_fields") or []
    if not fields or not diff_base:
        return
    try:
        out = subprocess.run(
            ["git", "diff", "--name-status", "-M20%", diff_base, "--", "*.md"],
            cwd=root, capture_output=True, text=True, encoding="utf-8",
            errors="replace", check=True,
        ).stdout.splitlines()
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        issues.append(Issue("warning", ".", "git", f"no se pudo diffear contra {diff_base}: {e}"))
        return

    added_rel = []
    entries = []
    for line in out:
        if not line.strip():
            continue
        parts = line.split("\t")
        status = parts[0]
        if status == "A":
            added_rel.append(parts[1])
            continue  # archivo nuevo, nada que comparar (salvo fallback por uid abajo)
        elif status.startswith("R"):
            old_rel, new_rel = parts[1], parts[2]
        elif status == "D":
            old_rel, new_rel = parts[1], None
        else:  # M y variantes
            old_rel = new_rel = parts[1]
        entries.append((old_rel, new_rel))

    # uid -> ruta, solo entre los archivos "A" (posibles destinos de un rename
    # que git no detectó como tal por quedar bajo el umbral de similitud).
    uid_to_added = {}
    if added_rel and "uid" in fields:
        for rel in added_rel:
            p = root / rel
            if not p.exists():
                continue
            fm, _, _ = parse_frontmatter(p.read_text(encoding="utf-8-sig", errors="replace"))
            uid = (fm or {}).get("uid")
            if uid:
                uid_to_added[uid] = rel

    for old_rel, new_rel in entries:
        try:
            old = subprocess.run(["git", "show", f"{diff_base}:{old_rel}"],
                                 cwd=root, capture_output=True, text=True,
                                 encoding="utf-8-sig", errors="replace", check=True).stdout
        except subprocess.CalledProcessError:
            continue  # no existía en diff_base
        old_fm, _, _ = parse_frontmatter(old)
        if not old_fm:
            continue
        new_fm = None
        if new_rel:
            p = root / new_rel
            if p.exists():
                new_fm, _, _ = parse_frontmatter(p.read_text(encoding="utf-8-sig", errors="replace"))
        elif old_fm.get("uid") in uid_to_added:
            # D puro pero el uid reaparece en un archivo nuevo: es el mismo
            # rename que git no pudo emparejar por similitud de contenido.
            new_rel = uid_to_added[old_fm["uid"]]
            p = root / new_rel
            new_fm, _, _ = parse_frontmatter(p.read_text(encoding="utf-8-sig", errors="replace"))
        for f in fields:
            if f in old_fm and (new_fm is None or f not in new_fm):
                issues.append(Issue("error", new_rel or old_rel, "never-delete",
                                    f"campo protegido '{f}' fue eliminado"))


# ---------------------------------------------------------------- report
def _health_cell(value) -> str:
    """Envuelve un valor en backticks para una celda de tabla del health note.

    El texto puede contener wikilinks rotos (ej. "[[X]]") o el caracter '|'
    (rompe una tabla Markdown). Los backticks lo vuelven code span: Obsidian
    lo muestra literal y strip_code() lo excluye del escaneo de wikilinks en
    la proxima corrida, evitando que el propio reporte se autodetecte como
    hallazgo y crezca en cada ejecucion.
    """
    return f"`{str(value).replace('`', chr(39))}`"


def write_health_note(root, cfg, issues):
    note = (cfg.get("report", {}) or {}).get("health_note")
    if not note:
        return
    errors = [i for i in issues if i.level == "error"]
    warnings = [i for i in issues if i.level == "warning"]
    today = date.today().isoformat()
    lines = [
        "---",
        f'type: note',
        f'status: active',
        f'created: "{today}"',
        f'updated: "{today}"',
        "tags: [sistema, salud]",
        "---",
        "",
        "# 🩺 Salud del vault",
        "",
        f"Última corrida: **{datetime.now().isoformat(timespec='seconds')}** — "
        f"{len(errors)} errores, {len(warnings)} advertencias.",
        "",
    ]
    for title, group in (("## Errores", errors), ("## Advertencias", warnings)):
        lines.append(title)
        lines.append("")
        if not group:
            lines.append("Sin hallazgos. ✅")
        else:
            lines.append("| Regla | Nota | Detalle |")
            lines.append("|---|---|---|")
            for i in group:
                lines.append(f"| {i.rule} | {_health_cell(i.path)} | {_health_cell(i.msg)} |")
        lines.append("")
    (root / note).parent.mkdir(parents=True, exist_ok=True)
    (root / note).write_text("\n".join(lines), encoding="utf-8")
    print(f"Reporte escrito en {note}")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=None)
    ap.add_argument("--write-report", action="store_true")
    ap.add_argument("--diff-base", default=None)
    args = ap.parse_args()

    root = Path(args.root) if args.root else Path(__file__).resolve().parents[1]
    cfg = load_config(root)
    issues = []

    notes = collect_notes(root, cfg)
    check_vault_name(root, cfg, issues)
    check_structure(root, cfg, issues)
    check_filenames(notes, cfg, issues)
    check_notes(root, notes, cfg, issues)
    check_duplicate_titles(notes, cfg, issues)
    check_duplicate_business_ids(notes, cfg, issues)
    check_index_completeness(root, notes, cfg, issues)
    check_deleted_fields(root, cfg, args.diff_base, issues)

    for i in issues:
        print(i)
    errors = sum(1 for i in issues if i.level == "error")
    warnings = len(issues) - errors
    print(f"\n{len(notes)} notas · {errors} errores · {warnings} advertencias")

    if args.write_report:
        write_health_note(root, cfg, issues)

    fail_on = (cfg.get("report", {}) or {}).get("fail_on") or ["error"]
    fail = errors > 0 or ("warning" in fail_on and warnings > 0)
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
