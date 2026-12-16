#!/bin/bash
# Viral de la misa aprobada (mismos cortes y zooms) + subtítulos con el diseño B FUN (capa transparente hecha en la nube).
# Uso: bash misa_diseno_mac.sh /ruta/a/B-Fun
set -e
B="${1:-$HOME/Documents/B-Fun}"; H="$(cd "$(dirname "$0")" && pwd)"; F="$B/render_demo/final"
ffmpeg -v error -y -i "$F/viral-misa_limpio.mp4" -i "$H/capas/misa_bfun_v.mov" \
  -filter_complex "[0:v][1:v]overlay=eof_action=pass:format=auto,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]" -map "[v]" -map 0:a \
  -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -r 30 -c:a copy -movflags +faststart "$F/viral-misa_diseno.mp4"
echo "listo: $F/viral-misa_diseno.mp4 $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F/viral-misa_diseno.mp4") s"
