---
uid: "20261215-0207"
type: context
status: active
created: "2026-12-15"
updated: "2026-12-17"
tags: [reglas, firme, santi]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
resumen: "Reglas firmes de Santi para B-Fun (14–15 dic 2026) y las de 369 que aplican. Toda sesión las lee ANTES de cualquier paso."
---

# CTX-reglas-firmes — Leer antes de cualquier paso

> Toda sesión (Claude, n8n, otra cuenta, un editor humano) lee esta nota antes de empezar. Si dos reglas chocan, vale la decisión más reciente de Santi y la nota vieja se corrige el mismo día. Si algo no está aquí ni en la bóveda, **se pregunta a Santi; no se improvisa**.

## Reglas de B-Fun (Santi)

| # | Regla | Fecha |
|---|---|---|
| 1 | **La dirección creativa de los PDFs manda** sobre los intros actuales y sobre gustos propios. Firma sin «Por Babel» ([[CTX-direccion-creativa]]). | 14 dic |
| 2 | **El editor no puede mostrar solo a quien habla.** La toma se elige también por reacciones y microexpresiones del que escucha. | 14 dic |
| 3 | **Dos workflows, no uno:** NARRATIVO → capítulo de 4–5 min con hilo argumental narrativo y visual cohesivo ([[MOD-2-workflow-narrativo]]); POLÉMICO → viral de 20–45 s de una polémica puntual, creativo, dopamínico, con **zoom-ins** y **cámaras rápidas** ([[MOD-3-workflow-polemico]]). | 15 dic 05:01–05:03Z |
| 4 | **Clasificar los momentos por tipo de polémica:** religioso, ideológico, controversial, emocional, sentimental, intelectual profundo, etc. «Todas las clasificaciones que nos sirvan para después sacar los demos». | 15 dic 05:01Z |
| 5 | **Transcripción tremendamente eficiente:** sacar **solo el audio** desde Drive y **relacionar los textos** entre cámaras ([[ADR-0001-solo-audio-desde-drive]]). | 15 dic 04:59Z |
| 6 | **Predecir desde el texto y el ritmo del audio**, no cuadro a cuadro. Las pausas, la reflexión y la voz que cambia marcan lo emocional; **las caras se miden solo en los candidatos** ([[ADR-0002-caras-solo-en-candidatos]]). | 15 dic 05:07Z |
| 7 | **El fin del sistema:** «predecir los mejores momentos y el hilo narrativo de la historia para hacer ver bien a las personas, hacer ver bien la edición y dar un contenido interesante, al punto y bien editado». | 15 dic 05:08Z |
| 8 | **El hilo narrativo es la verdad:** antes de decidir subir más cámaras o cambiar el plan, se mira el hilo narrativo del podcast. | 15 dic 05:06Z |
| 9 | **Es un demo, sin overkill.** Lo renderiza nuestro sistema. Quedan para después el XML de Premiere, la compuerta humana, la calibración y el aprendizaje ([[ADR-0003-demo-render-propio]]). | 15 dic 05:10Z |
| 10 | **Calidad de podcast internacional viral; inspiración manosfera.** Investigar en internet antes de construir ([[CTX-referentes]]). | 15 dic 05:04Z |
| 11 | **Lo aprendido es el valor de 369 en el tiempo:** todo lo que se construye queda **replicable** y cada funcionalidad se documenta como **reutilizable** (por ejemplo, clasificar video según su texto) en [[CTX-capacidades-reutilizables]]. | 15 dic 05:27Z |
| 12 | **La bóveda del proyecto es el entregable del día** y el registro del aprendizaje. Vive en el repo `369works/bfun`. | 15 dic 05:27Z |
- **Zoom en dos velocidades (15 dic):** golpe rápido (0,3 s) solo para captar una emoción puntual; para dar espacio a quien habla, acercamiento lento de varios segundos, subpíxel y probado cuadro a cuadro.
- **Aire al final (15 dic):** dejar 0,3–0,6 s después de la última palabra de cada corte; nunca cortar una respiración ni el final de una frase.
- **El diseño se ve en la entrega (15 dic):** la versión subtitulada lleva el estilo B FUN (`subtitulos.py --estilo bfun`) y es la que se entrega primero.
- **Hilo narrativo también en la viral (15 dic):** juntar fragmentos «del mismo tema» no basta; el extracto debe contarse como una conversación puntual que va al grano (como el referente de manosfera): tesis o pregunta → por qué / el recuerdo → lo personal → conclusión → respuesta o eco del otro, cortando silencios y momentos incómodos. Cada corte debe empalmar con el anterior por sentido, no solo por tema. Lo mismo vale para el capítulo de 4–5 min: un solo hilo conductor de principio a fin.
- **Dos formatos de nugget (15 dic):** «Mosaico temático» = varios momentos de un mismo tema (misa v3, aprobada); «Hilo narrativo» = una conversación al grano con tesis → recuerdo → lo personal → conclusión → eco del otro (misa v4). Los dos se entregan.
- **Marca en los nuggets (15 dic, del manual):** sin intro institucional al inicio; el símbolo «Todo está conectado» (tres anillos + línea, verde agua #9BD5C5 sobre azul noche #10232C) nace en 1 s y queda girando arriba a la derecha, fuera de las caras; al final, cierre de marca «Mira el episodio completo» con B FUN y «Wake up. Have fun.». Logo y destino del enlace: provisionales hasta que Babel los apruebe.
- **Capítulo (15 dic):** seguir la curva de tensión del manual escalada a 4–5 min: cold open → firma 5 s → contextualización (~15 %) → desarrollo con picos crecientes → clímax y cierre con una reflexión memorable.
- **Cero segundos incómodos (16 dic, Santi):** después de hablar o de reír no queda ningún silencio muerto. En cada unión, la voz o la risa del siguiente plano arranca a lo sumo 0,12 s después del corte (`ajustar_cortes.py --max-entrada`, medido en el audio porque las marcas de la transcripción se corren hasta 1 s), y el silencio total de la unión no pasa de ~0,45 s con el aire del final. Una risa sigue de inmediato por la respuesta: si hay un hueco, se recorta. Se revisa con el micrófono de quien habla y con cuadros cada 0,2 s.
- **Color igual a la v3 aprobada (16 dic, Santi furioso dos veces):** la referencia de color es la misa v3 aprobada, no la conversión HDR de Apple. Los píxeles de la cámara pasan tal cual (sin LUT, sin cambiar matriz) y la salida se marca bt709 en cada cuadro (`setparams`), en el render, la capa y la unión con el cierre. Marcar HLG produce la piel roja; convertir con la LUT (`render.py --convertir-hdr`, apagada) deja a Mel naranja. Antes de entregar: cuadro de la entrega junto al de la v3 en el mismo instante, R−G de la piel a ≤6, y ffprobe bt709 en los tres campos. Los renders viejos se mueven a final/_viejos_rosados.
- **Subtítulos blancos para todos (15 dic):** el texto de Mel y el de Ítalo es igual (blanco cálido); solo las palabras clave van en crema. Nada de colores por voz.
- **Nunca una cara muda sobre una voz (16 dic):** una persona solo sale en pantalla en su toma real de lo que se oye. Si su cámara no grabó ese tramo, se muestra a quien escucha en sincronía (Mel reaccionando), nunca un plano suyo de otro momento.
- **Cierre de los nuggets (15 dic):** transición circular de 0,6 s (círculo del manual) a la tarjeta «Mira el episodio completo» con botón animado «Ver episodio completo» y un acorde suave (`marca.py cierre`, `viral_mac.sh`).

- **Plan antes de gastar (17 dic 04:11Z, Santi: «estás gastando créditos de forma reckless»):** antes de cualquier generación va un plan escrito con el objetivo, por qué falló lo anterior, el método con evidencia y el costo total en cr y USD. Se espera su OK sobre ese plan. Nada de pruebas a ciegas ([[HANDOFF-traspaso-17dic]]).
- **Primero en 480p (17 dic 04:18Z):** a 720p solo pasa lo que Santi aprobó después de verlo en 480p.
- **No tocar lo aprobado (17 dic 03:59Z):** el intro aprobado (intro_puentes4, 21,7 s) no se cambia, ni siquiera para unirle algo. Lo nuevo va antes o después.
- **Nunca doble pantalla ni cara doble (17 dic):** la pintura va a pantalla completa, y cada vuelta termina en el cuadro real exacto del segundo de salida.
- **Ítalo en pintura es video con su boca real (17 dic 03:59Z),** nunca una imagen quieta.
- **Subtítulos (17 dic 03:59Z):** en pintura solo en el inicio en frío. El resto del capítulo lleva subtítulos sobrios con fondo blanco, y nunca desaparecen durante una animación.
- **Infografías = explicación completa (17 dic 04:02Z):** cuando Ítalo explica algo puntual, el podcast se transforma en pintura, cubre la explicación entera con varias escenas atadas a cada frase y vuelve a cámara al terminar. Rechazadas las de 4 s de una sola escena.
- **Metamorfosis sin cortes (16 dic 15:48Z):** en el intro, nada de cortes ni parpadeos. Cada pintura se transforma en la siguiente desde sus formas, con mucho movimiento y cambios de escala.

## Reglas de 369 que aplican aquí (vienen de la bóveda de Instagram)

- **Nada inventado:** toda decisión sale de la bóveda, de un archivo que funcionó o de un dato medido. Sin argumento verificado no hay decisión.
- **Construir sobre lo construido:** partir de lo que ya funcionó (motor oficial de montaje, workflow EST de copiar estéticas, render.js con ancho y alto) y no definir parámetros de cero.
- **Créditos = plata real.** Antes de generar con Higgsfield o ElevenLabs: cotizar en cr y USD (1 cr ≈ USD 0,056), mostrar los cuadros o el prompt final exactos y esperar el OK explícito de Santi. Una generación por prueba.
- **La calidad va primero.** Nunca el atajo que ya se sabe que baja la calidad; si hacerlo bien toma más, decir cuánto.
- **Export final** renderizado desde las fuentes, nunca escalando un archivo pequeño. Nada se publica sin el OK de Santi.
- Responder siempre en español; frases completas, sin jerga.
- **Commits sin `Co-Authored-By`** ni firmas de agente (regla de [[AGENTS]]).
- Nunca escribir llaves, tokens ni contraseñas en el repo.

## Reglas editoriales del cliente (resumen)

No sacar frases de contexto para fabricar polémica · no inventar citas, cifras ni reacciones · no alterar voces · en sustancias, nada que promueva el consumo ([[COM-0001-sustancias-y-derechos]]) · que las personas **se vean bien**: frase completa, sin parpadeos a medias ni gestos raros, y el zoom da fuerza, nunca se burla.

## 🔗 Relacionado

- [[PRJ-0001]]
- [[CTX-arquitectura]]
- [[CTX-aprendizajes]]
