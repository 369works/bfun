---
uid: "20261215-0221"
type: decision
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [adr, workflows, narrativo, polemico]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
decision_status: accepted
supersedes: ""
superseded_by: ""
rev: 1
---

# ADR-0004 — Dos workflows separados: NARRATIVO y POLÉMICO

## Contexto
Un solo puntaje de «mejores momentos» mezcla dos objetivos distintos. Santi (15 dic 05:01–05:03Z): «el primero es el narrativo, el segundo es el polémico».

## Decisión
Sobre el mismo `mapa.txt` corren dos workflows con prompts distintos:
- **NARRATIVO** ([[MOD-2-workflow-narrativo]]): hilo argumental y guion del capítulo de 4–5 min, momentos de contenido y de reacción, ritmo de conversación.
- **POLÉMICO** ([[MOD-3-workflow-polemico]]): clasificación por tipo de polémica, rúbrica ponderada, viral de 20–45 s con zoom-ins y cortes rápidos.
Comparten el motor ([[MOD-1-motor-transcripcion]]) y el montaje ([[MOD-4-montaje-multicamara]]), con reglas de ritmo distintas.

## Consecuencias
- Un mismo momento puede servir a los dos; se marca en ambos.
- Cada workflow se puede mejorar sin romper el otro.

## Historial
- rev 1 (15 dic 2026): decisión inicial.

## 🔗 Relacionado
- [[_index]]
- [[CTX-arquitectura]]
