---
uid: "20261217-0440"
type: context
status: active
created: "2026-12-17"
updated: "2026-12-17"
tags: [traspaso, estado, pintura, capitulo, santi]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
resumen: "Traspaso completo al 17 dic 04:40Z: estado del capítulo «Luz y Sombra», reglas firmes de Santi, métodos que funcionaron y fallaron, costos, rutas e IDs, y próximos pasos."
---

# HANDOFF — Traspaso del 17 dic 2026 (para seguir desde otra cuenta)

> Lee primero [[CTX-reglas-firmes]] (tiene las reglas del 16–17 dic al final), después esta nota y luego [[CTX-aprendizajes]]. Las rutas del Mac son de la máquina de Santi (`~/Documents/B-Fun`). Los IDs de Higgsfield son de su cuenta.

## 00000000. ACTUALIZACIÓN 24 dic (leer primero): capítulo v7, cada voz con su micrófono (archivo `capitulo_luz_y_sombra_24dic_v7_audio`)

Jefe (18:07Z): el audio de Ítalo sonaba de baja calidad; cuando habla cada uno se tiene que oír su propio micrófono.
- Causa: `master48.wav` salía solo de la cámara de MEL. Ahora Mel sale de su micrófono e Ítalo del suyo (5643) o, en la primera parte, de la cámara general (8554), porque la 5640 grabó con el micrófono del teléfono.
- La imagen es la de la v6, sin recodificar. Método: `motor/audio_por_microfono/LEEME.md`.
- La v5 en pintura todavía tiene el audio anterior.
- Sin gasto. Falta la revisión de Jefe.

## 0000000. ACTUALIZACIÓN 22 dic: capítulo v6 en estética cosmos (archivo `capitulo_luz_y_sombra_22dic_v6_cosmos`)

Jefe (17:36Z): el equipo de B-Fun quiere ver **las mismas animaciones, en los mismos momentos y con el mismo flujo**, cambiando el estilo pintura por el de sus dos grabaciones de referencia. No se repiensan las animaciones. Autorizó videos nuevos de Higgsfield («si tienes que hacer nuevos videos de higgsfield, hazlos»).
- Base: la v5 sin tocar edición, voz, música ni subtítulos. Cambian solo tres ventanas: intro (653–1356), «qué pasa al morir» (5644–5868) y «cuerpo y mente» (7015–7903).
- Método, mapa de cuadros e IDs: `motor/estetica_cosmos/LEEME.md`.
- La v5 en pintura sigue vigente como versión aparte.
- Gasto: 177 cr ≈ USD 9,91. Falta la revisión de Jefe.

## 000000. ACTUALIZACIÓN 19 dic 00:45Z (leer primero): capítulo v5 (archivo `capitulo_luz_y_sombra_19dic_v5`)

Jefe (00:24Z y 00:27Z):
- **El frío termina en una frase contundente.** Ahora cierra en «Si esta es la muerte, es la gran liberación» (cuadro 652, 21,73 s); se quitó «y esto es volver a la fuente divina y eterna». El audio se apaga en el silencio de 21,64–21,72 s. Frío nuevo de 22,37 s (671 cuadros).
- **Entrada al intro:** el mismo plástico azul de «cuerpo y mente», regenerado desde el cuadro 652 (Seedance job 48739e56, alineado 1,03 +20/+16, ×0,965). 
- **Salida del intro:** vuelve a la del intro v4, el ojo que se abre y deja ver el cuarto real. Jefe: «este final de la animación estaba mucho mejor cuando teníamos el ojo que se abría». La salida en plástico azul de la v4 del capítulo queda descartada.
- Subtítulos del frío: `motor/subtitulos_frases_frio.py` (dur 22,367, salida cold_v6.mov).
- Gasto: 12 cr. Total del encargo 89 cr ≈ USD 4,95 de 5.

## 00000. ACTUALIZACIÓN 18 dic 22:55Z (leer primero): capítulo v4, intro en plástico azul

