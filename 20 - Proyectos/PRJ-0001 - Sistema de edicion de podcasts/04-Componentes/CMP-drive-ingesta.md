---
uid: "20261215-0225"
type: component
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [componente, drive, ingesta, ffmpeg]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
decided_in: "[[ADR-0001-solo-audio-desde-drive]]"
---

# CMP-drive-ingesta — Leer carpetas de Drive por enlace

- **Listado:** `https://drive.google.com/embeddedfolderview?id=<carpeta>` (carpeta compartida por enlace, sin conector).
- **Bajada / lectura:** `drive.usercontent.google.com` (medido ~20 MB/s). Para solo audio, `ffmpeg -discard:v all -i <url>` sin guardar el video.
- **Filtros:** salta los «._» del Mac; acepta `.mov .mp4 .m4v .mxf`.
- **Red:** en la nube, `ffmpeg` necesita `http_proxy` y `-ca_file` con el certificado del proxy.
- **Cuota (15 dic):** leer varias veces completo el mismo archivo por el enlace público dispara «Quota exceeded» (~24 h). Leer cada archivo una sola vez y guardar en disco ([[CTX-aprendizajes]] A19).
- **Script:** `motor/ingesta.py`. Si el cliente no comparte por enlace, la alternativa es el conector de Google Drive.

## 🔗 Relacionado
- [[_index]]
- [[MOD-1-motor-transcripcion]]
