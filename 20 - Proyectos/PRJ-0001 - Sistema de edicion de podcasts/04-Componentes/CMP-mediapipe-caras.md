---
uid: "20261215-0224"
type: component
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [componente, caras, mediapipe, reacciones]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
decided_in: "[[ADR-0002-caras-solo-en-candidatos]]"
---

# CMP-mediapipe-caras — Reacciones con MediaPipe Face Landmarker

- **Qué es:** 52 medidas de la cara (cejas, ojos, boca, sonrisa, mandíbula) y pose de la cabeza, por cada cara del cuadro. Gratis, CPU.
- **Cómo mide:** la línea base de cada cara es su mediana en el tramo; la reacción es cuánto se aleja de su propia cara neutra (no compara personas). Suavizado 0,5 s; picos con z ≥ 2: sonrisa, sorpresa, ceño, boca, giro.
- **Velocidad:** ~20x tiempo real a 4 cuadros/s, 640 px. Por eso **solo en candidatos**.
- **Elegido frente a:** Py-Feat (también gratis) y Hume AI (48 emociones, pago).
- **Instalar:** `pip install mediapipe opencv-python-headless` + `apt-get install libegl1 libgles2` + modelo `face_landmarker.task` (`https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task`).
- **Script:** `motor/caras.py`.

## 🔗 Relacionado
- [[_index]]
- [[MOD-4-montaje-multicamara]]
