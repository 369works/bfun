---
uid: "20261215-0212"
type: context
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [aprendizajes, lecciones, replicable]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
resumen: "Lo que aprendimos en B-Fun y que cambia cómo trabajamos la próxima vez: medido, con fecha y con la regla que deja."
---

# CTX-aprendizajes — Lo que aprendimos (y la regla que deja cada cosa)

> Esta nota es el valor que queda del proyecto. Cada aprendizaje tiene **qué pasó**, **el dato** y **la regla** que se aplica desde ahora. Se suma una línea cada vez que algo funcione o falle. Los resultados del piloto están en [[CTX-resultados-piloto]].

| # | Qué pasó | Dato | Regla que deja |
|---|---|---|---|
| A1 | Para transcribir no hace falta bajar los 4K: ffmpeg lee el audio directo desde la URL de Drive y descarta el video | 8 clips en 2 min, nada pesado en disco (frente a ~27 min solo de descarga para 3 cámaras de 1 h) | **Primero solo audio.** El video se baja después y solo en los segundos elegidos ([[ADR-0001-solo-audio-desde-drive]]) |
| A2 | La primera carpeta parecía completa pero solo tenía 4 clips; el resto eran archivos «._» del Mac | Los «._» pesan 4 KB y no tienen video | **Antes de procesar, revisar el peso de cada archivo** y saltar los «._» (ya lo hace `ingesta.py`) |
| A3 | El proyecto de Premiere del cliente dice exactamente qué clips forman el episodio | 24 clips: 6 GENERAL, 10 ITALO, 8 MEL | **Usar el `.prproj` como inventario** para saber qué falta subir |
| A4 | «Un video por cámara» no cubrió todo el episodio | 3 cámaras solo 10 min; los otros 36,7 min solo en MEL | **Medir la cobertura de cada cámara antes de prometer cortes entre cámaras**; el hilo narrativo decide si hace falta subir más ([[BLK-0001-cobertura-camaras]]) |
| A5 | Los relojes de dos iPhone no coinciden | Diferencias de varios segundos; `creation_time` tiene precisión de 1 s | Posición gruesa por la hora del archivo y ajuste fino por el audio en una ventana de ±8 s |
| A6 | Analizar caras cuadro a cuadro en 3 cámaras de 1 h es caro y no hace falta | El texto y el ritmo del audio ya marcan los candidatos | **Caras solo en los candidatos**, unos segundos alrededor ([[ADR-0002-caras-solo-en-candidatos]]) |
| A7 | Los servicios del mercado (Opus Clip, AutoPod, Eddie AI…) cortan por quién habla | Una prueba publicada de Opus Clip: 3 de 14 clips listos | Nuestra ventaja es **cortar a la reacción del que escucha** y explicar cada corte ([[CTX-referentes]]) |
| A8 | Al proponer extras «pro» (XML de Premiere, compuerta, calibración, aprendizaje), Santi recortó el alcance | «Ahora es un demo, sin exagerar» | **En un demo: lo mínimo que muestra el valor.** Lo demás se ofrece como «después», en una línea ([[ADR-0003-demo-render-propio]]) |
| A9 | El intro actual dice «By BABEL» y el PDF pide quitar «Por Babel» | Contradicción del cliente | **Cuando el material del cliente y su dirección creativa chocan, manda la dirección creativa** |
| A10 | El PDF pide episodio de 10 min y nuggets de 15–30 s; Santi pide 4–5 min y 20–45 s | — | Se comprime la arquitectura del PDF en proporción y se deja la tabla de equivalencias ([[CTX-direccion-creativa]]) |
| A11 | No encontramos un análisis serio publicado de cómo editan los clips de manosfera | Búsqueda del 14 dic | **Lo que no está medido se mide nosotros** con el workflow EST antes de copiar un estilo |

