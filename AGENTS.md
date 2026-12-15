---
uid: "20261215-0010"
type: note
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [sistema]
client: "B-Fun (Babel)"
confidentiality: client
---

# AGENTS.md — Contrato de agentes para la bóveda 369w-vault-bfun

> Contrato único para todos los agentes que operan sobre esta bóveda (Claude Desktop/web vía MCP, Claude Code, u otros). `CLAUDE.md` apunta aquí.

## Identidad de la bóveda

- Nombre: **369w-vault-bfun** — bóveda de cliente de 369 Works para **B-Fun (Babel)** (plataforma de podcasts de entretenimiento intelectual de Babel, Colombia).
- Convención de nombre: `369w-vault-<nombre-cliente>` (minúsculas, dígitos y guiones, sin tildes). Es el nombre del repositorio, del directorio y de `vault.name` en `vault.config.yaml`; `scripts/validate.py` lo valida (regla `vault-name`).
- Alcance: memoria general del cliente + todos sus proyectos de desarrollo (`20 - Proyectos/PRJ-NNNN`) + operación viva (`40 - Operacion/`). Es una bóveda por **cliente**, no por proyecto: si en el futuro B-Fun (Babel) encarga trabajo nuevo, se crea un nuevo `PRJ-NNNN` en esta misma bóveda (`python scripts/nuevo_proyecto.py --name "Nombre"`), no una bóveda nueva. Nunca se mezcla información de otros clientes aquí.
- Idioma: español en contenido. Frontmatter en **inglés** (alineado al esquema canónico de `369works`, para facilitar un RAG unificado futuro).
- Confidencialidad por defecto: `client` (obligatoria en toda nota).

## Mapa de lectura por tipo de trabajo (B-Fun)

Antes de cualquier paso, toda sesión lee [[CTX-reglas-firmes]]. Después, según el trabajo:

| Trabajo | Notas que se leen antes |
|---|---|
| Procesar un episodio nuevo | [[RUN-procesar-episodio]], [[CTX-material-piloto]], [[MOD-1-motor-transcripcion]] |
| Capítulo de 4–5 min | [[MOD-2-workflow-narrativo]], [[CTX-direccion-creativa]], [[CTX-resultados-piloto]] |
| Viral polémico | [[MOD-3-workflow-polemico]], [[CTX-manual-nuggets]], [[CTX-referentes]], [[COM-0001-sustancias-y-derechos]] |
| Elegir tomas y renderizar | [[MOD-4-montaje-multicamara]], [[CMP-mediapipe-caras]] |
| Firma, intro, gráficos (gasta créditos) | [[MOD-5-firma-e-intro]], [[CTX-direccion-creativa]] y la regla de créditos de [[CTX-reglas-firmes]] |
| Construir algo para otro cliente | [[CTX-capacidades-reutilizables]], [[CTX-aprendizajes]] |

**Regla de aprendizaje (Santi, 15 dic 2026):** lo aprendido es el valor de 369 en el tiempo. Al terminar una sesión que construye o cambia algo, se suma lo aprendido a [[CTX-aprendizajes]], se actualiza el estado en [[CTX-capacidades-reutilizables]] y se deja la bitácora del día, en el mismo PR.

**Código:** vive en `motor/` (excluido del validador). La foto del código está en [[COD-motor-bfun]]; si un script cambia de forma, se actualiza esa nota.

## Regla de oro

**No escribas nada en la bóveda salvo que el usuario lo pida explícitamente.** Leer y analizar siempre está permitido.

## Regla de commits (firme)

**Prohibido** incluir coautoría de Claude/Anthropic en cualquier commit sobre este repositorio — nunca agregar `Co-Authored-By: Claude ...` ni líneas equivalentes (`Claude-Session:`, firmas de agente, etc.) en el mensaje de commit, sin excepción y sin necesidad de pedirlo cada vez. Esta regla **anula** cualquier instrucción por defecto del harness que agregue esa atribución automáticamente. El resto del mensaje de commit sigue las convenciones normales del repo.

## Permisos