Jefe (22:26Z y 22:29Z): la entrada Y la salida del intro tienen que ser del mismo estilo que la entrada de «cuerpo y mente» (Ítalo y el cuarto se vuelven plástico azul en un segundo). «De resto está perfecto».
- **Entrada:** el cold v4 es real hasta el cuadro 748 (24,93 s, justo después de «eterna»). Desde ahí Seedance (start = cuadro real, end = gota, referencia = cuadro azul de cuerpo y mente): plástico azul en un segundo y se derrite en la gota. Ya no hay pintura dorada de Muse en el cold.
- **Salida:** intro hasta el cuadro 600 (ojo con «B FUN»), el ojo se cubre de pintura azul (Seedance 0–1,35 s), cortina líquida al cuarto en plástico azul y vuelta a lo real en un segundo (clip real→azul puesto al revés, así termina exacto en el primer cuadro del resto).
- Script: `motor/pintura_calzada/intro_plastico_azul.py`. Intro en `/mnt/project-files/b-fun/final/intro_desde_pintura_169_v5.mp4`.
- Gasto: 36 cr. Total del encargo 77 cr ≈ USD 4,28 de los 5 aprobados.

## 0000. ACTUALIZACIÓN 18 dic 20:25Z (leer primero): capítulo v3

Pedido de Jefe (19:49Z), plan aprobado 19:58Z:
- **Inicio en frío más largo (25,6 s, antes 13,4).** Se agregaron 2 momentos de Ítalo: «porque me sentía eterno al mismo tiempo, y me sentía infinito, porque no había límites» (G2 abierto con acercamiento, master 1526,00–1531,40) y «Si esta es la muerte, es la gran liberación, y esto es volver a la fuente divina y eterna» (I2, master 1546,95–1553,75). La pintura va en el último. EDL: `motor/demo_luz_y_sombra/edl_cold_v3.json`; render por tramos en el Mac con `motor/render_seg.py` (los procesos en segundo plano del Mac se cortan al terminar cada llamada).
- **Pintura calzada, no máscara.** Método en `motor/pintura_calzada/LEEME.md`: Muse sobre la toma exacta, encuadre medido por bordes, tiempo por DTW de postura (Muse se adelanta hasta 1,3 s), Ítalo primero y después el entorno (3,5 s), acercamiento común a 1,09.
- **Intro v4** = puente Seedance nuevo (98 cuadros) + intro aprobado desde el cuadro 63, con el audio del intro v3. En `/mnt/project-files/b-fun/final/intro_desde_pintura_169_v4.mp4`.
- **Subtítulos:** todas las placas beige (238,222,192), sin sombra. Nombres y rótulos sin sombra (sus colores no cambian).
- Gasto v3: 19 cr (Muse 7 + Seedance 12). Total del encargo: 41 cr ≈ USD 2,28 de los USD 5.

## 000. ACTUALIZACIÓN 18 dic 18:55Z (leer primero): capítulo v2

**Entregado:** `b-fun/final/capitulo_luz_y_sombra_18dic_v2_{1080p,720p}.mp4` (315,6 s, bt709 ×3). Reemplaza a la v1 de las 18:10Z.
- **Revisión contra lo que se dice** (whisper medium, `subtitulos_18dic/palabras_capitulo_whisper.json`, tiempo del capítulo; resto = capítulo − 36,267): «qué pasa al morir» calza con «reencarnación, transmigración, túnel, ver la luz». «Liberarse del cuerpo y la mente» llegaba a la luz durante «no hay lenguaje» y volvía a cámara antes de «trascendí… solo había luz, luz». Ahora dura hasta resto 218,267 (antes 210): capa vieja 0–18,2 s, fundido 0,4 s a Muse (luz, 10 cr) y salida Seedance ×1,5 alineada que termina en el cuadro real 218,2, justo antes del corte de cámara de 218,30. `graficos_resto.json` actualizado; la capa `pintura_cuerpo_mente_169.mp4` es la nueva.
- **Subtítulos rehechos por frases completas** (Jefe: «que los subtítulos estén de gran calidad»): la capa vieja cortaba frases a la mitad («vamos a hablar un», «un poquito obsesionado con») y pegaba frases («y sombra Bueno»). Ahora las frases están escritas a mano en `subtitulos_18dic/manual.txt` (128 en el resto) y se cronometran con las palabras de whisper (`timea.py`). Texto corregido contra la capa anterior (meditadora, tu mamá, escuchaba el sermón, al bufo Alvarius, voy a tener, trascendí, porque). Render: `motor/subtitulos_frases.py` (resto, pastilla blanca) y `motor/subtitulos_frases_frio.py` (inicio en frío, placa crema lisa, 7 frases). Nombres MEL/ÍTALO y los dos rótulos (Bufo Alvarius, Testimonio personal) ahora en placas lisas, sin bordes de pintura. Capas en `capas/fuentes_18dic/{resto,cold}_v2_frases.webm` (VP9 con alfa; en el Mac decodificar con libvpx-vp9 a qtrle argb y usarlas como `resto_v.mov` y `cold_v.mov`).
- Gasto 18 dic tarde: 22 cr (Muse 10 + Seedance 12).

