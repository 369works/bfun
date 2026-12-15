#!/usr/bin/env python3
"""nuevo_proyecto.py — Crea un proyecto PRJ-NNNN completo dentro de la bóveda.

Uso:
    python scripts/nuevo_proyecto.py --name "Nombre del proyecto" [--root RUTA] [--date AAAA-MM-DD]

Hace, en una sola operación (numeración anti-colisión):
  1. Toma el siguiente PRJ-NNNN libre (max+1 sobre carpetas e _Indice.md).
  2. Crea `20 - Proyectos/PRJ-NNNN - Nombre/` con las 12 carpetas estándar
     (00-Contexto … 11-Runbooks), su `_index.md` en cada una, `_ref/`,
     `04-Componentes/_cerrados/` y `05-Decisiones/_archivo/`.
  3. Crea el hub `PRJ-NNNN.md` desde `90 - Sistema/Plantillas/PLANTILLA-proyecto.md`.
  4. Registra el proyecto en `20 - Proyectos/_Indice.md` y en la Ficha del cliente.

Nunca sobrescribe nada existente. Stdlib + pyyaml.
"""

import argparse
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: falta pyyaml. Instala con: pip install pyyaml")
    sys.exit(2)

FORBIDDEN = re.compile(r'[<>:"|?*#^\[\]/\\]')

# carpeta -> (slug de tag, descripción del índice)
FOLDERS = {
    "00-Contexto": ("contexto", "Material fundacional y estable del proyecto: spec inicial (verbatim), arquitectura, modelo de datos. No es decisión ni estado cambiante."),
    "01-Fases": ("fases", "Fases del journey o del proyecto: trigger, flujo y capas involucradas."),
    "02-Modulos": ("modulos", "Descomposición funcional del proyecto: una nota por módulo (`MOD-n-slug`)."),
    "03-Capas": ("capas", "Capas arquitectónicas: el QUÉ de cada capa, no la herramienta (`CAP-Ln-slug`)."),
    "04-Componentes": ("componentes", "Especificaciones técnicas de cada pieza del sistema (`CMP-slug`). Al cerrarse pasan a `_cerrados/` y se gradúan a `40 - Operacion/`."),
    "05-Decisiones": ("decisiones", "ADR técnicos del proyecto (`ADR-NNNN-slug`). Append-only: una decisión que cambia se reemplaza con un ADR nuevo (`supersedes`), con autorización explícita del usuario."),
    "06-Bloqueantes": ("bloqueantes", "Preguntas o decisiones pendientes que frenan el avance (`BLK-NNNN-slug`). Al cerrarse enlazan el ADR que los resolvió."),
    "07-Riesgos": ("riesgos", "Riesgos identificados con probabilidad, impacto y mitigación (`RSK-NNNN-slug`)."),
    "08-Compliance": ("compliance", "Obligaciones regulatorias y legales (`COM-NNNN-slug`). No inventar conclusiones legales: marcar `a verificar` lo no confirmado."),
    "09-Bitacora": ("bitacora", "Registro de sesiones de trabajo (`AAAA-MM-DD-slug`). No sustituye ADR, riesgo ni bloqueante."),
    "10-Codigo": ("codigo", "Foto del estado actual del código por módulo (`COD-slug`), no documentación extensa."),
    "11-Runbooks": ("runbooks", "Procedimientos operativos ejecutables por una persona operativa (`RUN-slug`). `last_reviewed` siempre actualizado."),
}
EXTRA_DIRS = ["_ref", "04-Componentes/_cerrados", "05-Decisiones/_archivo"]


def ascii_fold(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.replace("ñ", "n").replace("Ñ", "N"))
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def folder_name_part(name: str) -> str:
    clean = FORBIDDEN.sub("", ascii_fold(name)).strip()
    return re.sub(r"\s+", " ", clean)


def next_pid(projects_dir: Path) -> str:
    nums = [0]
    for p in projects_dir.iterdir():
        m = re.match(r"^PRJ-(\d{4})\b", p.name)
        if m:
            nums.append(int(m.group(1)))
    idx = projects_dir / "_Indice.md"
    if idx.exists():
        nums += [int(n) for n in re.findall(r"\|\s*PRJ-(\d{4})\s*\|", idx.read_text(encoding="utf-8"))]
    return f"PRJ-{max(nums) + 1:04d}"


class UidAllocator:
    def __init__(self, root: Path, today: str):
        self.prefix = today.replace("-", "")
        used = [0]
        for p in root.rglob("*.md"):
            if ".git" in p.parts:
                continue
            for m in re.finditer(r'^uid:\s*"?(\d{8})-(\d{4})"?\s*$',
                                 p.read_text(encoding="utf-8-sig", errors="replace"), re.MULTILINE):
                if m.group(1) == self.prefix:
                    used.append(int(m.group(2)))
        self.n = max(used)

    def next(self) -> str:
        self.n += 1
        return f"{self.prefix}-{self.n:04d}"