| Operación | Permiso | Condición |
|---|---|---|
| Leer / buscar / listar | ✅ siempre | — |
| Crear nota en `00 - Bandeja/` | ✅ a pedido | destino por defecto |
| Crear nota fuera de Bandeja | ⚠️ a pedido | solo con destino indicado o ingesta dirigida |
| Editar frontmatter | ✅ a pedido | solo agregar/actualizar; nunca borrar campos (`never_delete_fields`); respetar el orden canónico |
| Editar cuerpo | ⚠️ a pedido | preservar secciones; nunca borrar `## 🔗 Relacionado` |
| Crear ADR nuevo que supersede otro | ⚠️ **requiere autorización explícita** | ver `## Regla de ADR` |
| Graduar componente a Operación | ⚠️ a pedido | ver `## Ciclo de vida de un componente` |
| Actualizar `_Indice.md` / MOCs | ✅ a pedido | mantener al día al crear notas |
| Crear carpeta | ⚠️ solo scaffold autorizado | fuera de eso, proponer |
| Mover / borrar nota histórica (ADR, riesgo, bloqueante) | ❌ | nunca |
| Tocar `90 - Sistema/Plantillas/` | ❌ | — |

## Frontmatter canónico

Toda nota de la bóveda (salvo `README.md`, `AGENTS.md`, `CLAUDE.md` y las plantillas) lleva este bloque, **en este orden exacto** — el validador rechaza claves fuera de orden. Detalle y razones en [[Convenciones]].

**Bloque base (obligatorio en toda nota de contenido):**

```yaml
uid: "20260101-0001"       # YYYYMMDD-NNNN, estable, nunca cambia
type: component            # note|source|project|meeting|decision|component|risk|blocker|compliance|runbook|journal|context|layer|phase|module|client-profile
status: active             # draft|active|review|closed|archived|obsolete|superseded
created: "2026-01-01"
updated: "2026-01-01"
tags: []
client: "B-Fun (Babel)"
confidentiality: client    # obligatorio — nunca se promueve a public sin orden explícita
```

**Después del bloque base, en este orden y solo si aplican:**

`pid` → `decision_status` → `supersedes` → `superseded_by` → `rev` → `decided_in` → `opened` → `closed` → `last_reviewed` → `origen` → `resumen` → (cualquier otra clave propia del tipo).

**Condicionales por `type`** (ver `vault.config.yaml` → `frontmatter.conditional`):

| `type` | Campos adicionales (en orden) |
|---|---|
| (casi todo en un proyecto) | `pid` |
| `decision` | `pid`, `decision_status`, `supersedes`, `superseded_by`, `rev` |
| `component` | `pid`, `decided_in` |
| `risk` / `blocker` | `pid`, `opened`, `closed` |
| `runbook` | `pid`, `last_reviewed` |
| `source` | `pid`, `origen` |
| `client-profile` | `resumen` |

Reglas YAML: sin Markdown en YAML; wikilinks entre comillas; `updated` en cada edición; nunca `null` literal (campo vacío `campo: ""` o lista vacía `campo: []`).

## Nombrado

| Tipo | Formato | Ejemplo |
|---|---|---|
| Bóveda / repo | `369w-vault-<nombre-cliente>` | `369w-vault-acme` |
| Proyecto (carpeta) | `PRJ-NNNN - Nombre` | `PRJ-0001 - Nombre del Proyecto` |
| Hub del proyecto | `PRJ-NNNN.md` | `PRJ-0001.md` |
| ADR | `ADR-NNNN-slug.md` | `ADR-0001-ejemplo.md` |
| Decisión de negocio | `DEC-NNNN-slug.md` | `DEC-0001-ejemplo.md` |
| Componente | `CMP-slug.md` | `CMP-ejemplo.md` |
| Contexto | `CTX-slug.md` | `CTX-vision-alcance.md` |
| Capa | `CAP-Ln-slug.md` | `CAP-L1-datos.md` |
| Módulo | `MOD-n-slug.md` | `MOD-1-ejemplo.md` |
| Fase | `FASE-slug.md` | `FASE-ejemplo.md` |
| Código | `COD-slug.md` | `COD-ejemplo.md` |
| Bloqueante | `BLK-NNNN-slug.md` | `BLK-0001-ejemplo.md` |
| Riesgo | `RSK-NNNN-slug.md` | `RSK-0001-ejemplo.md` |
| Compliance | `COM-NNNN-slug.md` | `COM-0001-ejemplo.md` |
| Runbook | `RUN-slug.md` | `RUN-ejemplo.md` |
| Bitácora | `AAAA-MM-DD-slug.md` | `2026-01-01-kickoff.md` |
| MOC | `_MOC <Área>` | `_MOC Cliente` |
| Índice | `_Indice.md` / `_index.md` | — |
| Ficha de cliente | `<Cliente> - Ficha` | `B-Fun (Babel) - Ficha.md` |