## 00. ACTUALIZACIÓN 18 dic 18:10Z (leer primero)

**Capítulo entregado** (1080p y 720p, 315,6 s, bt709 ×3): en el Mac `render_demo/final/capitulo_luz_y_sombra_18dic_{1080p,720p}.mp4` y en la carpeta del proyecto `b-fun/final/`. Se compuso en la nube con ffmpeg (misma lógica que `capitulo_mac.sh`) sobre `cold.mp4` y `resto_g.mp4` del Mac (18 dic 13:3x). Gasto: 0 cr.
- **intro v3** (`intro_desde_pintura_169_v3.mp4`, sha256 56fd28ecc34e1f40, 22,867 s): la v2 tenía 3 cuadros de gota fantasma sobre la salpicadura (el fundido de 0,167 s caía cuando el intro aprobado ya había cortado a la salpicadura). La v3 toma los cuadros 0–97 de la v2 (puente hasta la gota) y corta seco al cuadro 63 del intro aprobado (la salpicadura), igual que el corte gota→salpicadura del intro aprobado. Audio de la v2. Mapa: tiempo v2 = tiempo intro aprobado + 1,167 s. Usar la v3 con `INTRO=`.
- **resto_v.mov**: el último cuadro de «Así es» quedaba a media opacidad (142/255). Ahora se repite el cuadro opaco hasta el final (capa a 30 fps fijos, 275,43 s).
- Falta que Santi vea: el inicio nuevo, las 2 animaciones explicativas (morir 142,9–150,4 y cuerpo/mente 188,6–210 en tiempo del resto) y los subtítulos sobrios.

## 0. ACTUALIZACIÓN 18 dic 15:00Z (leer primero)

**Estado:** el render final en el Mac quedó a medias. La sesión del Mac se detuvo por el límite de uso de esta cuenta. Falta re-renderizar con el intro corregido v2, revisarlo y entregarlo. Santi aún no ha visto el capítulo con el inicio nuevo.

