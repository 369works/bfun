---
uid: "20261216-0530"
type: context
status: active
created: "2026-12-16"
updated: "2026-12-16"
tags: [gastos, higgsfield, creditos, firme]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
resumen: "Cada gasto de créditos (Higgsfield, ElevenLabs) del proyecto B-Fun: fecha, qué, modelo, créditos, USD (1 cr = USD 0,056) y quién lo aprobó."
---

# CTX-registro-gastos — Créditos gastados en B-Fun

Regla: ningún gasto sin cotizar en cr y USD y sin el OK de Santi sobre los cuadros y el prompt exactos. Una generación por prueba.

| Fecha | Qué | Modelo | cr | USD | OK | Resultado |
|---|---|---|---|---|---|---|
| 2026-12-16 | Borrador del intro (helecho → nautilus → remolino → galaxia → iris), 8 s 480p | Seedance 2.5 omni_reference | 24 | 1,34 | Santi, tarjeta «Borrador 480p» | Rechazado («impresionantemente mediocre»). Se rehace con la estética de pintura animada del referente. |
| 2026-12-16 | 8 cuadros clave del intro en estilo pintura (7 salieron; el 6 lo bloqueó el filtro y no cobró) | gpt_image_2_6 | 7 | 0,39 | Santi, tarjeta «Sí, los 8 cuadros» | Hoja en /mnt/project-files/b-fun/intro_pintura/cuadros_hoja.jpg; se rehacen el 5 (estereotipo) y el 6. |
| 2026-12-16 | Cuadros 5 (pipa, silueta neutra) y 6 (manos que reciben energía) rehechos | gpt_image_2_6 | 2 | 0,11 | Santi, tarjeta «Solo rehacer 5 y 6» | Hoja completa de 8 en cuadros_hoja.jpg. |
| 2026-12-16 | 8 animaciones de 5 s en 480p de los cuadros v1 | Seedance 2.5 omni_reference (start_image) | 120 | 6,72 | Santi, tarjeta «Animar los 8 en 480p» | Movimiento OK, pero Santi rechazó los cuadros por infantiles (05:39Z) cuando ya estaban hechas. Borrador en intro_pintura_borrador_480p.mp4. Saldo 382,93 cr. |
| 2026-12-16 | 8 cuadros v2 del intro (más serios, poliedros 3D, 3 cuadros del referente como guía de estilo) | gpt_image_2_6 + image_references | 8 | 0,45 | Santi, tarjeta «Sí, los 8 cuadros v2» | Hoja en intro_pintura/v2/cuadros_v2_hoja.jpg. Saldo ≈374,93 cr. |
| 2026-12-16 | Prueba de animación v2: gota y ojo, 5 s 480p | Seedance 2.5 omni_reference (start_image) | 30 | 1,68 | Santi, tarjeta «Probar 2 primero» | Poliedros giran en 3D; la gota casi no cae. intro_pintura/v2/prueba_v2_gota_ojo.mp4. Saldo ≈344,93 cr. |
| 2026-12-16 | 6 animaciones v2 restantes, 5 s 480p | Seedance 2.5 omni_reference | 90 | 5,04 | Santi, tarjeta «Animar los 6» (pidió parar 10 s después; ya estaban hechas en 20 s, sin forma de cancelar) | Rechazadas por poco movimiento: medido 1–14 de cambio por 0,25 s contra 35 del referente (motor/movimiento.py). Saldo 254,93 cr. |
| 2026-12-16 | Prueba de metamorfosis gota → semilla, 4 s 480p (start_image + end_image) | Seedance 2.5 omni_reference | 12 | 0,67 | Santi, tarjeta «Probar 1 metamorfosis» | Transforma de verdad: cambio 16,9 (22,6 acelerado ×1,5, OK contra 34,6 del referente). Últimos ~1,4 s quietos. Saldo ≈242,93 cr. |
| 2026-12-16 | Cadena de 7 metamorfosis del intro, 4 s 720p (start_image + end_image) | Seedance 2.5 omni_reference | 196 | 10,98 | Santi, tarjeta «Directo en 720p» | intro_pintura/v3/intro_metamorfosis_720p.mp4 (20 s, ×1,5, cambio 17,6) y _x2 (15,2 s, cambio 21,2). Uniones sin corte (diferencia 1,4–5,5). Saldo ≈46,93 cr. |
| 2026-12-16 | Música del intro, 17 s instrumental 118 BPM | ElevenLabs Music v2.5 (Higgsfield) | 2,48 | 0,14 | Santi, tarjeta «Sí, generar 1 pista» | intro_pintura/v3/musica_intro_elevenlabs.mp3; el golpe en 8 s, se repite el compás para que caiga con el rótulo (intro_pintura.py --musica). Saldo ≈44,45 cr. |
| 2026-12-16 | 2 puentes real↔pintura, 4 s 480p (start_image cuadro real del capítulo, end_image cuadro del intro y al revés) | Seedance 2.5 omni_reference | 24 | 1,34 | Santi, tarjeta «Probar 2 puentes en 480p» | intro_pintura/v3/puente1/2_*.mp4 e intro_puentes_prueba480.mp4 (motor/puentes_intro.py). Transforman en ~1,5 s y quedan quietos el resto. Saldo ≈20,45 cr. |
| 2026-12-16 | Ítalo se vuelve silueta pintada meditando («Ella es yogi»), 4 s 480p (start_image cuadro real del resto 49,5 s + intro como referencia de estilo) | Seedance 2.5 omni_reference | 12 | 0,67 | Santi, «si hazlo» 23:43Z | intro_pintura/v4/yogi.mp4 → capas/pintura_yogi_169.mp4 (ida ×1,8, vuelta ×2, fundidos 0,3 s). Saldo medido después: 2,63 cr. |
| 2026-12-17 | 5 cuadros finales en pintura de las infografías conceptuales (Ítalo hablando, luz y sombra, túnel, salir del cuerpo ×2 por palabras en inglés) | GPT Image 2.6 | 5 | 0,28 | Santi recargó («listo ya tiene créditos») tras la cotización de 4 cr | intro_pintura/v4/infografias_pintura_cuadros_finales.jpg. Saldo antes: 1.000,01 cr. |
| 2026-12-17 | 4 animaciones conceptuales en pintura, 4 s 480p (start_image cuadro real, end_image cuadro en pintura) | Seedance 2.5 omni_reference | 48 | 2,69 | Santi, tarjeta «Los 4 en 480p (48 cr)» | Infografías nuevas del capítulo: el podcast se vuelve pintura y vuelve (método yogi). |
| 2026-12-17 | Puente Ítalo pintado → intro (start_image = último cuadro de Ítalo en pintura del inicio en frío, end_image = primer cuadro del intro), 4 s 480p | Seedance 2.5 omni_reference | 12 | 0,67 | Santi, tarjeta «Sí, 12 cr» 00:37Z | reemplaza el puente 1 del intro (puentes_intro.py) |
| 2026-12-17 | 3 vueltas pintura → real (start_image = cuadro en pintura, end_image = cuadro real del segundo de salida) para luz y sombra, túnel y salir del cuerpo, 4 s 480p | Seedance 2.5 omni_reference | 36 | 2,02 | Santi, tarjeta «Sí, 36 cr» 03:48Z | quita la cara doble al salir de la pintura |
| 2026-12-17 | Ítalo hablando en pintura con su boca real: video_edit de los últimos 4 s reales del inicio en frío (estilo de la imagen p0) | Seedance 2.5 video_edit 720p | 30 | 1,68 | Santi, tarjeta «Sí, 720p por 30 cr» 04:02Z | FALLÓ: tomó la imagen como primer cuadro (1,5 s quieto) y luego dejó el video real con tinte amarillo. No repetir |
| 2026-12-17 | Ítalo hablando en pintura con su boca real: video_edit de cold_ult4 (4 s) con la pintura p0 como image_reference | Muse Video 2.0 (Meta) 720p | 4 | 0,22 | Santi, tarjeta «Sí, Muse 4 s por 4 cr» 04:30Z | FUNCIONÓ: repinta todo el cuadro, la boca es la real. Job 6bd5922d; capas/italo_muse_pintura_crudo.mp4. Saldo ≈866 cr |
| 2026-12-17 | 2 infografías completas en pintura: «qué pasa al morir» (5 s) y «liberarse del cuerpo y la mente» (19 s); un primer intento de 19 s falló sin cobro | Muse Video 2.0 generate 720p | 24 | 1,34 | Santi 05:05Z: «tienes todas las aprobaciones… en 480» | capas/pintura_morir_169.mp4 y pintura_cuerpo_mente_169.mp4 |
| 2026-12-17 | 4 uniones real↔pintura (entrada y salida de cada infografía), 4 s 480p | Seedance 2.5 omni_reference | 48 | 2,69 | Santi 05:05Z (mismo mensaje) | motor/arma_infografia.sh. Saldo medido: 793,01 cr |
| 2026-12-18 | Puente de Ítalo y el cuarto en pintura (Muse) → gota del intro aprobado, 4 s 480p, prompt lento y elegante; reemplaza los primeros 2,0 s del intro (vuelta a lo real) | Seedance 2.5 omni_reference | 12 | 0,67 | Santi, tarjeta «Sí, 12 cr (USD 0,67)» 12:56Z | intro_pintura/v7/intro_desde_pintura_169.mp4 (job 62500b94). Se usa entero ×1,2 y empalma con el cuadro 61 del intro |
| 2026-12-18 | Escena de luz para «liberarse del cuerpo y la mente»: la cabeza azul se disuelve en luz, 10 s (refs: cuadro de la cabeza y de la luz de la infografía) | Muse Video 2.0 generate 720p | 10 | 0,56 | Jefe 17:35Z: «hasta 5 dólares en higgsfield» | job 40deda72. La infografía llegaba a la luz antes de que Ítalo dijera «solo había luz» |
| 2026-12-18 | Salida luz → cuadro real (start = último cuadro de Muse, end = real resto 218,2), 4 s 480p | Seedance 2.5 omni_reference | 12 | 0,67 | Jefe 17:35Z (mismo mensaje) | job fc406cff, ×1,5, alineada 1,03 +20/+16. Saldo después: ≈759 cr |
| 2026-12-18 | Cold v3: Ítalo en pintura sobre la toma final exacta («y esto es volver a la fuente divina y eterna»), 7 s | Muse Video 2.0 video_edit | 7 | 0,39 | Jefe 19:58Z («dale dale» al plan v3) | job 102f44a2; calzada con encuadre medido y tiempo por DTW de postura |
| 2026-12-18 | Cold v3: puente pintura → gota del intro, 4 s 480p | Seedance 2.5 omni_reference | 12 | 0,67 | Jefe 19:58Z | job ab22b097, ×1,24 (98 cuadros), alineado 1,03 +16/+16 |
| 2026-12-18 | Intro v5, entrada: Ítalo real → plástico azul en 1 s → se derrite en la gota, 4 s 480p | Seedance 2.5 omni_reference | 12 | 0,67 | Jefe 22:29Z («si ese tipo y estilo de entrada es la que quiero para el inicio y la salida del intro») | job 43eaf1c5, alineado 1,03 +18/+16 |
| 2026-12-18 | Intro v5, salida: ojo → cuarto en plástico azul → real, 4 s 480p | Seedance 2.5 omni_reference | 12 | 0,67 | Jefe 22:29Z | job b36a960f. Solo sirven 0–1,35 s: después copia el primer plano azul de la referencia y deja imagen doble |
| 2026-12-18 | Intro v5, salida: cuarto real → plástico azul (se usa al revés para terminar en el cuadro real), 4 s 480p | Seedance 2.5 omni_reference | 12 | 0,67 | Jefe 22:29Z | job be78e76d, alineado 1,03 +16/+16. Total del encargo: 77 cr ≈ USD 4,28 de 5 |
| 2026-12-19 | Capítulo v5: entrada al intro desde el nuevo cierre del frío («es la gran liberación», cuadro 652), Ítalo real → plástico azul → gota, 4 s 480p | Seedance 2.5 omni_reference | 12 | 0,67 | Jefe 00:24Z («tiene que terminar en una frase CONTUNDENTE cuando empieza el intro»), dentro de los USD 5 del 18 dic | job 48739e56, alineado 1,03 +20/+16. Total del encargo: 89 cr ≈ USD 4,95 de 5 |
| 2026-12-22 | Capítulo v6 cosmos: 16 cuadros clave en el estilo nuevo | GPT Image 2.6 | 16 | 0,90 | Jefe 22 dic 17:36Z («si tienes que hacer nuevos videos de higgsfield, hazlos») | motor/estetica_cosmos/cuadros |
| 2026-12-22 | Capítulo v6 cosmos: animaciones pasadas al estilo nuevo (5 + 18 + 26 s, y 28 s repetidos en tramos cortos) | Muse Video 2.0 video_edit | 77 | 4,31 | Jefe 22 dic 17:36Z («si tienes que hacer nuevos videos de higgsfield, hazlos») | Los tramos largos perdían el estilo; en tramos de 5 a 8 s calza |
| 2026-12-22 | Capítulo v6 cosmos: 6 entradas y salidas, 4 s 480p (una repetida por doble cara) | Seedance 2.5 omni_reference | 84 | 4,70 | Jefe 22 dic 17:36Z («si tienes que hacer nuevos videos de higgsfield, hazlos») | Total del encargo: 177 cr ≈ USD 9,91. Saldo 515,01 cr |

## 🔗 Relacionado

- [[CTX-reglas-firmes]]
- [[CTX-capacidades-reutilizables]]

