---
uid: "20261215-0208"
type: context
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [material, drive, camaras, piloto]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
resumen: "Dónde está el material del episodio piloto (Drive), qué cámaras hay, cobertura medida y cómo se ordena."
---

# CTX-material-piloto — El episodio piloto y dónde está

> Medido el 15 dic 2026. Las horas están en **hora de Colombia** (UTC−5).

## Carpetas de Google Drive (compartidas por enlace, dueño `bfunvidz`)

| Carpeta | Id | Para qué |
|---|---|---|
| «PODCAST ITALO» (episodio completo) | `1f3-ZKTSZMQBAjqrvJ5G9xAuYvyWfzxGd` | RAW completos: GENERAL / ITALO / MEL / FOTOS + `Podcast Italo.prproj`. El 15 dic 00:20Z solo había 4 clips cortos de ITALO; el resto eran archivos «._» del Mac (4 KB, sin video). |
| Demo, 1 video por cámara | `18PtOJyUgd4jnJiVIk_5ae0nCC6D7jVI9` | Lo que Santi subió para el edit de 4 min. Orden por **Time Created**. |
| DEMO (tandas por cámara) | `1y4Ef0dQ3GcP06icXEJOkhAFUWuRTQc4F` | 8 clips con nombre `IMG_xxxx_CAMARA_X`. Es la que usó el motor. |

## Las cámaras

| Cámara | Qué encuadra | Archivos según Premiere |
|---|---|---|
| GENERAL | Plano general / de dos | IMG_8554 a 8559 (6) |
| ITALO | Primer plano del invitado | IMG_5639 a 5649 (10) |
| MEL | Primer plano de la host | IMG_0007 a 0014 (8) |

Formato medido: iPhone 4K (3840x2160), **HEVC**, 30 fps, ~23,5 Mbps. **Una hora ≈ 10,5 GB por cámara** (~32 GB el episodio). Cada clip trae su `creation_time` con precisión de 1 s.

## Cobertura del piloto (carpeta DEMO)

- **10:53:52 – 11:04:15:** graban las 3 cámaras.
- **11:08:43 + 36,7 min:** **solo MEL** (IMG_0009). Según Premiere, esa parte también existe en GENERAL (IMG_8556 a 8559) e ITALO (IMG_5642 a 5649), pero no está en DEMO → [[BLK-0001-cobertura-camaras]].
- Conversación total: ~47 min.

## Velocidades medidas

| Operación | Medido |
|---|---|
| Bajar desde Drive por enlace público | ~20 MB/s (`drive.usercontent.google.com`; listado con `embeddedfolderview`) |
| **Sacar solo el audio por URL** (`ffmpeg -discard:v all`) | **8 clips en 2 min, nada pesado en disco** |
| Proxy de 960 px | ~0,5x la duración del video |

## 🔗 Relacionado

- [[PRJ-0001]]
- [[MOD-1-motor-transcripcion]]
- [[B-Fun (Babel) - Ficha]]
