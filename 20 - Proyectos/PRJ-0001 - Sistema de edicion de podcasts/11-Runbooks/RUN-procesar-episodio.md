---
uid: "20261215-0237"
type: runbook
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [runbook, episodio, replicable]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
last_reviewed: "2026-12-15"
---

# RUN-procesar-episodio — De la carpeta de Drive al capítulo y al viral

## Propósito
Procesar **cualquier episodio nuevo** de B-Fun (o de otro cliente con un podcast multicámara) siguiendo exactamente lo que funcionó en el piloto. Una persona o una sesión de Claude lo ejecuta sin tener que preguntar.

## Cuándo se ejecuta
Manual, cada vez que el cliente sube un episodio a Drive. Después del demo: n8n lo dispara al ver una carpeta nueva.

## Antes de empezar
1. Leer [[CTX-reglas-firmes]] y [[CTX-direccion-creativa]].
2. Pedir al cliente: **cada cámara con su nombre** (`IMG_xxxx_CAMARA_<NOMBRE>`), en una carpeta compartida por enlace, y el `.prproj` si existe.
3. Revisar la carpeta: pesos (descartar «._» de 4 KB), cámaras y **cobertura de cada cámara**. Si una persona no tiene cámara propia en algún tramo, avisar antes de prometer cortes ([[CTX-aprendizajes]] A4, A16).

## Pasos
```bash
cd motor
# 1. Solo audio desde Drive (sin bajar video)
python3 ingesta.py --camara GENERAL=<id> --camara ITALO=<id> --camara MEL=<id> --out ../trabajo/ --solo-audio
# 2. Reloj común + audio master
python3 linea.py ../trabajo/manifiesto.json --ref GENERAL --out ../trabajo/linea.json --master ../trabajo/master.wav
# 3. Transcribir una sola vez
python3 transcribe.py ../trabajo/master.wav --out ../trabajo/tr.json --modelo medium
# 4. Quién habla (por micrófono o, con una sola cámara, por huella de voz anclada)
python3 voces.py ../trabajo/tr.json --mic Mel=<wav_mel> --mic Italo=<wav_italo> --out ../trabajo/tr_voces.json
#    o: python3 diariza.py --tr ../trabajo/tr.json --wav ../trabajo/master.wav --ancla "Italo=<wav_cerca>,<wav_ref>,<offset>" --personas 2
# 5. Emoción en la voz
python3 prosodia.py ../trabajo/master.wav --transcripcion ../trabajo/tr_voces.json --out ../trabajo/prosodia.json
# 6. Mapa para Claude
python3 mapa.py --tr ../trabajo/tr_voces.json --prosodia ../trabajo/prosodia.json --out ../trabajo/mapa.txt
```
7. **Workflow NARRATIVO:** Claude lee `mapa.txt` con `PROMPT-narrativo.md` → hilo, bloques, momentos clave, guion de 4–5 min ([[MOD-2-workflow-narrativo]]).
8. **Workflow POLÉMICO:** Claude lee `mapa.txt` con `PROMPT-polemico.md` + `PROMPT-puntaje.md` → clasificación por tipo, puntajes, top 5 virales ([[MOD-3-workflow-polemico]]).
9. **Mirar el hilo narrativo con Santi** antes de pedir más cámaras o montar (regla 8).
10. Caras **solo en los tramos elegidos**: `python3 caras.py <proxy> --desde S --hasta S --offset <de linea.json> --out caras_<CAM>.json`.
11. Cámaras y render: `camaras.py` → `edl.json` → `render.py --formato 16:9` (capítulo) o `--formato 9:16` (viral) ([[MOD-4-montaje-multicamara]]).
12. Acabado en el motor oficial de 369: subtítulos, firma de 5 s, B-roll, música.
13. **Santi ve el corte y da su OK** antes de entregarlo o publicarlo.

## Verificación de éxito
- `linea.json` con confianza ≥ 2,5 en todos los clips.
- Hilo narrativo con pregunta, escalada, giro y cierre; cada cita literal.
- Ningún plano en negro ni corte a mitad de palabra.
- Se cumple el checklist del cliente ([[CTX-direccion-creativa]]).

## Qué NO hacer
- No bajar los 4K enteros para transcribir.
- No medir caras en el episodio completo.
- No generar nada con créditos (Higgsfield, ElevenLabs) sin cotizar y sin el OK de Santi sobre los cuadros finales.
- No publicar una frase sacada de contexto ni presentar una sustancia como recomendación.
- No escribir llaves ni tokens en el repo.

## Al terminar
Sumar a [[CTX-aprendizajes]] lo que funcionó o falló, actualizar [[CTX-capacidades-reutilizables]] si cambió una capacidad, y dejar la sesión en la bitácora (`09-Bitacora/AAAA-MM-DD-slug`).

## 🔗 Relacionado
- [[_index]]
- [[CTX-arquitectura]]
- [[COD-motor-bfun]]
