# 369w-vault-bfun

Repositorio independiente de la bóveda Obsidian **B-Fun (Babel)**, cliente de 369 Works. Vive en el repo `369works/bfun` (el nombre del repo lo eligió Santi; la bóveda se llama `369w-vault-bfun`, y el validador solo avisa por la diferencia de carpeta).

**Qué hay aquí:** el sistema de IA que edita los podcasts multicámara de B FUN (capítulo de 4–5 min y viral de 20–45 s), el código del motor en `motor/` y todo lo aprendido en el proyecto, escrito para que 369 lo pueda repetir con cualquier cliente.

> Regla de la casa: **una bóveda por cliente**. Los proyectos del cliente viven dentro (`20 - Proyectos/PRJ-NNNN`); nunca se mezcla información de otros clientes.

## Sobre el cliente

B-Fun (Babel): plataforma de podcasts de entretenimiento intelectual de Babel, Colombia. 369 Works desarrolla proyectos para este cliente.

Detalle completo (contactos, integraciones, contrato) en [B-Fun (Babel) - Ficha](10%20-%20Cliente/B-Fun%20%28Babel%29%20-%20Ficha.md).

## Qué centraliza esta bóveda

Memoria general del cliente (a qué se dedica, integraciones vigentes), los proyectos de desarrollo que se ejecutan para él, y una capa de Operación con la foto concisa de lo que ya está en producción.

## Punto de entrada

Abrir primero:

- [HOME.md](HOME.md) — mapa general de la bóveda.
- [AGENTS.md](AGENTS.md) — reglas para agentes, frontmatter, regla de ADR, ciclo de vida de componentes.
- [Reglas firmes](20%20-%20Proyectos/PRJ-0001%20-%20Sistema%20de%20edicion%20de%20podcasts/00-Contexto/CTX-reglas-firmes.md) — leer antes de cualquier paso.
- [Capacidades reutilizables](20%20-%20Proyectos/PRJ-0001%20-%20Sistema%20de%20edicion%20de%20podcasts/00-Contexto/CTX-capacidades-reutilizables.md) y [aprendizajes](20%20-%20Proyectos/PRJ-0001%20-%20Sistema%20de%20edicion%20de%20podcasts/00-Contexto/CTX-aprendizajes.md) — lo que queda para 369.
- [Procesar un episodio](20%20-%20Proyectos/PRJ-0001%20-%20Sistema%20de%20edicion%20de%20podcasts/11-Runbooks/RUN-procesar-episodio.md) — el paso a paso replicable.

## Mapa de contenido

| Área | Para qué existe | Entrada |
|---|---|---|
| `10 - Cliente/` | Memoria general del cliente: quién es, contactos, integraciones vigentes. | [Ficha](10%20-%20Cliente/B-Fun%20%28Babel%29%20-%20Ficha.md) |
| `motor/` | Código del motor (scripts Python + prompts de los dos workflows). Excluido del validador. | [COD-motor-bfun](20%20-%20Proyectos/PRJ-0001%20-%20Sistema%20de%20edicion%20de%20podcasts/10-Codigo/COD-motor-bfun.md) |
| `20 - Proyectos/` | Proyectos de desarrollo (`PRJ-NNNN`), cada uno con arquitectura, ADR, riesgos, bloqueantes, compliance, bitácora, runbooks. | [Índice](20%20-%20Proyectos/_Indice.md) |
| `30 - Decisiones/` | Decisiones de negocio/relación con el cliente (append-only). | [Índice](30%20-%20Decisiones/_Indice.md) |
| `40 - Operacion/` | Componentes ya cerrados y en producción, descripción concisa. | [MOC Operación](40%20-%20Operacion/_MOC%20Operacion.md) |
| `90 - Sistema/` | Plantillas y salud de la bóveda. | `90 - Sistema/` |

## Reglas esenciales

- Nombre del repo: `369w-vault-<nombre-cliente>`. Mantenerlo **privado** — contiene información de cliente.
- Los ADR no se borran ni se editan para cambiar la decisión; un cambio de decisión crea un ADR nuevo que supersede al anterior, **y requiere autorización explícita del usuario**.
- Un componente nace detallado en su proyecto; al cerrarse y pasar a producción, se archiva in-situ y se gradúa una versión concisa a `40 - Operacion/`.
- **Prohibido** `Co-Authored-By: Claude` (o cualquier firma de agente) en los commits.
- Antes de editar, leer [AGENTS.md](AGENTS.md) y el índice de la carpeta afectada.

## Comandos

```bash
python scripts/validate.py --root . --write-report        # validar la bóveda
python scripts/nuevo_proyecto.py --name "Nombre proyecto"  # crear PRJ-NNNN
cp hooks/pre-commit .git/hooks/pre-commit                  # instalar el hook (una vez)
```

- Configuración: [vault.config.yaml](vault.config.yaml).
- Convenciones (nombre, frontmatter, archivos): [Convenciones](90%20-%20Sistema/Convenciones.md).
