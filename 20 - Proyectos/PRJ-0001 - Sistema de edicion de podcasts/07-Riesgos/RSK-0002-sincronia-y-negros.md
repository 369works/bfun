---
uid: "20261215-0230"
type: risk
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [riesgo, sincronia, render]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
opened: "2026-12-15"
closed: ""
---

# RSK-0002 — Cámaras fuera de sincronía o planos en negro

| Probabilidad | Impacto | Severidad |
|---|---|---|
| Media (relojes de iPhone con segundos de diferencia; cobertura incompleta) | Medio (labios desfasados o cuadros negros en el corte) | Media |

**Mitigación:** ajuste fino por audio con confianza (< 2,5 avisa y queda la posición gruesa); revisar `linea.json` y la cobertura antes de renderizar; mirar el corte completo antes de entregarlo.

## 🔗 Relacionado
- [[_index]]
- [[MOD-4-montaje-multicamara]]
