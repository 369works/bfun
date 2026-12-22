---
uid: "20261215-0220"
type: decision
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [adr, alcance, demo]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
decision_status: accepted
supersedes: ""
superseded_by: ""
rev: 1
---

# ADR-0003 — El demo lo renderiza nuestro sistema, sin extras

## Contexto
Se propusieron mejoras «pro»: XML para Premiere, compuerta humana por Telegram o en una hoja, calibración contra los 10 mejores momentos de Santi y aprendizaje con las métricas publicadas. Santi (15 dic 05:10Z): ahora es un demo y no quiere algo exagerado.

## Decisión
El demo lo **renderiza nuestro sistema completo** (cortes, zooms, subtítulos, firma). **Fuera del demo, para después:** XML de Premiere (el script `premiere.py` ya existe), compuerta humana formal, calibración y aprendizaje. Santi aprueba a mano antes de publicar, como siempre.

## Consecuencias
- El editor del cliente no interviene en el demo.
- Cuando se venda el sistema, el XML permite que su editor pula sobre los 4K en Premiere.

## Historial
- rev 1 (15 dic 2026): decisión inicial.

## 🔗 Relacionado
- [[_index]]
- [[CTX-reglas-firmes]]
