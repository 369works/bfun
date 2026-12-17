---
uid: "20261217-0442"
type: note
status: active
created: "2026-12-17"
updated: "2026-12-17"
tags: [guion, referencia]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
resumen: "Guion y prompts del intro en pintura gouache (cuadros, metamorfosis, costos), copiado de la carpeta del proyecto el 17 dic."
---

# Intro B FUN · estilo pintura animada (16 dic)

## Lo que medí del referente (67,9 s)
- Pintura a mano (gouache o acrílico sobre papel) animada cuadro a cuadro: cada cuadro se repinta, así que la pintura "hierve" y vibra.
- Colores planos de cartel: rojo cadmio, amarillo cromo, azul ultramar, blanco crema y negro. Se ven las pinceladas y la textura del papel.
- Concepto central: la cabeza de perfil recortada, cabezas concéntricas y lo que pasa DENTRO de la mente.
- Casi no hay cortes. Una forma se convierte en la siguiente (metamorfosis) y cada idea dura de 8 a 13 s. Hay ráfagas de parpadeo de unos 0,6 s (16–22 s y 59–63 s).
- Arranca con pintura marmoleada que se mueve.

Copiamos el estilo, no los planos del video: escenas nuestras, sin su texto ni sus composiciones. Por eso no subo cuadros del referente al generador; el estilo va descrito en el prompt.

## Guion (8 planos, ~30 s; cada plano se genera de 5 s y se recorta a ~3,5–4 s)
1. **La gota** · una gota cae, se hace onda, se evapora en nube y llueve dentro de una cabeza.
2. **La semilla** · una semilla en la tierra se abre y crece en un árbol cuya copa es una cabeza de perfil.
3. **Nacer y morir** · un bebé enroscado en un círculo crece, envejece, el corazón rojo se agrieta (infarto), el cuerpo cae a la tierra y brotan flores.
4. **Circuitos en la mente** · dentro de la cabeza, líneas azules se ramifican como raíces y neuronas y se encienden nodos amarillos.
5. **La pipa y la iluminación** · una persona de perfil fuma una pipa ceremonial; el humo se vuelve rayos y halos que salen de la cabeza.
6. **El cuerpo recibe energía** · una silueta de pie; ríos de pintura roja y amarilla suben desde la tierra por la columna hasta la coronilla.
7. **Cabezas concéntricas** · cabezas dentro de cabezas que se abren hacia adentro (el viaje interior).
8. **Cierre** · dos ojos se abren en un cosmos pintado de puntos; entra «B FUN» y «Wake up. Have fun.» (el texto lo ponemos nosotros con la tipografía de la marca, no la IA).

## Prompts (cuadro clave, imagen 16:9)
Prefijo de estilo para todos:
`Hand-painted gouache on textured paper, stop-motion animation still, flat poster colors cadmium red, chrome yellow, ultramarine blue, cream white and black, visible brush strokes, slightly wobbly hand-cut edges, naive psychedelic 1970s print feel, bold simple shapes, no text, 16:9.`

1. `A single blue water drop falling onto a cream paper pool, concentric painted ripples, above it a cloud forming in the shape of a human head in profile, rain lines falling inside the head.`
2. `A seed split open in red painted earth, a yellow sprout rising into a tree whose canopy is a blue human head in profile, roots spreading like veins.`
3. `A curled baby inside a red circle like a womb, beside it the same figure as an old man in profile with a cracked red heart, below him dark earth with small yellow flowers sprouting, life cycle in one composition.`
4. `Black silhouette of a human head in profile on red background, inside the head wavy blue lines branching like roots and neurons, glowing yellow nodes at every junction, white sparks radiating outward.`
5. `A person in profile smoking a long wooden ceremonial pipe, the smoke rising in cream spirals that turn into radiating sun rays and concentric halos around the head, deep blue background.`
6. `A standing human body silhouette in ultramarine blue, red and yellow painted rivers rising from the earth up the spine to the crown of the head, small white stars bursting from the top.`
7. `Concentric human heads in profile nested inside each other, alternating red, yellow, cream and blue bands, the innermost head glowing white.`
8. `Two large painted eyes opening in a dark blue cosmos full of colorful painted dots, a small yellow pupil, calm and hypnotic.`

