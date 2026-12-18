# Pintura calzada sobre el video (cold v3, 18 dic)

Problema de la v2: la pintura de Muse se ponía como máscara encima del video con un zoom y un retraso fijos (×1,29, 0,233 s). Muse no respeta ni el encuadre ni el tiempo de forma constante, así que la cara y las manos de la pintura no caían sobre las reales.

Método nuevo, en orden:

1. Muse `video_edit` sobre la toma EXACTA del corte (los 204 cuadros del plano final, 1280x720), `duration` = 7.
2. `reg4.py`: encuadre Muse → real buscado por correlación de bordes (lo de fondo no se mueve). Resultado cold v3: x = 0,98·u + 7,4 ; y = 0,93·v − 0,9 (en 640x360). Constante en toda la toma.
3. `lm.py` + `dtw.py`: tiempo. Postura (muñecas y nariz, mediapipe pose) en los dos videos y un DTW con pendiente limitada da, para cada cuadro real, el instante de Muse. Muse se adelanta hasta 1,3 s al final: un retraso fijo no sirve. Resultado en `tiempo_muse_cold_v3.npy`.
4. `pinta.py`: compone cuadro a cuadro. Pintura deformada al encuadre real, Ítalo primero (máscara de persona, desde la cara hacia abajo, 1,7 s), entorno después (1,8 s), y un acercamiento lento a 1,09 que se aplica igual a lo real y a la pintura (tapa el borde de abajo que Muse no cubre).
5. Puente a la gota: Seedance 480p con start = último cuadro pintado y end = cuadro 63 del intro aprobado; alineado ×1,03, recorte x 13 y 0; fundido 10 cuadros al entrar y 15 al salir.

Modelos de mediapipe: face_landmarker, pose_landmarker_full y selfie_multiclass_256x256 (storage.googleapis.com/mediapipe-models).
