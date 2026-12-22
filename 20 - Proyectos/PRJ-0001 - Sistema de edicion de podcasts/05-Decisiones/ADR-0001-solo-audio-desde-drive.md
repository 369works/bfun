---
uid: "20261215-0218"
type: decision
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [adr, transcripcion, drive, eficiencia]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
decision_status: accepted
supersedes: ""
superseded_by: ""
rev: 1
---

# ADR-0001 — Transcribir sacando solo el audio desde Drive

## Contexto
Cada cámara de iPhone pesa ~10,5 GB por hora (4K HEVC); el episodio, ~32 GB. Bajar todo para transcribir toma ~27 min solo de descarga más los proxys. Santi pidió una transcripción «tremendamente eficiente» y sugirió sacar solo el audio (15 dic 04:59Z).

## Decisión
`ffmpeg` lee cada clip **directo desde la URL pública de Drive** y descarta el video (`-discard:v all`), saca WAV 16 kHz mono y no guarda nada pesado. Se transcribe **una sola vez** sobre el audio master en el reloj común. El video se baja después y **solo en los segundos que van al corte**.

## Consecuencias
- Medido: 8 clips en 2 min.
- La red pasa por el proxy de la sesión: `ffmpeg` necesita `http_proxy` y `-ca_file` con el certificado del proxy.
- El motor puede relanzarse cuando suban más clips: lo ya procesado se salta.

## Historial
- rev 1 (15 dic 2026): decisión inicial.

## 🔗 Relacionado
- [[_index]]
- [[MOD-1-motor-transcripcion]]
