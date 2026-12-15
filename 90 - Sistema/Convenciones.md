---
uid: "20261215-0009"
type: note
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [sistema, convenciones]
client: "B-Fun (Babel)"
confidentiality: client
---

# Convenciones de la bóveda

## 1. Nombre de la bóveda

```
369w-vault-<nombre-cliente>
```

- Regex: `^369w-vault-[a-z0-9]+(-[a-z0-9]+)*$` (en `vault.config.yaml → vault.name_pattern`).
- Debe coincidir en: repo de GitHub (`369works-co/…`), carpeta local y `vault.name`.
- Ejemplos: `369w-vault-banco-activo`, `369w-vault-andres-carne-de-res`, `369w-vault-creditop`, `369w-vault-wildroom`.
- Validación: al crear la bóveda desde la plantilla (bloquea slugs inválidos) y después `scripts/validate.py`, regla `vault-name` (error si el patrón no cumple; advertencia si el directorio no coincide con `vault.name`), en pre-commit y CI.

## 2. Orden del frontmatter

Todas las notas (salvo `README.md`, `AGENTS.md`, `CLAUDE.md` y las plantillas de `90 - Sistema/Plantillas/`, que no se validan) abren con las mismas claves **en el mismo orden**. Se lee de arriba abajo: *quién es* → *cuándo* → *a quién pertenece* → *en qué proyecto* → *campos propios del tipo*.

| # | Clave | Grupo | Aplica a |
|---|---|---|---|
| 1 | `uid` | Identidad | todas |
| 2 | `type` | Identidad | todas |
| 3 | `status` | Identidad | todas |
| 4 | `created` | Fechas | todas |
| 5 | `updated` | Fechas | todas |
| 6 | `tags` | Clasificación | todas |
| 7 | `client` | Pertenencia | todas |
| 8 | `confidentiality` | Pertenencia | todas |
| 9 | `pid` | Proyecto | todo lo que vive dentro de un `PRJ-NNNN` |
| 10 | `decision_status` | Específico | `decision` |
| 11 | `supersedes` | Específico | `decision` |
| 12 | `superseded_by` | Específico | `decision` |
| 13 | `rev` | Específico | `decision` |
| 14 | `decided_in` | Específico | `component` |
| 15 | `opened` | Específico | `risk`, `blocker` |
| 16 | `closed` | Específico | `risk`, `blocker` |
| 17 | `last_reviewed` | Específico | `runbook` |
| 18 | `origen` | Específico | `source` |
| 19 | `resumen` | Específico | `client-profile` |
| — | otras claves propias (ej. `proposal_code`) | Específico | van **después** de todas las anteriores |

Fuente de verdad: `vault.config.yaml → frontmatter.order.fields`. `validate.py` marca regla `fm-order` (error) con el orden esperado. Para añadir un campo nuevo al esquema: agregarlo en esa lista **y** en esta tabla, en la plantilla del tipo, y en `AGENTS.md`.

Ejemplo (ADR):

```yaml
---
uid: "20260115-0007"
type: decision
status: active
created: "2026-01-15"
updated: "2026-01-15"
tags: [decision]
client: "Cliente S.A."
confidentiality: client
pid: "PRJ-0001"
decision_status: accepted
supersedes: ""
superseded_by: ""
rev: 1
---
```

Reglas de formato: fechas `"AAAA-MM-DD"` entre comillas; nunca `null` (usar `""` o `[]`); wikilinks entre comillas; sin Markdown dentro del YAML; `updated` se actualiza en cada edición; `uid`, `type` y `created` nunca se borran.

## 3. Nombres de archivo

| Tipo de nota | Formato | `type` | Plantilla |
|---|---|---|---|
| Hub de proyecto | `PRJ-NNNN.md` (en carpeta `PRJ-NNNN - Nombre/`) | `project` | `PLANTILLA-proyecto` |
| Contexto | `CTX-slug.md` | `context` | `PLANTILLA-contexto` |
| Spec / documento fuente | `CTX-spec-inicial.md` | `source` | `PLANTILLA-fuente` |
| Fase | `FASE-slug.md` | `phase` | `PLANTILLA-fase` |
| Módulo | `MOD-n-slug.md` | `module` | `PLANTILLA-modulo` |
| Capa | `CAP-Ln-slug.md` | `layer` | `PLANTILLA-capa` |
| Componente | `CMP-slug.md` | `component` | `PLANTILLA-componente` |
| ADR | `ADR-NNNN-slug.md` | `decision` | `PLANTILLA-adr` |
| Bloqueante | `BLK-NNNN-slug.md` | `blocker` | `PLANTILLA-bloqueante` |
| Riesgo | `RSK-NNNN-slug.md` | `risk` | `PLANTILLA-riesgo` |
| Compliance | `COM-NNNN-slug.md` | `compliance` | `PLANTILLA-compliance` |
| Bitácora | `AAAA-MM-DD-slug.md` | `journal` | `PLANTILLA-bitacora` |
| Código | `COD-slug.md` | `note` | `PLANTILLA-codigo` |
| Runbook | `RUN-slug.md` | `runbook` | `PLANTILLA-runbook` |
| Decisión de negocio | `DEC-NNNN-slug.md` | `decision` | `PLANTILLA-decision-negocio` |
| Ficha de cliente | `<Cliente> - Ficha.md` | `client-profile` | `PLANTILLA-ficha-cliente` |
| Reunión | libre, con fecha | `meeting` | `PLANTILLA-reunion` |
| Nota suelta | libre | `note` | `PLANTILLA-nota` |
| Índice de carpeta | `_index.md` / `_Indice.md` | `note` | `PLANTILLA-indice` |
| MOC | `_MOC <Área>.md` | `note` | `PLANTILLA-moc` |

Sin tildes ni `ñ` en nombres de archivo; sin `< > : " | ? * # ^ [ ]`. Numeración `NNNN` anti-colisión: leer el índice, tomar `max+1`, actualizarlo en la misma operación; un número retirado no se reutiliza.

## 4. Estructura de un proyecto

`python scripts/nuevo_proyecto.py --name "Nombre"` crea siempre este esquema:

```
20 - Proyectos/PRJ-NNNN - Nombre/
├── PRJ-NNNN.md            # hub / dashboard
├── _ref/                  # specs crudos pendientes de ingesta (no se valida)
├── 00-Contexto/  01-Fases/  02-Modulos/  03-Capas/
├── 04-Componentes/  (+ _cerrados/)
├── 05-Decisiones/   (+ _archivo/)
├── 06-Bloqueantes/  07-Riesgos/  08-Compliance/
└── 09-Bitacora/  10-Codigo/  11-Runbooks/      # cada una con su _index.md
```

## 5. Commits

Sin `Co-Authored-By: Claude` ni líneas de sesión/firma de agente. Regla firme en `AGENTS.md`.

## 🔗 Relacionado

- [[AGENTS]]
- [[HOME]]