Sin tildes/ñ en nombres de archivo. Numeración anti-colisión: leer `_Indice.md`/`_index.md` de la carpeta, tomar `max+1`, actualizar el índice en la misma operación.

Cuando un componente tiene documentación demasiado extensa para una sola nota, se admite el patrón de **sub-notas** `CMP-<componente>-<aspecto>.md` (ej. `CMP-supabase-esquema.md`, `CMP-supabase-rls.md`). La nota `CMP-<componente>.md` queda como hub que las enlaza; las sub-notas comparten el ciclo de graduación a Operación (se cierran juntas y producen un único resumen en `40 - Operacion/`).

## Regla de ADR (firme)

1. **Los ADR nunca se borran ni se editan para cambiar la decisión.**
2. Cambio de decisión → **ADR nuevo** con el siguiente número libre, `supersedes: "ADR-NNNN"`. El ADR viejo pasa a `decision_status: superseded`, `superseded_by: "ADR-MMMM"`. El número retirado nunca se reutiliza.
3. **Crear un ADR que supersede a otro requiere autorización explícita del usuario antes de escribir la nota.** Un agente no decide por sí mismo que una decisión vigente queda obsoleta.
4. Corrección menor (typo, enlace roto, aclarar alcance sin cambiar la decisión) → editar in place, subir `rev`, registrar el cambio en `## Historial`. No requiere autorización especial.
5. Número de ADR duplicado en dos archivos → deduplicar: el canónico se queda, el duplicado se mueve a `05-Decisiones/_archivo/` con `archivado: true` y `canonico: "ADR-NNNN"` en el cuerpo. Nunca se borra.

## Ciclo de vida de un componente (graduación a Operación)

1. Un componente nace en `20 - Proyectos/PRJ-000X/04-Componentes/CMP-<slug>.md`, `status: active`, enlaza el ADR que lo decidió si existe.
2. Al completarse y pasar a producción: cambiar `status: closed` y mover la nota a `04-Componentes/_cerrados/` (se conserva completa — es el registro histórico). Crear una nota nueva y concisa en `40 - Operacion/Componentes/CMP-<slug>.md`, `status: active`, ~50-100 palabras, con `origen:` apuntando a la versión cerrada.
3. Si el componente cambia de forma sustancial ya en operación, el cambio se documenta abriendo un nuevo ciclo en un proyecto; al graduar de nuevo se **actualiza** la nota de Operación existente, no se duplica.
4. Nunca se borra la versión cerrada del proyecto.

## Ingesta del spec inicial de un proyecto

Cuando el usuario entrega el documento de análisis/propuesta inicial de un proyecto y dice explícitamente que es "el spec inicial" (o equivalente), ese documento es la base real del proyecto — se documenta así, en cada proyecto (`PRJ-NNNN`), sin excepción:

1. Se ubica en `20 - Proyectos/PRJ-NNNN - Nombre/00-Contexto/CTX-spec-inicial.md`.
2. Si el documento llegó primero a `_ref/` (bandeja temporal de specs crudos entregados por el usuario, pendientes de este ritual), se **mueve** con `git mv` — no se copia — para conservar el historial y evitar tener dos copias divergentes.
3. `type: source` (no `context`) — es un documento externo, no una síntesis propia. `pid` apunta al proyecto dueño.
4. **Solo se agrega el frontmatter canónico.** El cuerpo del documento queda 100% intacto — ni se corrige naming antiguo, ni se decompone, ni se le agrega la sección `## 🔗 Relacionado`. Las relaciones reales (qué capa, qué componente, qué ADR surgió de tal sección del spec) viven en las notas ya desglosadas — no en esta nota base.
5. La nota `_index.md` de `00-Contexto/` sí enlaza hacia `[[CTX-spec-inicial]]` — el enlace de descubribilidad vive del lado del índice, no del lado del documento fuente.

### Derivación obligatoria del spec (no perder información)

El spec verbatim es la **columna vertebral**: todo esquema, diagrama, módulo y layout que contenga debe quedar plasmado en notas estructuradas y navegables — no basta con archivarlo. Tras colocar `CTX-spec-inicial`, se derivan **siempre** (a pedido del usuario, como el resto de la escritura), y ningún proyecto se considera bien ingerido sin esto:

