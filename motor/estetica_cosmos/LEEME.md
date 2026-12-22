# Estética cosmos: pasar las animaciones de pintura a cuerpos de luz

Pedido de Jefe (22 dic 2026): las mismas animaciones del capítulo v5, en los mismos momentos y con el mismo flujo, cambiando solo el estilo pintura por el de sus dos grabaciones de referencia (cuerpos translúcidos de luz, columna dorada, nebulosa violeta/cian/cobre, ondas de luz, espacio negro e índigo).

## Método que funcionó

1. **Cuadros clave.** Un cuadro de cada escena vieja pasa por GPT Image 2.6 con las referencias de estilo: misma composición, otro material (16 cuadros, 1 cr cada uno). Están en `cuadros/`.
2. **Animación.** Muse Video 2.0 `video_edit`: el video viejo va como `video_references` y los cuadros nuevos, en orden, como `image_references` (1 cr por segundo, 720p, 24 fps).
   - **Tramos de 5 a 8 s con 2 a 4 cuadros.** Con 26 s y 7 cuadros dejó 3 s en pintura; con 18 s y 8 cuadros llegó tarde a las escenas y metió un fundido. En tramos cortos calza.
   - Pedir en el texto «all backgrounds stay deep black and indigo space» y «continuous metamorphosis, never a crossfade».
3. **Entradas y salidas.** Seedance 2.5 `omni_reference`, 4 s, 480p, `start_image` + `end_image` (12 cr). Primero la persona se vuelve luz **sentada en su sitio** y después se mueve; si se le pide todo a la vez, hace un fundido con doble cara (pasó en la primera de «morir»).
   - Devuelve el cuadro encogido: se corrige con `scale=1950:1116,crop=1920:1080:0:0` (medido con SIFT, `alinea_transiciones.py`).
4. **Tiempos.** `warp.py` retiempa por tramos y pasa de 24 a 30 fps con compensación de movimiento, para que cada escena caiga en el segundo de la v5.
5. **Armado.** `ventanas.py intro|morir|mente` une las piezas y pone el título B FUN en luz; `subs.sh` quema los subtítulos sobre las de «morir» y «mente», y `arma.sh` pone las tres sobre la v5 y exporta 1080p y 720p. No superponer el webm de subtítulos directo sobre el capítulo: sus tiempos van en milisegundos y parpadea (`subs.sh` numera los cuadros de nuevo). El audio de la v5 no se toca.

6. **Color contra el referente.** El tablero EST midió nuestras animaciones más oscuras y más neón que las grabaciones. Con saturación x0,72 y gamma 1,25 (en `subs.sh`, con rampa dentro de las transiciones):

| Medida | Grabación 1 | Grabación 2 | Antes | Después |
| --- | --- | --- | --- | --- |
| Luz media | 0,291 | 0,322 | 0,190 | 0,266 |
| Contraste | 0,679 | 0,753 | 0,690 | 0,699 |
| Saturación | 0,432 | 0,329 | 0,657 | 0,371 |

El ritmo y el movimiento no se comparan: son los de la v5, por pedido de Jefe. La nitidez y el grano tampoco, porque los referentes son grabaciones de pantalla.

## Mapa (cuadros del capítulo, 30 fps)

| Ventana | Cuadros | Piezas |
| --- | --- | --- |
| Intro | 653–1356 | tA 653, iA 737, iB 1061, tO 1271 |
| Qué pasa al morir | 5644–5868 | tBi 5644, B 5692, tBo 5818 |
| Cuerpo y mente | 7015–7903 | tC 7015, mA 7069, P2 7174, P3 7390, P4 7513, tF 7831 |

Los resultados crudos de Higgsfield están en la carpeta del proyecto, `b-fun/estetica_cosmos/crudos/`. Las tres ventanas ya armadas, sin el ajuste de color ni los subtítulos, están en `motor/demo_luz_y_sombra/capas/cosmos_*_169.mp4` (son la entrada `b/V_*.mp4` de `subs.sh`).

## Trabajos de Higgsfield

- Muse: intro 0cd2392b (se usan 0,2–11 s), intro final bbbc9836, morir a42daee6, mente ce3d409c (se usan 0,8–4,7 s), mente tramos ac47476f, d1736d87, 771345c2.
- Seedance: entrada intro 70494672, salida intro 8cd306de, entrada morir 2729917c (la 35052279 se descartó), salida morir c43e42da, entrada mente e2ac0a15, salida mente 7f630293.
- Gasto: 177 cr (saldo medido 692,01 → 515,01), unos USD 9,91.
