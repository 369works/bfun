---
uid: "20261215-0223"
type: component
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [componente, diarizacion, speechbrain]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
decided_in: ""
---

# CMP-huella-de-voz — Quién habla con un solo micrófono

- **Qué es:** SpeechBrain ECAPA (`speechbrain/spkrec-ecapa-voxceleb`), vector de 192 números por ventana de ≤ 3 s, agrupado en N personas con k-medias (coseno, 20 arranques).
- **Anclas:** «Persona=mic_cerca.wav,mic_ref.wav,offset» nombra cada grupo usando los tramos donde el micrófono cercano a esa persona suena mucho más. Sin anclas quedan «Persona A / B».
- **Cuándo se usa:** cuando solo una cámara grabó (en el piloto, los 36,7 min solo de MEL). Si hay audio de cada cámara cerca de cada persona, basta `voces.py` (gana el micrófono que más suena).
- **Costo:** 0, CPU. **Script:** `motor/diariza.py`.

## 🔗 Relacionado
- [[_index]]
- [[MOD-1-motor-transcripcion]]