| A12 | El mapa compacto (texto + ⟨pausa⟩ ⟨↑voz⟩ ⟨lento⟩) bastó para predecir el arco completo del episodio **sin mirar un solo cuadro** | Hilo de 14 bloques, guion de 4:40 en 17 piezas, 12 polémicas en 6 tipos ([[CTX-resultados-piloto]]) | **La regla 6 de Santi funciona:** texto y ritmo primero; las caras solo confirman |
| A13 | Las pausas largas y el habla lenta caen justo donde alguien reflexiona o se emociona | 54 pausas > 1,5 s y 41 picos de voz agitada; los mejores planos de reacción están en esas marcas | Buscar los planos de reacción **en las pausas**, no al azar |
| A14 | El reloj entre cámaras se cruzó por audio sin claqueta | Confianza de la correlación de envolventes: 3,9 a 4,6 | La sincronía por audio es suficiente con iPhones; claqueta solo si la confianza baja de 2,5 |
| A15 | La huella de voz (ECAPA) **anclada al micrófono más cercano** separa bien a las personas cuando hay una sola cámara | Quedaron segmentos de voz sin asignar | Anclar siempre la diarización a un micrófono cercano; revisar a mano los segmentos sin asignar |
| A16 | El oro del episodio cayó justo donde solo grabó una cámara, y esa cámara encuadra solo a la host | Italo habla 25 de esos 37 min y no aparece en cuadro | **Antes de grabar o de pedir material: cada persona necesita su propia cámara durante todo el episodio.** Para el demo, pedir solo las cámaras del tramo que el hilo narrativo marca |
| A17 | Faster-whisper medium int8 con todos los núcleos fue más rápido que tiempo real; sacar el audio de 8 tomas (~7 GB) tomó 2 min 12 s | Medido el 15 dic | Una hora de podcast: transcrita en menos de una hora en CPU, sin servicios pagos |
| A18 | Un episodio de conversación cómplice no trae desacuerdo abierto | 0 desacuerdos entre Mel e Italo | El viral polémico se apoya en **afirmaciones contundentes de una persona**; el debate lo pone el público con la pregunta final |
| A19 | **PRINCIPIO BASE (Santi, 15 dic):** el capítulo v1/v2 cambiaba de cámara cada cierto tiempo y mostraba sobre todo al invitado; Santi lo rechazó: «seguir la narrativa en un podcast es seguir una conversación de dos personas, no solo una» | v1: 55 planos cortados por duración; v3: 53 planos cortados por turnos y frases | **El montaje sigue el diálogo de dos o más personas.** Cada turno abre en quien habla; dentro de un turno solo se corta al final de una frase; tras una frase fuerte o cuando se dirige al otro, la siguiente frase va en la reacción sincrónica del que escucha; se eligen tramos con ida y vuelta (preguntas, réplicas y «Eras tú / Así es» de la host), nunca el monólogo solo. Nunca cortar dentro de la presentación del invitado ni de una pregunta |
| A20 | El acercamiento lento con `zoompan` de ffmpeg se veía «como cámara en mano» | Medido: 1,7–2,6 px de temblor por cuadro con zoompan, 0,1 px con plano fijo; las cámaras reales no se mueven (<0,2 px) | **Nunca zoompan.** Zoom tipo editor: golpe de 0,3 s con curva suave hacia la cara (`perspective` subpíxel sobre el 4K) y luego quieto; o corte seco entre dos tamaños fijos. Probar cuadro a cuadro con footage real antes de aplicarlo |
| A21 | El enlace público de Drive bloquea por cuota el CONTENIDO: las copias nuevas del mismo archivo también salen «Quota exceeded»; cada pedido de rango cuenta como descarga | 4 copias bloqueadas desde el primer pedido | Con material en el computador del cliente, **renderizar allá** (Remote Control) y llevar desde la nube solo capas livianas (subtítulos, rótulos, firma) |
| A22 | Referente de manosfera medido (Reel de 72 s) | 23 cortes (~3 s por plano), cámara fija, 2 tamaños por persona, subtítulos de 2–3 palabras blanco sobre caja negra a media altura | `subtitulos.py --estilo caja`; zoom solo como cambio de tamaño o golpe corto |
| A23 | Santi aprobó la viral de la misa v3 («muy buen trabajo», 15 dic 21:27Z), pero no vio el diseño de subtítulos; además pidió zooms más lentos y aire al final | Viral misa v3: 9 segmentos, 28,4 s, golpes de 0,3 s, cortes justo en la última palabra | **Dos tipos de zoom:** golpe rápido solo para una emoción puntual; acercamiento lento de varios segundos (subpíxel, sin temblor) para dar espacio a quien habla. **Colchón de 0,3–0,6 s** tras la última palabra, sin cortar respiración ni final de frase. **El diseño debe verse en la entrega:** `subtitulos.py --estilo bfun` (recuadro azul noche #13232B, palabras clave en crema #E9C48C, voz de la host en verde agua #9AD9C6, rótulo de nombre la primera vez que habla cada persona) |

## Pendiente de sumar al cerrar el demo

- Qué tan bien coinciden los momentos elegidos con los que Santi considera los mejores.
- Qué reglas de cámara funcionaron en el montaje y cuáles hubo que cambiar.
- Qué faltó para que el capítulo y el viral quedaran «de podcast internacional».

## A24 · Color HDR, voces y planos de relleno (15–16 dic)

- El rosado y la imagen quemada venían de pasar video HLG BT.2020 a H.264 sin convertir y con las etiquetas HDR. Arreglo: LUT HLG→SDR (mobius) y etiquetas bt709 en todo encode. Se probó la LUT contra zscale (diferencia media 2,5/255).
- Un plano de Ítalo en silencio sobre su voz se nota enseguida (Santi lo detectó en el segundo plano del capítulo). Fuera de la zona con tres cámaras se usa a Mel escuchando.
- Una risa no se corta en una bajada de 50 ms: se deja terminar hasta una pausa real (medida con energía cada 50 ms).

## 17 dic · Pintura sobre el video real: lo que funcionó y lo que no
- **Muse Video 2.0 `video_edit`** (Meta, en Higgsfield) repinta el video real entero con el estilo de una imagen de referencia y mantiene la boca y los gestos. Cuesta 1 cr/s en 720p, la séptima parte de lo que cuesta la edición de Seedance. No fija el primer ni el último cuadro, así que para entrar y salir de un cuadro real exacto sigue haciendo falta Seedance con start + end.
- **La edición de Seedance 2.5 con una imagen de referencia no repinta.** Usa la imagen como primer cuadro y después deja el video real con tinte. Costó 30 cr.
- **Cara doble al salir de la pintura:** pasa cuando se devuelve la ida en reversa y se funde contra un cuadro real que ya se movió. La solución es una vuelta nueva con start = pintura y end = el cuadro real del segundo de salida (`motor/pintura_ida_vuelta.sh`).
- **Una infografía de 4 s con una sola escena no explica nada.** Tiene que cubrir la frase completa, con una escena por idea, y los subtítulos siguen encima.
- **Antes de gastar:** plan escrito con la evidencia del método. Lo que no se probó en barato no se lanza en caro (480p primero).
- **Clips generados que salen corridos:** se miden escala y desplazamiento con `motor/alinea_pintura.py` antes de fundir con el cuadro real.

## 🔗 Relacionado

- [[CTX-reglas-firmes]]
- [[CTX-capacidades-reutilizables]]
- [[2026-12-15-motor-y-dos-workflows]]

## 16 dic · El extractor de estéticas no medía la velocidad de la animación
- Santi rechazó la animación del intro por lenta («necesita mucho más movimiento, como en el referente»). diseca/ficha miden cortes, color y duración de plano, no cuánto cambia la imagen DENTRO del plano.
- Nuevo módulo `motor/movimiento.py`: cuadros únicos por segundo, cambio de imagen cada 0,25 s y transformaciones grandes por segundo. Referente (pintura stop-motion): 12,6 únicos/s, cambio 34,6, una transformación grande cada 0,4 s. Seedance 2.5 con un solo cuadro de inicio: cambio 1–14 y ninguna transformación grande.
- Acelerar ×3, animar en dos y meter estrobos entre planos (gratis) sube el cambio a 16,6, todavía la mitad.
- Regla: medir el movimiento del referente ANTES de generar, y no entregar nada por debajo de la mitad de su valor. Para metamorfosis rápidas, generar con cuadro inicial y final distintos (start_image + end_image) y acelerar en el montaje.
- 16 dic: capas qtrle argb a pantalla completa pesan 80–280 MB. Con motas fijas (no aleatorias por cuadro), `-g 9999` y recortadas a su región bajan a 30–65 MB; el overlay usa x/y. El grano de pintura se saca de un cuadro real con pasa-altos, si no deja imagen fantasma.

## 17 dic · Pintura líquida: de la pintura dibujada a la recortada
- Las infografías dibujadas con código se rechazaron por «mediocres». Lo que funciona: recortar la pintura de un clip Seedance ya pagado (el puente) y moverla sobre el video real, o generar el momento con start_image = cuadro real y devolverlo en reversa.
- Bordes líquidos con metabolas (dibujar formas, difuminar 10 px y umbral suave): las uniones salen redondas como pintura. Columnas o perfiles por columna dan gotas «de caja».
- En Bricolage Grotesque variable el orden de ejes es opsz, wght, wdth: pasar [96, 800, 100]. Con otro orden la letra sale ExtraLight sin avisar.
- Santi (23:45Z): las transiciones real↔pintura necesitan espacio. Si la pintura no viene cayendo desde antes, «sale de la nada».
