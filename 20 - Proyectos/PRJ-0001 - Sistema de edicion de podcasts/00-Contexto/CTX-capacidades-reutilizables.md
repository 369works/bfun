---
uid: "20261215-0211"
type: context
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [capacidades, reutilizable, replicable, catalogo, firme]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
resumen: "Catálogo de cada funcionalidad reutilizable que dejó B-Fun (por ejemplo, clasificar video según su texto): qué hace, entrada, salida, dónde está, estado y para qué otros clientes sirve."
---

# CTX-capacidades-reutilizables — Lo que 369 ya sabe hacer gracias a B-Fun

> **Por qué existe (Santi, 15 dic 2026):** «lo aprendido es el valor de 369works en el tiempo, así que tenemos que garantizar que nuestro trabajo sea replicable en el futuro cuando lo necesitemos… por ejemplo, hacer una clasificación de video según texto; en fin, cada funcionalidad reutilizable».
>
> **Cómo se usa:** antes de construir algo para cualquier cliente, buscar aquí si ya existe. Cada capacidad es una pieza suelta con entrada y salida claras: se puede usar sola o encadenada. Cuando se agregue o se mejore una, se actualiza esta tabla el mismo día.
>
> Estado: **probado** (corrió con material real) · **probado en prueba** (corrió con otro material, falta el real) · **escrito** (código o prompt listo, sin correr).

## Catálogo