## Animación (por plano, image-to-video)
`Stop-motion paint animation on twos (12 fps), every frame repainted so the paint boils and shimmers, the shapes morph slowly into the next form, gentle camera push, no cuts.` + la acción del plano.

## Costo (Higgsfield, 1 cr = USD 0,056; saldo 511,93 cr)
- Paso 1 · 8 cuadros clave (gpt_image_2_6): 8 cr = USD 0,45.
- Paso 2 · 8 animaciones de 5 s en 480p (Seedance 2.5): 120 cr = USD 6,72.
- Paso 3 · final de los 8 en 720p: 280 cr = USD 15,68. (1080p serían 640 cr, más que el saldo.)
Cada paso solo arranca con tu OK sobre lo que viste en el anterior.

---
## v2 (05:40Z) · Santi: «demasiado infantiles, más serio, más apegado al referente, las formas geométricas 3D»
Diferencias medidas contra el referente: el referente tiene campos grandes de un solo color, muy pocos elementos, pintura gruesa real con gotas y salpicaduras, sin contornos, caras solo como silueta (sin ojos ni rasgos), poliedros 3D de papel pintado (pirámides, cubos) flotando y girando, franjas y triángulos geométricos, viñeta cálida de película. Los cuadros v1 tenían demasiado detalle, contornos y figuras de cuento (anciano, manos, planeta).
Método: 3 cuadros del referente como imagen guía de ESTILO (guia_8.5 / guia_17 / guia_64), composiciones nuestras.

Prefijo v2: `Match the painting technique and mood of the reference images exactly: thick real poster paint on paper photographed for stop-motion, huge flat color fields, no outlines, no facial features (faces only as silhouettes), very few elements, minimal composition, paint drips and speckles, hand-cut irregular edges, small 3D folded-paper polyhedra (pyramids, cubes, octahedra) painted in two tones, floating and casting soft shadows, warm film vignette. Serious, contemplative adult art-film mood. Original composition, no text, 16:9.`
1. Gota: `A single ultramarine drop suspended over a flat chrome-yellow field; below, a cream profile head silhouette lying horizontally like a horizon; small blue and red 3D paper pyramids falling like rain.`
2. Semilla: `A flat black earth field, one red seed shape cracking, a thin cream stem rising and branching into a tree silhouette shaped like a human head in profile; small yellow 3D paper cubes as leaves.`
3. Nacer y morir: `Black field; on the left a tiny cream curled silhouette inside a red circle; on the right a large cream profile silhouette lying down, melting into the ground; red 3D paper pyramids sprouting from the ground like flowers.`
4. Circuitos: `A huge ultramarine profile head silhouette on a cream field, inside it black paint lines branching like neurons, small yellow 3D paper octahedra at each junction.`
5. Pipa: `A black profile head silhouette on a red field, a thin pipe at the lips, a cream band of smoke rising and turning into nested cream and black triangles radiating above the head.`
6. Energía: `A standing ultramarine human silhouette on a black field, a stream of red and yellow paint rising from the bottom edge through the body to the crown, small yellow 3D paper pyramids lifting upward.`
7. Cabezas: `Three profile head silhouettes nested inside each other in blue, black and cream, a red 3D paper cube floating at the core, emptiness around.`
8. Cierre: `A black field with sparse painted dots like stars, one large almond-shaped painted eye opening in the center, the iris is a rotating blue and red 3D paper pyramid.`
Costo: 8 cuadros = 8 cr (USD 0,45).

## 🔗 Relacionado

- [[HANDOFF-traspaso-17dic]]
- [[PRJ-0001]]
