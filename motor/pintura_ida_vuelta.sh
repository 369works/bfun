#!/bin/bash
# Momento de pintura (infografía conceptual): ida = Seedance real→pintura, vuelta = Seedance pintura→cuadro real del segundo de salida (sin cara doble). Quita cuadros repetidos y alinea (escala 1,03, dx/dy de alinea).
# uso: arma.sh ida.mp4 dxI dyI vuelta.mp4 dxV dyV salida.mp4
al(){ echo "scale=1978:1112:flags=lanczos,crop=1920:1080:$((29-$1)):$((16-$2)),setsar=1"; }
# ida: sin cuadros repetidos, tiempo parejo, x1.8 -> 2.24 s; vuelta: x2 -> 2.02 s; cuadros intermedios por mezcla
NI=$(ffmpeg -i "$1" -vf mpdecimate -f null - 2>&1 | grep -o "frame= *[0-9]*" | tail -1 | grep -o "[0-9]*$")
NV=$(ffmpeg -i "$4" -vf mpdecimate -f null - 2>&1 | grep -o "frame= *[0-9]*" | tail -1 | grep -o "[0-9]*$")
ffmpeg -v error -y -i "$1" -i "$4" -filter_complex "[0:v]mpdecimate,setpts=N*(4.04/$NI)/1.8/TB,$(al $2 $3),framerate=fps=30,trim=end=2.24,setpts=PTS-STARTPTS[f];[1:v]mpdecimate,setpts=N*(4.04/$NV)/2.0/TB,$(al $5 $6),framerate=fps=30,trim=end=2.02,setpts=PTS-STARTPTS[r];[f][r]concat=n=2:v=1,fps=30,trim=end=4.233,setpts=PTS-STARTPTS[v]" -map "[v]" -an -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$7"
echo "$7 $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$7") ida $NI vuelta $NV"
