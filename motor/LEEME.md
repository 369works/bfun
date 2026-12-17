---
uid: "20261214-0101"
type: note
status: draft
created: "2026-12-14"
updated: "2026-12-14"
tags: [scripts, bfun, podcast, multicamara]
client: "B-Fun (Babel)"
confidentiality: client
---

# motor — sistema de edición de podcasts B-Fun (v0, 14 dic 2026)

Proceso completo y plan: doc «B-Fun: sistema de edición de podcasts, análisis y plan». Todo gratis (CPU).
Dependencias: `pip install faster-whisper mediapipe opencv-python-headless` + `apt-get install libegl1 libgles2`
+ modelo `face_landmarker.task` (URL en caras.py).

| Paso | Script | Sale |
|---|---|---|
| 0. Traer de Drive | `ingesta.py --camara GENERAL=<id> --camara ITALO=<id> --camara MEL=<id> --out trabajo/ [--solo-audio] [--conservar]` | WAV 16 kHz + proxy 960 px por archivo, `manifiesto.json` (medido: ~20 MB/s) |
| 0b. Reloj común | `linea.py trabajo/manifiesto.json --ref GENERAL --out linea.json --master master.wav` | inicio de cada archivo (creation_time + ajuste por audio) y audio master |
| 1. Sincronizar cámaras (archivo único por cámara) | `sync.py master.wav camA.mp4 camB.mp4 camW.mp4 --out sync.json` | desfase de cada cámara (confianza < 3: revisar con aplauso) |
| 2. Transcribir | `transcribe.py master.wav --out tr.json --modelo medium` | palabras con tiempo |
| 3. Quién habla | `voces.py tr.json --mic host=micA.wav --mic invitado=micB.wav --out tr_voces.json` | `quien` por palabra (o Scribe con OK) |
| 4. Reacciones | `caras.py camA.mp4 --out caras_A.json --offset <de sync>` (una por cámara cerrada) | serie de reacción y picos por cara |
| 4b. Emoción en la voz | `prosodia.py master.wav --transcripcion tr_voces.json --out prosodia.json` | agitación (volumen, tono, velocidad) y pausas largas |
| 5. Puntaje | Claude con `PROMPT-puntaje.md` sobre `tr_voces.json` + picos | `candidatos.json` (10–20 fragmentos puntuados) |
| 6. Cámaras | `camaras.py --config camaras.json --transcripcion tr_voces.json --tramos tramos.json --out edl.json` | lista de planos con el porqué de cada corte |
| 7. Corte limpio | `render.py edl.json --audio master.wav --formato 9:16 --encuadre encuadre.json --out corte.mp4` | 1080x1920 o 1920x1080, audio del master a −14 LUFS |
| 8. Subtítulos | `subtitulos.py edl.json tr_X_voces.json:offset --clave "pecado,miedo" --out corte.ass` y `ffmpeg -i corte.mp4 -vf ass=corte.ass` | Palabra por palabra, la que suena en color |
| 8. Acabado | motor oficial (`scripts/video/motor-f1`, render.js con w/h del PR #60) | subtítulos, firma, B-roll EXPANDED, música |

Probado el 14 dic con clips del F1 IPO (sync acierta 2,53 s sobre un corte de 2,5 s en un keyframe;
caras.py 4 cuadros/s ≈ 20x tiempo real en CPU; render 9:16 correcto). Falta probarlo con los RAW reales.
Aviso: si un plano pide segundos que la cámara no tiene, sale negro: revisar `sync.json` antes de renderizar.


**Cuota de Drive.** Cada lectura completa de un archivo público cuenta como descarga; tras unas pocas, Drive responde «Quota exceeded» por horas. Leer cada archivo una sola vez (audio y proxy en la misma pasada de `ingesta.py`) y guardar en disco los tramos de video que se van a montar.

## Pintura sobre el video real (16–17 dic)

| Módulo | Qué hace |
|---|---|
| `subtitulos_pintura.py` | Subtítulos en pintura (inicio en frío, `--tam 50`) o sobrios con pastilla blanca (`--sobrio`, resto del capítulo). |
| `puentes_intro.py` | Puentes real↔pintura con Seedance (start = cuadro real, end = cuadro del intro), alineados con `--alinea1`. |
| `pintura_ida_vuelta.sh` | Arma una animación de ida y vuelta: ida ×1,8 sin cuadros repetidos y vuelta ×2 que termina en el cuadro real de salida. Así no queda cara doble. |
| `alinea_pintura.py` | Mide la escala y el desplazamiento de un clip generado contra el cuadro real, antes de fundirlos. |
| `movimiento.py` | Mide cuánto se mueve una animación frente al referente. |

Métodos que funcionaron y que fallaron, con costos: ver `HANDOFF-traspaso-17dic` en la bóveda. Muse Video 2.0 `video_edit` repinta el video real con la boca real a 1 cr/s.