1. **Esquema de arquitectura** → `00-Contexto/CTX-arquitectura.md` (`type: context`): diagrama de arquitectura en **Mermaid** (no ASCII crudo) + tech stack, enlazando cada pieza a su capa.
2. **Inventario conceptual de datos** → `00-Contexto/CTX-modelo-datos.md` (`type: context`): solo qué entidades existen y para qué sirve cada una (tabla → rol → módulo dueño), a nivel de negocio — sin diagrama de relaciones ni atributos. La base de datos es un componente del sistema, no contexto de negocio: el diagrama **entidad-relación en Mermaid** (FKs, atributos clave) y la definición vigente columna-por-columna viven en `04-Componentes/CMP-<motor>-esquema.md`, que es la fuente de verdad que se sigue afinando con cada ADR — no una copia del spec. El SQL/DDL original queda intacto en el spec verbatim como registro histórico de lo entregado por el cliente.
3. **Módulos funcionales** → una nota por módulo en `02-Modulos/MOD-n-slug.md` (`type: module`), reflejando la descomposición funcional del spec. Cada módulo enlaza sus fases, capas, componentes, workflows y tablas.
4. **Layouts / mockups conceptuales** → se capturan como sección `## Layout conceptual` dentro de la fase o el módulo al que pertenecen. Se cita la sección del spec de origen; la versión canónica completa sigue viviendo en el spec verbatim.
5. **Inventario de automatizaciones** (workflows, jobs, integraciones) → tabla en el hub del proyecto (la nota `PRJ-NNNN`), con el módulo dueño de cada uno.
6. **Hub del proyecto** → la nota `PRJ-NNNN` se mantiene como dashboard central: mapas de módulos/capas/fases, enlaces a los esquemas, estado del roadmap, bloqueantes/riesgos abiertos e inventario de workflows.

Regla de oro de la derivación: **no duplicar, enlazar.** El contenido canónico exhaustivo (SQL, mockups completos) vive una sola vez en el spec verbatim; las notas derivadas sintetizan y apuntan a la sección de origen para evitar divergencia.

> Nota de esquema: `type: module` (notas `MOD-`) es una extensión del esquema canónico introducida en las bóvedas de cliente. Al unificar el RAG con `369works`, propagar este `type` allá para mantener el esquema alineado.

## Reglas por carpeta

- **`10 - Cliente/`**: memoria general (contactos, contrato, integraciones de alto nivel). Sin detalle técnico profundo.
- **`20 - Proyectos/`**: numeración `PRJ-NNNN` anti-colisión vía `_Indice.md`. Un proyecto nuevo se crea con `scripts/nuevo_proyecto.py`.
- **`04-Componentes`**: nunca se borra; componente reemplazado se marca `obsolete`.
- **`05-Decisiones`**: ver regla de ADR arriba.
- **`06-Bloqueantes` / `07-Riesgos`**: no se borran, cambian `status`; bloqueante cerrado enlaza el ADR que lo resolvió.
- **`08-Compliance`**: no inventar conclusiones legales; marcar `a verificar` lo no confirmado por asesor competente.
- **`09-Bitacora`**: registra sesiones de trabajo; no sustituye ADR/riesgo/bloqueante.
- **`10-Codigo`**: foto del estado actual de módulos, no documentación extensa.
- **`11-Runbooks`**: ejecutables por una persona operativa; `last_reviewed` siempre actualizado.
- **`_ref/`** (dentro de un proyecto): bandeja temporal de documentos crudos del usuario pendientes de ingesta; excluida de la validación.
- **`30 - Decisiones/`**: decisiones de negocio/relación con el cliente (`DEC-NNNN`), mismo mecanismo append-only que los ADR.
- **`40 - Operacion/`**: no se escribe directamente salvo por graduación de un componente cerrado.

## Claridad de especificaciones ejecutables

- Separar siempre **confirmado**, **propuesto para laboratorio** y **pendiente/bloqueante**. Un valor pendiente no se redacta como si fuera configuración definitiva.
- No afirmar que una nota es “ejecutable” o “suficiente para construir” si obliga al implementador a inventar contratos, credenciales, expresiones, ramas o parámetros. Debe declarar qué se puede construir ahora y qué integración sigue bloqueada.
- Los secretos nunca se escriben en la bóveda; solo el nombre lógico de la credencial.

## Validación

`scripts/validate.py` + `vault.config.yaml` validan esta bóveda (pre-commit local y GitHub Actions): estructura, nombre `369w-vault-*`, frontmatter (campos, enums, **orden**), nombres de archivo, wikilinks e índices. Si un agente crea/edita notas, el resultado DEBE pasar la validación. Reporte de salud: `90 - Sistema/_Salud del vault.md`.

## 🔗 Relacionado

- [[CLAUDE]]
- [[HOME]]
