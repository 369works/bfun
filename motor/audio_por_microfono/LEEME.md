# Audio por micrófono: cada voz sale del micrófono de quien habla

Pedido de Jefe (24 dic 2026): en las tomas de Ítalo el audio sonaba de baja calidad. La causa: `master48.wav` sale solo de la cámara de MEL, y la voz de Ítalo se colaba 10 a 25 dB más bajo y con eco.

| Grabación | Qué micrófono trae | Uso |
| --- | --- | --- |
| MEL 0007 y 0009 | El de Mel | Voz de Mel y reloj del capítulo |
| ÍTALO 5643 | El de Ítalo, limpio | Voz de Ítalo desde 135,6 s y en el inicio en frío |
| ÍTALO 5640 | El del teléfono, con ruido y eco | No se usa |
| GENERAL 8554 | Las dos voces de cerca, opacas | Voz de Ítalo de 88,8 a 130 s, con el timbre igualado al de 5643 |
| GENERAL 8556 | Las dos voces de cerca | Reserva |

**Antes de montar otro episodio:** medir cada pista. Una cámara puede no haber recibido el micrófono, como la 5640.

## Pasos

1. Sacar cada pista sin recomprimir: `ffmpeg -i IMG_x.MOV -map 0:a:0 -vn -c copy x.m4a`. Están en la carpeta del proyecto, `b-fun/audio_por_microfono/`.
2. `python3 mezcla.py <audio> edl_cold_v3.json edl_resto.json v6.wav nueva.wav`. Alinea las pistas por tramo, decide quién habla por la diferencia de nivel, cruza en 60 ms, nivela, suaviza las «s» de Ítalo y pone un tono de sala muy bajo.
3. Unir con la imagen sin recodificarla: `ffmpeg -i v6.mp4 -i nueva.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k v7.mp4`.

El intro y el cierre conservan el audio de la v6. La sonoridad total queda igual (−18,6 LUFS) y la voz no se corre frente a la imagen.
