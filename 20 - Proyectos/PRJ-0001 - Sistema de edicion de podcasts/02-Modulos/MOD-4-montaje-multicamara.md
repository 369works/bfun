---
uid: "20261215-0216"
type: module
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [modulo, montaje, multicamara, caras, render]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
---

# MOD-4-montaje-multicamara — Elegir la toma y renderizar

## Objetivo
Convertir los tramos elegidos por los workflows en un corte donde **la cámara de cada instante tiene un porqué**: quién habla, quién reacciona, cuándo abrir y cuándo cerrar. Es la respuesta directa a la queja del cliente («su editor solo mostraba a quien habla»).

## Alcance
- Incluye: medir caras solo en los tramos, elegir cámara por reglas, bajar solo los segundos elegidos, render limpio 16:9 o 9:16.
- No incluye: subtítulos, firma, B-roll y música (los pone el motor oficial de 369 en el acabado).

## Pasos
1. **Caras en los candidatos** (`caras.py --desde --hasta`): MediaPipe a 4 cuadros/s, 640 px; reacción = distancia a la cara neutra de esa persona (mediana); picos con z ≥ 2: sonrisa, sorpresa, ceño, boca, giro. También para el que escucha. [[CMP-mediapipe-caras]]
2. **Cámaras** (`camaras.py`), reglas v1:
   1. Base: primer plano de quien habla.
   2. Si quien escucha tiene un pico de reacción mientras el otro habla: corte a él **0,8–2 s** y volver.
   3. Al empezar un tramo o un cambio de tema: plano general (máx. 2,5 s).
   4. Frase clave: primer plano con **push-in** lento.
   5. Silencio con valor (> 0,8 s): se queda en la cara de quien habló último.
   6. **Los cortes caen en el hueco entre palabras** más cercano, nunca a mitad de palabra.
   7. Plano mínimo 1,2 s; máximo 8 s (12 s en RAW).
   En el **viral** se ajusta: planos de 1–2,5 s y zoom en cada reacción ([[MOD-3-workflow-polemico]]).
3. **Render** (`render.py`): el audio sale **siempre del master** (sin saltos entre micrófonos); 9:16 recorta centrado en la cara (`encuadre.json`); push-in 100 % → 108 %; salida 1080x1920 o 1920x1080, 30 fps, H.264 crf 17, AAC 320k, −14 LUFS.
4. **Acabado** en el motor oficial de 369 (`render.js` con ancho y alto, repo 369works PR #60): subtítulos, firma de 5 s, B-roll EXPANDED, música.

**Aviso medido:** si un plano pide segundos que la cámara no grabó, sale negro. Revisar la cobertura (`linea.json`) antes de renderizar ([[BLK-0001-cobertura-camaras]]).

## Criterio de aceptación
- [ ] Cada corte del `edl.json` tiene su razón (habla, reacción, arranque, clave, silencio).
- [ ] Ningún corte a mitad de palabra.
- [ ] Al menos una reacción del que escucha por minuto en el capítulo.
- [ ] Las personas se ven bien en todos los planos.

## 🔗 Relacionado
- [[_index]]
- [[ADR-0002-caras-solo-en-candidatos]]
- [[ADR-0003-demo-render-propio]]
