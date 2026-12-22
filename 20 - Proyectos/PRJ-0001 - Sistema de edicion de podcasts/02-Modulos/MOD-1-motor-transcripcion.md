---
uid: "20261215-0213"
type: module
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [modulo, transcripcion, audio, eficiencia]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
---

# MOD-1-motor-transcripcion — Del RAW al mapa del episodio

## Objetivo
Pasar un podcast de ~1 h en varias cámaras a **un solo texto con tiempos, quién habla y las marcas de emoción de la voz**, de forma **tremendamente eficiente** (Santi, 15 dic): sin bajar los 4K y transcribiendo una sola vez.

## Alcance
- Incluye: leer la carpeta de Drive, sacar solo el audio, ordenar los clips en un reloj común, transcribir, separar voces, medir la prosodia y escribir `mapa.txt`.
- No incluye: elegir momentos (eso es [[MOD-2-workflow-narrativo]] y [[MOD-3-workflow-polemico]]) ni mirar caras ([[MOD-4-montaje-multicamara]]).

## Pasos

| Paso | Qué hace | Script | Tiempo (1 h de podcast) |
|---|---|---|---|
| 1. Ingesta solo audio | Lista la carpeta por enlace, salta los «._», saca WAV 16 kHz mono por clip **leyendo la URL** con `ffmpeg -discard:v all`; anota cámara, id, duración y `creation_time` | `ingesta.py --solo-audio` | ~2 min (medido con 8 clips) |
| 2. Reloj común | Posición gruesa por `creation_time`, ajuste fino por correlación del audio (±8 s, 10 ms); arma `master.wav` con la cámara de referencia y rellena con la que sí grabó | `linea.py --ref GENERAL` | ~1 min |
| 3. Transcribir | **Una sola vez**, sobre el master: palabras con tiempo | `transcribe.py --modelo medium` | ~30 min en CPU de 4 núcleos (medium ≈ 0,5x) |
| 4. Quién habla | Por micrófono: gana el que más suena en cada palabra. Con un solo micrófono: huella de voz y k-medias | `voces.py` o `diariza.py` | ~2 min |
| 5. Emoción en la voz | Energía, tono y velocidad contra lo normal de cada persona; `agitacion`; pausas > 1,5 s | `prosodia.py` | ~2 min |
| 6. Mapa | Texto compacto con ⟨pausa⟩ ⟨↑voz⟩ ⟨lento⟩ ⟨risa?⟩ para que Claude lea todo de una vez | `mapa.py` | segundos |

**«Relacionar textos» entre cámaras** (Santi, 15 dic): como todas las cámaras quedan en el mismo reloj, el texto es uno solo y cada palabra sabe qué cámaras la grabaron. Si una parte solo la grabó una cámara, se transcribe desde esa.

## Datos y automatizaciones
Archivos: `manifiesto.json`, `linea.json`, `master.wav`, `tr_voces.json`, `prosodia.json`, `mapa.txt` ([[CTX-modelo-datos]]). Componentes: [[CMP-whisper-local]], [[CMP-huella-de-voz]].

## Criterio de aceptación
- [ ] Ningún 4K completo bajado para transcribir.
- [ ] Todas las cámaras en un reloj común con confianza ≥ 2,5 (o aviso).
- [ ] `mapa.txt` con quién habla y marcas de emoción en todo el episodio.

## 🔗 Relacionado
- [[_index]]
- [[RUN-procesar-episodio]]
- [[ADR-0001-solo-audio-desde-drive]]