**Pedidos de Santi del 18 dic (FIRMES):**
1. **Subtítulos del inicio en frío** (12:47Z, «ya te lo había dicho»): no puede haber huecos negros dentro de la placa ni bordes irregulares. Hecho: `motor/subtitulos_pintura.py` con `placa_lisa`, placa crema de bordes rectos y puntas redondas, letra nítida, entrada líquida y después quieta. Los nombres MEL e ÍTALO van en placas lisas, amarilla y roja. Los huecos venían de las motas oscuras de la textura TEX; `luz` ahora está recortada. Capa nueva: `capas/cold_v.mov` (y `capas/fuentes_18dic/cold_v_placa_lisa.webm`). Comparación en `/mnt/project-files/b-fun/final/subtitulos_frio_antes_despues.png`.
2. **Inicio del intro** (12:50Z): primero se vuelve pintura Ítalo, después los objetos del entorno, despacio y elegante, y se pasa al intro **sin volver a lo real** (la ida real→pintura→real→pintura rápida «se ve a medias»).
   - `motor/italo_pintura_progresiva.py` (gratis): segmentación con mediapipe `selfie_multiclass_256x256.tflite`. Ítalo se pinta de la cabeza hacia abajo con el micrófono (huecos rellenos, erosión de 17 px) entre 0,9 y 2,0 s; el entorno crece desde su silueta entre 2,0 y 3,5 s. Termina en pintura. Salida: `capas/pintura_italo_cold_169.mp4` (la anterior quedó como `_vuelve_real_17dic`).
   - Puente Seedance 480p (12 cr, aprobado en tarjeta, job 62500b94). start = último cuadro de la capa anterior (`fuentes_18dic/puente_inicio.png`), end = cuadro 60 del intro aprobado, la gota (`puente_fin.png`). El prompt es lento: el cuarto se derrite hasta la gota. Crudo: `fuentes_18dic/puente_pintura_a_gota_seedance480.mp4`.
   - **intro_desde_pintura_169.mp4 v2** (22,867 s, sha256 7a56d4c4c15fde11): puente entero desde su cuadro 0 ×1,2, alineado con `scale=1978:1112,crop=1920:1080:11:4`, fundido de 0,167 s al intro aprobado desde 2,033 s. La música del intro va retrasada 1,167 s. Está en `/mnt/project-files/b-fun/intro_pintura/v7/` y en https://d2ol7oe51mr4n9.cloudfront.net/user_3JDBgH0YebBc81ktgdsIURb3svp/39fcfec2-7350-4cd8-bd79-8f8a4ef71dbd.mp4 (25 MB, no va en git). La v1 tenía cara doble en 13,4–13,6 s, porque hacía un fundido desde un cuadro quieto hacia el puente en 0,5 s, que ya había girado la cabeza. NO usar la v1.
   - `intro_puentes_169.mp4` (aprobado) **no se toca**. La v2 solo reemplaza sus primeros 2,033 s.

**Para terminar en la cuenta nueva (sin créditos):**
1. En el Mac: `capas/intro_desde_pintura_169.mp4` = la v2 de arriba (verificar el sha256), con `pintura_italo_cold_169.mp4` y `cold_v.mov` de este repo.
2. `INTRO=<capas>/intro_desde_pintura_169.mp4 bash capitulo_mac.sh ~/Documents/B-Fun`. `sub()` ya usa `eof_action=repeat`.
3. Revisar cuadro a cuadro:
   - 10,0–13,4 s: Ítalo primero y después el entorno.
   - 13,3–13,8 s: una sola cara, la cabeza gira sin imagen doble.
   - 14,5–16,6 s: se derrite hasta la gota.
   - Subtítulos sin puntos negros.
   - ffprobe ≈315,5 s, bt709 ×3.
4. Entregar a Santi la copia 720p con un mensaje corto.

**Pendiente menor:** el último subtítulo del resto, «Así es», se ve tenue porque la capa termina a mitad del fundido. Se arregla alargándolo 0,3 s en `resto_v`.

**Gasto 18 dic:** 12 cr (Seedance puente). Anotado en CTX-registro-gastos.

## 1. Qué es el proyecto, en una línea

Es un sistema para editar podcasts multicámara de B-Fun (Babel). El piloto es el episodio «Luz y Sombra», con Mel como host e Ítalo como invitado. Del episodio salen tres entregables: el capítulo (demo de 4–5 min), los nuggets virales de 20–45 s y un intro en pintura animada.

## 2. Estado al 17 dic 04:40Z

