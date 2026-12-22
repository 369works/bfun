---
uid: "20261215-0210"
type: context
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [datos, archivos, json]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
resumen: "Qué archivos intermedios produce el motor y para qué sirve cada uno (manifiesto, linea, transcripción, prosodia, mapa, candidatos, edl)."
---

# CTX-modelo-datos — Los archivos del sistema

> El sistema guarda todo en archivos JSON y de texto por episodio (carpeta `trabajo/`), sin base de datos en el demo. Cada paso lee el anterior, así que **cualquier paso se puede repetir o corregir a mano sin rehacer lo demás**.

| Archivo | Lo produce | Qué guarda | Lo usa |
|---|---|---|---|
| `manifiesto.json` | `ingesta.py` | Por clip: cámara, nombre, id de Drive, duración, `creation_time`, rutas del WAV y del proxy | `linea.py` |
| `linea.json` + `master.wav` | `linea.py` | Inicio y fin de cada clip en el **reloj común**, confianza del ajuste; audio master del episodio | todo lo demás |
| `tr.json` / `tr_voces.json` | `transcribe.py` → `voces.py` o `diariza.py` | Segmentos y palabras con tiempo; `quien` en cada palabra | prosodia, mapa, cámaras |
| `prosodia.json` | `prosodia.py` | Por segundo: energía, tono y velocidad en z por persona, `agitacion`; pausas > 1,5 s | `mapa.py` |
| `mapa.txt` | `mapa.py` | El episodio en texto compacto: `[mm:ss] Quién: texto` con ⟨pausa⟩ ⟨↑voz⟩ ⟨lento⟩ ⟨risa?⟩ | Claude en los dos workflows |
| `candidatos.json` | Claude con `PROMPT-narrativo.md` / `PROMPT-polemico.md` | Fragmentos: ini, fin, cita literal, tipo, detonante, puntaje, función en el arco | `caras.py`, `camaras.py` |
| `caras_<CAM>.json` | `caras.py` | Serie de reacción por cara y picos (sonrisa, sorpresa, ceño, boca, giro) | `camaras.py` |
| `tramos.json` | El workflow | Tramos a montar (`ini`, `fin`, `modo` raw/expanded, `clave`) | `camaras.py` |
| `edl.json` | `camaras.py` | Lista de planos: cámara, segundos de origen, zoom y **el porqué de cada corte** | `render.py` (y `premiere.py`, después) |
| `corte.mp4` | `render.py` | Corte limpio sin texto, 1920x1080 o 1080x1920, audio del master a −14 LUFS | Acabado en el motor oficial |

## 🔗 Relacionado

- [[CTX-arquitectura]]
- [[COD-motor-bfun]]
