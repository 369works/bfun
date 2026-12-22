---
uid: "20261215-0209"
type: context
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [arquitectura, pipeline, motor]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
resumen: "Arquitectura del sistema B-Fun: del RAW en Drive a los dos cortes (capítulo y viral), con el motor de transcripción y las tres capas de señales."
---

# CTX-arquitectura — Cómo funciona el sistema

> Idea central: **el texto y el ritmo del audio predicen; la imagen solo confirma.** Se transcribe una sola vez desde el audio, se lee la narrativa y la emoción, y solo en los candidatos se miran las caras. Así una hora de podcast no obliga a analizar cuadro a cuadro tres cámaras en 4K.

## Diagrama

```mermaid
flowchart TD
  D[Drive: RAW 4K HEVC de cada cámara] -->|ffmpeg solo audio por URL| A[MOD-1 Motor de transcripción]
  A --> A1[ingesta: WAV 16 kHz por clip + manifiesto]
  A1 --> A2[linea: reloj común + audio master]
  A2 --> A3[transcribe: Whisper palabra por palabra]
  A3 --> A4[voces / diariza: quién habla]
  A4 --> A5[prosodia: voz que sube, habla lenta, pausas]
  A5 --> M[mapa.txt: texto + quién + marcas de emoción]
  M --> N[MOD-2 Workflow NARRATIVO]
  M --> P[MOD-3 Workflow POLÉMICO]
  N -->|hilo, momentos clave, guion 4–5 min| C[candidatos con ini/fin]
  P -->|clasificación por tipo, rúbrica, 5 virales| C
  C -->|solo esos segundos| F[caras: MediaPipe en cada cámara]
  F --> K[MOD-4 Montaje multicámara: camaras -> edl.json]
  K --> R[render: corte limpio 16:9 o 9:16, audio master -14 LUFS]
  R --> X[Acabado: subtítulos, firma 5 s, B-roll, música]
  X --> O1[Capítulo 4–5 min 16:9]
  X --> O2[Viral 20–45 s 9:16]
```

## Las tres capas de señales (la ventaja contra el editor actual)

| Capa | Qué mide | Herramienta | Costo |
|---|---|---|---|
| **Qué se dice** | Texto palabra por palabra, quién lo dice, tema, tipo de polémica, puntaje con la rúbrica | Whisper local + Claude con los prompts | 0 |
| **Cómo suena** | Volumen, tono y velocidad contra lo normal de **esa** persona; pausas largas; risas | `prosodia.py` | 0 |
| **Cómo se reacciona** | Cejas, boca, sonrisa, giro de cabeza contra la cara neutra de cada persona, también del que escucha | MediaPipe Face Landmarker, **solo en candidatos** | 0 |

La cámara de cada instante sale de las tres capas, no solo de quién habla ([[MOD-4-montaje-multicamara]]).

## Mapa contra la automatización modular que pide el cliente

| Módulo del cliente | Dónde vive aquí |
|---|---|
| IA 01 análisis y transcripción | [[MOD-1-motor-transcripcion]] |
| IA 02 storytelling, hook y selección | [[MOD-2-workflow-narrativo]] y [[MOD-3-workflow-polemico]] |
| IA 03 investigación y definiciones | Paso de verificación de cada workflow (afirmaciones por verificar); capa EXPANDED pendiente |
| IA 04 dirección visual y prompts | Acabado (motor oficial de 369) y [[MOD-5-firma-e-intro]] |
| IA 05 montaje multicámara, sonido y subtítulos | [[MOD-4-montaje-multicamara]] |
| Revisión humana | Santi aprueba antes de publicar (la compuerta formal queda para después) |

## Stack

| Pieza | Dónde corre | Por qué |
|---|---|---|
| Scripts Python + ffmpeg (`motor/`) | Máquina de trabajo (sesión de Claude en la nube o la Mac de 369) | Lo pesado no cabe en n8n Cloud |
| faster-whisper (modelo medium, CPU int8) | Igual | Gratis, palabra por palabra ([[CMP-whisper-local]]) |
| SpeechBrain ECAPA (huella de voz) | Igual | Quién habla cuando hay un solo micrófono ([[CMP-huella-de-voz]]) |
| MediaPipe Face Landmarker | Igual | Reacciones por cara, gratis en CPU ([[CMP-mediapipe-caras]]) |
| Claude | Sesión | Lee `mapa.txt` con los prompts de los workflows |
| Motor oficial de montaje de 369 (`render.js` con ancho y alto) | Repo 369works | Acabado: subtítulos, firma, B-roll, música |
| n8n Cloud + Supabase/Hoja | Después del demo | Orquestar: carpeta nueva → máquina → tabla de candidatos → aprobación |

## 🔗 Relacionado

- [[PRJ-0001]]
- [[CTX-modelo-datos]]
- [[CTX-capacidades-reutilizables]]
- [[COD-motor-bfun]]