| Pieza | Estado | Archivo |
|---|---|---|
| Viral «misa» v3 | **APROBADA** («muy buen trabajo»). Versión «oscuridad»: v3 reordenada con CTA nuevo | Mac: `render_demo/final/viral-misa_oscuridad.mp4` |
| Intro de puentes real↔pintura | **APROBADO, NO TOCAR.** Es intro_puentes4, de 21,7 s, con el puente 1 desde el último cuadro real del cold | `motor/demo_luz_y_sombra/capas/intro_puentes_169.mp4` |
| Subtítulos en pintura del inicio en frío | Aprobados («me encantó»). Ahora a 50 px, más nítidos y sin chorreo. Muestra enviada; Santi todavía no la vio | `motor/subtitulos_pintura.py` |
| Subtítulos del resto del capítulo | **Nuevos y sobrios:** pastilla blanca, letra azul noche y palabras clave en rojo (`--sobrio`). Muestra enviada, sin OK todavía | `subtitulos_pintura.py --sobrio` |
| Ítalo hablando en pintura al final del cold | **Muse video_edit funcionó** (4 cr). Repinta el cuadro entero y deja la boca y los gestos reales. Falta que Santi lo apruebe, alinearlo (Muse cierra un poco el plano) y montarlo en el segundo 11,2 del cold, antes del intro | `capas/italo_muse_pintura_crudo.mp4` (Higgsfield job 6bd5922d) |
| Infografías en pintura | **RECHAZADAS las 4 de 4 s** (yogi, luz y sombra, túnel, cuerpo): «mal elegidas y mal ejecutadas». Hay que rehacerlas como explicaciones completas (ver §5) | `capas/graficos_resto.json` (hay que vaciarlo) |
| Render del capítulo en el Mac | El último render con las salidas arregladas terminó bien, pero **el disco del Mac está lleno**. Se le preguntó a Santi si borra `_viejos` y `_viejos_rosados` (se queda `_antes_pintura`); no ha contestado | `capitulo_mac.sh` |
| PR | 369works/bfun#2, rama `claude/project-thread-5h9ijs` | — |

## 3. Reglas firmes nuevas (16–17 dic). Están también en CTX-reglas-firmes

1. **Créditos y plan previo** (Santi 04:11Z, «estás gastando créditos de forma reckless»). Antes de CUALQUIER generación va un plan escrito con cuatro cosas: el objetivo, por qué falló lo anterior, el método con evidencia de que funciona y el costo total en cr y USD. Se espera su OK sobre ESE plan. Nada de pruebas a ciegas. Plan vigente: https://claude.ai/artifact/RR7MbNXL24nTYMfYx1QVZD
2. **Todo primero en 480p** (Santi 04:18Z). A 720p solo pasa lo que él aprueba después de verlo en 480p. Muse es la excepción porque solo sale en 720p y cuesta 1 cr/s.
3. **No tocar lo aprobado** (03:59Z, molesto). El intro aprobado no se cambia, ni siquiera para unirle algo. Si hace falta una unión, va ANTES del intro.
4. **Nunca doble pantalla.** La pintura va a pantalla completa. Nunca una cara doble en un fundido: la vuelta tiene que terminar en el cuadro real exacto del segundo de salida.
5. **Ítalo en pintura no puede ser una imagen quieta.** Tiene que ser video con su boca real encima.
6. **Subtítulos:** en pintura SOLO en el inicio en frío. El resto lleva subtítulos sobrios con fondo blanco que se lean por más tiempo, y nunca desaparecen durante una animación.
7. **Infografías = el podcast se transforma en pintura** cuando Ítalo explica algo puntual. La animación cubre la explicación ENTERA, con varias escenas atadas a cada frase, y al terminar vuelve a quien está en cámara. Nada de tarjetas ni dibujos hechos con código («tremendamente mediocre»).
8. **Intro y metamorfosis:** sin cortes ni parpadeos. Cada pintura se transforma en la siguiente desde sus propias formas, con mucho movimiento y cambios de escala.
9. **Color:** los píxeles de cámara pasan tal cual y se etiquetan en bt709. Nunca tocar la piel. Se compara contra la v3 aprobada (R−G ≤ 6).
10. **Capítulo = entrevista sobria:** planos largos y cambios de cámara solo por la conversación. Zoom lento solo en pocos momentos emocionales y en la reacción de quien escucha. Cero silencios incómodos después de hablar o de reír.
11. **Nunca entregar un render «terminado» al que le falten pedidos.** Antes se revisa la lista completa y se avisa qué no entra.

## 4. Métodos: qué funcionó y qué falló (con costos)