| # | Capacidad | Entrada → salida | Dónde está | Estado | Sirve también para |
|---|---|---|---|---|---|
| C1 | **Sacar solo el audio de videos pesados en Drive**, sin bajarlos | Carpeta de Drive por enlace → WAV 16 kHz por clip + `manifiesto.json` | `motor/ingesta.py --solo-audio` ([[ADR-0001-solo-audio-desde-drive]]) | **Probado** (8 clips en 2 min) | Cualquier cliente que entregue video largo: entrevistas, clases, webinars, reuniones |
| C2 | **Reloj común multicámara** sin claqueta | Varios clips de varias cámaras → inicio de cada clip en una sola línea de tiempo + audio master | `motor/linea.py`, `motor/sync.py` | **Probado** (confianza 3,9 a 4,6 en el piloto) | Eventos, entrevistas, rodajes con varios celulares |
| C3 | **Transcripción local palabra por palabra** | Audio → `tr.json` con tiempo de cada palabra | `motor/transcribe.py` ([[CMP-whisper-local]]) | **Probado** (47 min, más rápido que tiempo real) | Subtítulos, actas, buscar frases, todo lo de abajo |
| C4 | **Quién habla** | Transcripción + audio de cada micrófono, o un solo audio → `quien` en cada palabra | `motor/voces.py` (por micrófono), `motor/diariza.py` (huella de voz, [[CMP-huella-de-voz]]) | **Probado** (ECAPA anclado; quedan segmentos sin asignar) | Actas de reunión, podcasts, entrevistas de ventas |
| C5 | **Emoción en la voz** | Audio + transcripción → por segundo: voz que sube, se acelera, se quiebra; habla lenta; pausas largas | `motor/prosodia.py` | **Probado** (41 picos, 54 pausas en el piloto) | Detectar momentos fuertes en llamadas, testimonios, clases |
| C6 | **Mapa del episodio para que un LLM lo lea de una vez** | Transcripción + prosodia → `mapa.txt` (texto con quién y marcas ⟨pausa⟩ ⟨↑voz⟩ ⟨lento⟩ ⟨risa?⟩) | `motor/mapa.py` | **Probado** (bastó para predecir el arco) | Resumir cualquier audio largo sin perder la emoción |
| C7 | **Clasificar video según su texto** (tema, tipo de polémica, detonante, tono) | `mapa.txt` → cada momento con tipos: religioso, ideológico, controversial, sustancias, muerte, sexualidad, emocional, sentimental, intelectual profundo, humor, desacuerdo | `motor/PROMPT-polemico.md` paso 1–2 ([[MOD-3-workflow-polemico]]) | **Probado** (12 momentos, 6 tipos) | Clasificar el archivo de contenido de cualquier marca, armar series por tema, moderar |
| C8 | **Puntaje de viralidad con rúbrica ponderada** | Fragmentos → puntaje 0–100 por criterio (scroll 25, curiosidad 20, compartidos 15, claridad 15, debate 10, visual 10, episodio 5) | `motor/PROMPT-puntaje.md` ([[CTX-manual-nuggets]]) | **Probado** (top 5 virales) | Elegir clips de cualquier video largo; la rúbrica se cambia por la del cliente |
| C9 | **Hilo narrativo y resumen editado** de 1 h a 4–5 min | `mapa.txt` → hilo argumental, mapa por bloques, momentos clave, guion con duración de cada pieza | `motor/PROMPT-narrativo.md` ([[MOD-2-workflow-narrativo]]) | **Probado** (guion de 4:40 en 17 piezas) | Resúmenes de conferencias, tráilers de cursos, recaps de eventos |
| C10 | **Reacciones de la cara solo donde importa** | Video (proxy) + tramos → serie de reacción y picos por persona, también del que escucha | `motor/caras.py` ([[CMP-mediapipe-caras]], [[ADR-0002-caras-solo-en-candidatos]]) | Probado en prueba (~20x tiempo real en CPU a 4 cuadros/s) | Testimonios, castings, elegir la mejor toma de un vocero |
| C11 | **Elegir la cámara de cada instante con el porqué** | Transcripción + caras + tramos → `edl.json` con cada corte explicado | `motor/camaras.py` ([[MOD-4-montaje-multicamara]]) | Escrito | Cualquier multicámara; reemplaza el «solo quien habla» |
| C12 | **Corte limpio 16:9 o 9:16** con recorte en la cara y push-in | `edl.json` + audio master → MP4 1080 a −14 LUFS | `motor/render.py` | Probado en prueba | Sacar vertical y horizontal del mismo material |
| C13 | **Exportar la edición a Premiere** | `edl.json` → XML (FCP7) que abre sobre los 4K originales | `motor/premiere.py` | Escrito (fuera del demo) | Entregar a editores humanos del cliente sin pelear con su flujo |
| C14 | **Copiar la estética de un referente** (medir cortes, ritmo, color, silencios y comparar) | Video referente → ficha + tablero verde/rojo | Repo 369works, workflow EST (PR #62: `diseca.py`, `ficha.py`, `compara.py`, `alinea_musica.py`) | De la otra cuenta | Medir la manosfera ([[BLK-0003-referentes-manosfera]]) y cualquier estilo que pida un cliente |
| C15 | **Cortes al silencio real** | `edl.json` + audio master (+ palabras) → cada inicio y final de segmento movido al silencio o valle de energía más cercano, con aire de 0,35 s; une segmentos pegados | `motor/ajustar_cortes.py` | **Probado** (v4 de la misa: 6 uniones en mitad de palabra corregidas) | Cualquier corte armado desde una transcripción: los tiempos de Whisper se corren 50–500 ms |
| C16 | **Subtítulos con identidad de marca** | `edl.json` + transcripción + quién habla → `.ass` con caja de marca, palabras clave en color, voz del host en otro color, rótulo de nombre la primera vez | `motor/subtitulos.py --estilo bfun` | **Aprobado por Santi** (15 dic) | Cambiar colores y fuente por los de otra marca |
| C17 | **Sello animado y cierre de marca** | Duración → capa transparente con el símbolo que nace y queda girando arriba a la derecha; tarjeta final «Mira el episodio completo» | `motor/marca.py` | Probado en la nube | Cualquier formato corto de un canal: identidad + llamada a la acción |
| C18 | **Render en el computador del cliente** con capas hechas en la nube | `edl.json` + capas → MP4 limpio y con diseño | `viral_mac.sh`, `capitulo_mac.sh` (Remote Control) | **Probado** | Clientes con material pesado o bloqueado en Drive |

## Cómo se encadenan (receta corta)

- **«Encuéntrame lo polémico de este video»:** C1 → C3 → C5 → C6 → C7 → C8.
- **«Resúmeme esta hora en 4 minutos»:** C1 → C2 → C3 → C4 → C5 → C6 → C9 → C10 → C11 → C12.
- **«Clasifica todo mi archivo por tema»:** C1 → C3 → C7 (sin caras ni render).

El paso a paso ejecutable está en [[RUN-procesar-episodio]]. Ejemplo real de salida: [[CTX-resultados-piloto]].

## 🔗 Relacionado

- [[PRJ-0001]]
- [[CTX-arquitectura]]
- [[CTX-aprendizajes]]
- [[COD-motor-bfun]]

| C-intro | **Intro de pintura animada por metamorfosis** (estética de un referente, sin cortes) | Referente → 3 cuadros guía de estilo → N cuadros clave (gpt_image_2_6 + image_references, 1 cr c/u) → N−1 metamorfosis Seedance 2.5 (start_image k, end_image k+1, 4 s) → recorte del final quieto, ×1,5–2, en dos (12 fps), concat | `motor/movimiento.py` para medir; prompts en /mnt/project-files/b-fun/intro_pintura/guion_intro_pintura.md | Prueba aprobada por Santi (16 dic: «me re contra fascinó») | Intros y aperturas de cualquier marca: copiar la estética y el ritmo de un referente |
| C-graf-pintura | **Infografías en pintura líquida** (sin créditos): manchas que se vierten con goteos, inundación de color, trazos de pincel, pirámide 3D girando y salida derretida; animado en dos (12 fps) | `motor/pintura.py` (primitivas) + `motor/graficos_pintura.py` (tiempos desde palabras_master.json); capa qtrle recortada a su región (x/y en graficos_resto.json); `motor/intro_pintura.py` sube el intro a 1080p con rótulo y sonido sintetizado | `capitulo_mac.sh` (INTRO=, capas con x/y) | Último demo del capítulo (16 dic) | Gráficas explicativas de cualquier pieza con estética de pintura/collage |
| C-sub-pintura | **Subtítulos y presentaciones en pintura líquida** (sin créditos): brochazo crema con bordes orgánicos y gotas redondas (metabolas: difuminar + umbral) que entra derramándose y gotea; letra Bricolage Grotesque 800 negra, palabra clave roja; presentación = NOMBRE en mancha amarilla + papel en mancha roja | `motor/subtitulos_pintura.py capa.ass cuadros/ salida.mov` (lee los estilos S/N/L del .ass del capítulo) | capa qtrle argb para `capitulo_mac.sh` (cold_v.mov / resto_v.mov) | Muestra del 17 dic | Subtítulos con estética de marca de cualquier podcast |
| C-pintura-real | **Pintura que cae sobre el video real antes del puente** y **persona que se vuelve pintura y vuelve** | `motor/pintura_entrada.py` recorta la pintura del propio puente Seedance (diferencia contra el cuadro real + saturación) y la hace bajar desde arriba; momento de persona: Seedance start_image = cuadro real, ida ×1,8 + vuelta en reversa ×2, fundidos 0,3 s, entra por `graficos_resto.json` (formato pintura) | `puentes_intro.py --t1 0.7:2.0 --vel1 0.65 --fundido-entrada 0 --vel2 0.7 --fundido 0.6` | Muestra del 17 dic | Transiciones real↔pintura atadas a lo que se dice (12 cr por momento a 480p) |
