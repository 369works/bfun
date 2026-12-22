---
uid: "20261215-0219"
type: decision
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [adr, caras, eficiencia]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
decision_status: accepted
supersedes: ""
superseded_by: ""
rev: 1
---

# ADR-0002 — Predecir desde el texto y el ritmo; caras solo en los candidatos

## Contexto
Medir reacciones cuadro a cuadro en 3 cámaras de 1 h es lento (caras.py ≈ 20x tiempo real a 4 cuadros/s en CPU) y caro. Santi (15 dic 05:07Z): «si podemos intuir eso desde el hilo conductor, que es el texto del audio, entonces podemos hacerlo de forma mucho más eficiente y al punto». Y: «las pausas del audio… dónde las personas reflexionan; el ritmo del audio es importante».

## Decisión
Los candidatos salen del **texto** (tema, tipo, detonante, rúbrica) y del **ritmo del audio** (voz que sube, habla lenta, pausas largas, risas). `caras.py` corre **solo en unos segundos alrededor de cada candidato**, para elegir la toma y la reacción del que escucha, no para descubrir momentos.

## Consecuencias
- El análisis de caras baja de horas a ~10 min por episodio.
- Un momento puramente visual (alguien reacciona fuerte en silencio, sin pausa ni cambio de voz) se puede perder. Se acepta en el demo.

## Historial
- rev 1 (15 dic 2026): decisión inicial.

## 🔗 Relacionado
- [[_index]]
- [[MOD-4-montaje-multicamara]]