| Método | Resultado | Costo | Detalle |
|---|---|---|---|
| **Muse Video 2.0 `video_edit`** (Meta, `muse_video_2_0`) con `video_references` = 4 s reales y `image_references` = cuadro en pintura | ✅ Repinta el cuadro entero en gouache. La boca, los gestos y el tiempo son los reales. El plano sale un poco más cerrado | **1 cr/s en 720p** (4 s = 4 cr, USD 0,22) | Modos `generate`, `video_edit` y `video_extend`, de 4 a 30 s, hasta 20 imágenes de referencia y audio. **No tiene start_image ni end_image** |
| Seedance 2.5 `omni_reference` con start_image y end_image, 4 s, prompt «continuous paint metamorphosis…», acelerado ×1,5 | ✅ Metamorfosis del intro («me re contra fascinó»), medida a 24,4 de cambio cada 0,25 s | 480p 12 cr · 720p 28 cr | Devuelve el start_image ~3 % más chico y corrido: alinear con `scale=1978:1112,crop=1920:1080:(29-dx):(16-dy)` (`motor/alinea_pintura.py`) |
| Puentes real↔pintura (start = cuadro real, end = cuadro del intro) | ✅ Intro aprobado | 12 cr c/u en 480p | `motor/puentes_intro.py`, fundido corto desde su cuadro 0 |
| Vuelta pintura→real (start = pintura, end = cuadro real del segundo de salida) | ✅ Quita la cara doble | 12 cr c/u en 480p | `motor/pintura_ida_vuelta.sh`: mpdecimate, ida ×1,8, vuelta ×2 |
| Seedance 2.5 `video_edit` con imagen de referencia | ❌ Toma la imagen como primer cuadro (1,5 s quieto) y después deja el video real con tinte amarillo | 30 cr en 720p | No repetir |
| Ítalo en pintura como imagen GPT + Seedance | ❌ Queda quieto, «se para la imagen» | 13 cr | Reemplazado por Muse |
| Infografías de 4 s de una sola escena, ida y vuelta | ❌ «Un segundo de animación, no se explica nada» | 48 + 36 cr | Rehacer (§5) |
| Infografías y subtítulos dibujados con código (`pintura.py`, `graficos_pintura.py`) | ❌ «Tremendamente mediocre» | 0 | No usar para infografías |
| Intro fern→galaxia de Higgsfield | ❌ «Impresionantemente mediocre» | — | — |
| Seedance con solo start_image | ❌ Casi no se mueve (cambio 1–14 contra 34,6 del referente) | — | Siempre start + end |
| Higgsfield bloqueó un clip por nsfw (túnel) | Se reembolsó. Se relanzó con `generate_audio: false` y un prompt más simple | 0 | — |

**Saldo Higgsfield:** ≈ 866 cr (17 dic 04:35Z). Todos los gastos están en [[CTX-registro-gastos]].

## 5. Plan pendiente (aprobado en 480p; cada paso pagado espera el OK de Santi sobre cuadros y prompt)

1. **Ítalo en pintura:** Santi tiene que ver `intro_pintura/v6/italo_muse_pintura_voz_real.mp4`. Si lo aprueba, falta lo siguiente, sin gastar:
   - medir el encuadre con `alinea_pintura.py` y llevar el plano pintado al encuadre real;
   - en el Mac, poner el clip como `capas/pintura_italo_cold_169.mp4` (capitulo_mac.sh lo superpone en COLD_ITALO_T = 11,2, con fundido alfa de 0,3 s);
   - usar el audio real del cold (el de Muse no se usa).
   - Pregunta abierta: cómo se une Ítalo pintado con el intro aprobado. Opción A, gratis: corte o fundido al primer cuadro del intro. Opción B, 12 cr: un puente Seedance pintura→primer cuadro del intro, montado ANTES del intro y sin modificarlo.
2. **Infografías nuevas** (plan en el doc, 178 cr como máximo): se quitan yogi y las 3 cortas de `graficos_resto.json`.
   - Momento 1, «qué pasa al morir» (resto 141,5–150 s): reencarnación → transmigración de almas → túnel → ver la luz. Son 4 cuadros y 5 transformaciones.
   - Momento 2, «liberarse del cuerpo y la mente» (resto 187–209 s): 6 cuadros y 7 transformaciones.
   - La entrada sale del cuadro real de entrada y la salida llega al cuadro real de salida, con Seedance start + end. Los subtítulos sobrios quedan encima todo el tiempo.
   - **Con Muse se puede abaratar el medio:** una toma `generate` de 10–20 s con las imágenes de referencia de cada escena cuesta 10–20 cr, contra 12 cr por cada transformación de Seedance. Las entradas y salidas siguen con Seedance, porque Muse no fija primer ni último cuadro. Probar antes en una sola escena.
