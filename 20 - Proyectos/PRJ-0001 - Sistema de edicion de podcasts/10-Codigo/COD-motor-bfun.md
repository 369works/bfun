---
uid: "20261215-0236"
type: note
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [codigo, motor, scripts]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
---

# COD-motor-bfun — Foto del código del motor

> El código vive en `motor/` en la raíz de este repo (se muda desde `scripts/video/bfun/` del PR #65 de `369works-co/369works`). Python 3 + ffmpeg, todo gratis y en CPU. Esta nota es la foto, no la documentación: el uso de cada script está en su cabecera.

| Script | Qué hace | Capacidad | Estado (15 dic) |
|---|---|---|---|
| `ingesta.py` | Lista una carpeta de Drive por enlace; audio WAV 16 kHz (y proxy 960 px si no es `--solo-audio`); `manifiesto.json` | C1 | Probado |
| `linea.py` | Reloj común por `creation_time` + correlación de audio; `master.wav` | C2 | Probado |
| `sync.py` | Desfase entre archivos únicos por cámara (correlación FFT) | C2 | Probado |
| `transcribe.py` | faster-whisper palabra por palabra | C3 | Probado |
| `voces.py` | Quién habla por micrófono | C4 | Probado en prueba |
| `diariza.py` | Quién habla por huella de voz (ECAPA + k-medias + anclas) | C4 | Probado |
| `prosodia.py` | Agitación, habla lenta y pausas por persona | C5 | Probado |
| `mapa.py` | `mapa.txt` para Claude | C6 | Probado |
| `PROMPT-narrativo.md` | Workflow 1 | C9 | Probado |
| `PROMPT-polemico.md` | Workflow 2 | C7 | Probado |
| `PROMPT-puntaje.md` | Rúbrica ponderada | C8 | Probado |
| `caras.py` | MediaPipe por cámara, picos de reacción | C10 | Probado en prueba |
| `camaras.py` | Reglas de cámara → `edl.json` | C11 | Escrito |
| `render.py` | Corte limpio 9:16 o 16:9, −14 LUFS; zoom «punch» al 115 % centrado en la cara; lee por URL con la variable `BFUN_CA` | C12 | Probado en prueba |
| `subtitulos.py` | Subtítulos `.ass` palabra por palabra: la palabra que suena en color, las claves más grandes | C15 | Escrito |
| `premiere.py` | `edl.json` → XML FCP7 para Premiere | C13 | Escrito (fuera del demo) |

**Dependencias:** `pip install faster-whisper mediapipe opencv-python-headless speechbrain numpy` · `apt-get install ffmpeg libegl1 libgles2` · modelo `face_landmarker.task` ([[CMP-mediapipe-caras]]).
**Acabado:** motor oficial de 369 (`render.js` con ancho y alto, repo `369works-co/369works`).

## 🔗 Relacionado
- [[_index]]
- [[CTX-capacidades-reutilizables]]
- [[CTX-modelo-datos]]