def write_new(path: Path, text: str):
    if path.exists():
        raise FileExistsError(f"ya existe, no se sobrescribe: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def fill_common(text: str, uid: str, today: str, pid: str) -> str:
    return (text.replace('uid: ""', f'uid: "{uid}"', 1)
                .replace("AAAA-MM-DD", today)
                .replace("PRJ-NNNN", pid))


def register_in_indice(root: Path, pid: str, name: str, folder: str):
    idx = root / "20 - Proyectos" / "_Indice.md"
    row = f"| {pid} | {name} | draft | `{folder}/` |"
    if not idx.exists():
        return
    lines = idx.read_text(encoding="utf-8").splitlines()
    for i, ln in enumerate(lines):
        if "(ninguno todavía)" in ln or "(ninguno todavia)" in ln:
            lines[i] = row
            break
    else:
        last = max((i for i, ln in enumerate(lines) if ln.startswith("|")), default=None)
        lines.insert(last + 1 if last is not None else len(lines), row)
    idx.write_text("\n".join(lines) + "\n", encoding="utf-8")


def register_in_ficha(root: Path, pid: str, name: str):
    for ficha in (root / "10 - Cliente").glob("* - Ficha.md"):
        lines = ficha.read_text(encoding="utf-8").splitlines()
        item = f"- [[{pid}]] — {name} (draft)"
        for i, ln in enumerate(lines):
            if ln.strip() == "- *(ninguno todavía)*":
                lines[i] = item
                break
        else:
            last = max((i for i, ln in enumerate(lines) if ln.startswith("- [[PRJ-")), default=None)
            if last is None:
                continue
            lines.insert(last + 1, item)
        ficha.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Crea un proyecto PRJ-NNNN en la bóveda")
    ap.add_argument("--name", required=True, help="Nombre del proyecto (se normaliza para la carpeta)")
    ap.add_argument("--root", default=None)
    ap.add_argument("--date", default=None, help="AAAA-MM-DD (default: hoy)")
    args = ap.parse_args()

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    today = args.date or date.today().isoformat()
    name = args.name.strip()
    if not name or '"' in name:
        sys.exit('ERROR: --name vacío o con comillas dobles')
    cfg = yaml.safe_load((root / "vault.config.yaml").read_text(encoding="utf-8")) or {}
    client = (cfg.get("vault", {}) or {}).get("client_name") or ""

    projects = root / "20 - Proyectos"
    tpl_dir = root / "90 - Sistema" / "Plantillas"
    for need in (projects, tpl_dir / "PLANTILLA-proyecto.md", tpl_dir / "PLANTILLA-indice.md"):
        if not need.exists():
            sys.exit(f"ERROR: falta {need}")

    pid = next_pid(projects)
    folder = f"{pid} - {folder_name_part(name)}"
    base = projects / folder
    if base.exists():
        sys.exit(f"ERROR: ya existe {base}")

    uids = UidAllocator(root, today)

    # Hub
    hub = fill_common((tpl_dir / "PLANTILLA-proyecto.md").read_text(encoding="utf-8"),
                      uids.next(), today, pid)
    hub = hub.replace("tags: []", "tags: [proyecto]", 1).replace("<Nombre del proyecto>", name)
    write_new(base / f"{pid}.md", hub)

    # Índices por carpeta
    idx_tpl = (tpl_dir / "PLANTILLA-indice.md").read_text(encoding="utf-8")
    for fname, (tag, desc) in FOLDERS.items():
        text = fill_common(idx_tpl, uids.next(), today, pid)
        text = (text.replace("tags: []", f"tags: [indice, {tag}]", 1)
                    .replace("# Índice — <carpeta>", f"# Índice — {fname}")
                    .replace("<Una frase: qué contiene esta carpeta y qué regla aplica.>", desc))
        write_new(base / fname / "_index.md", text)
    for extra in EXTRA_DIRS:
        d = base / extra
        d.mkdir(parents=True, exist_ok=True)
        (d / ".gitkeep").touch()

    register_in_indice(root, pid, name, folder)
    register_in_ficha(root, pid, name)

    print(f"✅ Creado {pid} — {name}")
    print(f"   Carpeta: 20 - Proyectos/{folder}/")
    if client:
        print(f"   Cliente: {client}")
    print("   Siguiente paso: ingesta del spec inicial (ver AGENTS.md > Ingesta del spec inicial)")
    print("   y python scripts/validate.py --root . --write-report")


if __name__ == "__main__":
    main()