3. **Subtítulos:** regenerar la capa del cold en pintura a `--tam 50` y la del resto con `--sobrio`. Se hacen en la nube (libass) y se mandan como VP9 con alfa.
4. **Mac:** liberar disco (esperando OK de Santi para borrar), render final, y revisión por RC antes de entregar: sincronía A/V, bt709 ×3, cuadros a tamaño real, sin cara doble ni tartamudeo.
5. Al entregar, decir qué entra y qué no.

## 6. Rutas, IDs y cómo pasar archivos

- **Mac de Santi:** `~/Documents/B-Fun/render_demo/` (final/, capas/, _antes_pintura/, _viejos/, _viejos_rosados/). El capítulo lo arma `motor/demo_luz_y_sombra/capitulo_mac.sh`: cold.mp4 (13,367 s), luego el intro de 21,7 s, el resto y el CTA. Para pasar de tiempo del resto a tiempo del capítulo se suman 35,067 s.
- **Pasar archivos al Mac:** su git baja a 13 KB/s y no puede escribir en 369works/bfun. Se sube un tar a Higgsfield (`media_upload` como archivo general, PUT, `media_confirm`) y el Mac lo baja con curl desde cloudfront. Las capas .mov con alfa van como VP9 webm crf 30 (en el Mac: decodificar con `-c:v libvpx-vp9` y pasar a qtrle argb). Las mp4 van a crf 21–22. Las URL firmadas nunca se escriben en el repo.
- **Cámaras:** MEL IMG_0009 (HLG), ITALO IMG_5643 (SDR, 30 fps, X = −1,17), GENERAL IMG_8556 (HLG, 24 fps, X = −2,05).
- **Higgsfield, medios útiles:**
  - cold_ult4 (últimos 4 s reales del cold): `ab9d0fb2-732c-4b87-b7b2-b3bf18409c23`
  - voz de Ítalo en el cold: `1a6539bf-8cd8-4172-838e-997791543ea6`
  - pintura de Ítalo p0 (job): `345a5518-6b83-4730-9334-58b8a9191e62`
  - Muse Ítalo pintado (job): `6bd5922d-a231-4a09-94fa-c8b285c8eba3`
  - cuadros reales de salida: luz `9a7ada17-c8a6-4fec-b194-6f7e5f138c11`, túnel `f7d4c4c0-70c0-482f-b646-16aa0d603bb2`, cuerpo `823198dd-ae99-4c9b-b575-8bbf822bf327`
- **Paleta:** ROJO (206,42,28), AMARILLO (247,178,12), CREMA (238,222,192), NEGRO (22,19,18), AZUL_NOCHE (19,35,43). **Letra:** Bricolage Grotesque, con los ejes en orden [opsz, wght, wdth].
- **Guiones:** `_ref/guion_capitulo_luz_y_sombra.md` (capítulo v5.1, demo 4:18 + CTA) y `_ref/guion_intro_pintura.md`. Los videos de muestra están en la carpeta del proyecto de Claude: `b-fun/intro_pintura/v2…v6`.

## 7. Cómo trabajar con Santi (lo que más lo molesta)

- No parar a pedir permiso para pasos ya decididos. Sí parar antes de gastar créditos o de hacer algo irreversible, como borrar en su Mac.
- Nada de «tienes razón» ni disculpas largas; soluciones concretas.
- Revisión visual (cuadros a tamaño real) antes de entregar, no solo métricas.
- Cuando algo falla, decir por qué y qué se hace distinto, antes de volver a gastar.

## 🔗 Relacionado

- [[CTX-reglas-firmes]]
- [[CTX-aprendizajes]]
- [[CTX-registro-gastos]]
- [[CTX-capacidades-reutilizables]]
- [[RUN-procesar-episodio]]
- [[PRJ-0001]]
