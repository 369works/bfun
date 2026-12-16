#!/bin/bash
# Render de una viral 9:16 en el Mac: capa B FUN (subtítulos + sello animado arriba a la derecha) y cierre de marca
# «Mira el episodio completo» (motor/marca.py). Si no hay capa con sello, usa solo la de subtítulos.
# Uso: bash viral_mac.sh NOMBRE /ruta/a/B-Fun  → usa edl_NOMBRE.json y capas/NOMBRE_bfun_v.mov
#      crea render_demo/final/viral-NOMBRE_limpio.mp4 y viral-NOMBRE_diseno.mp4
set -e
N="$1"; B="${2:-$HOME/Documents/B-Fun}"; H="$(cd "$(dirname "$0")" && pwd)"; O="$B/render_demo"; F="$O/final"; C="$H/capas"; mkdir -p "$F"
[ -s "$O/master48.wav" ] || { echo "falta master48.wav: corre render_mac.sh primero"; exit 1; }
python3 - "$B" "$H" "$O" "$N" <<'PY'
import json, sys
B, H, O, N = sys.argv[1:5]
M = {"1lxFu3dabfyxWvTyufBKZoE7EX_C_rS2t": "IMG_5640.MOV", "110mTARhv4Xi7CBDjpDudFpfCQ4CoOGnU": "IMG_8554.MOV",
     "1tf-GUpnOVBAmnZZDzUgRRlXYqIPZZcEU": "IMG_0007.MOV", "15b7CvDov5ntocFTzxRquxgnPy1FMBw3n": "IMG_0009.MOV"}
d = json.load(open(f"{H}/edl_{N}.json"))
for s in d:
    for p in s["planos"]: p["archivo"] = f"{B}/{M[p['archivo'].split('/')[-1]]}"
json.dump(d, open(f"{O}/edl_{N}_local.json", "w"), indent=1)
PY
cd "$O"
python3 "$H/../render.py" "edl_${N}_local.json" --audio master48.wav --formato 9:16 --encuadre "$H/encuadre916.json" --out "${N}.mp4"
ENC=(-c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 30 -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart)
# Une el video con el cierre: transición circular de 0,6 s (círculo del manual que se abre) y cruce de audio igual de largo
une() { local D; D=$(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$1"); local OF; OF=$(python3 -c "print(max(float('$D'.split(',')[0])-0.6,0))")
  ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[0:v]setsar=1,fps=30,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,settb=1/30[v0];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:v]setsar=1,fps=30,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,settb=1/30[v1];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];[v0][v1]xfade=transition=circleopen:duration=0.6:offset=$OF[v];[a0][a1]acrossfade=d=0.6:c1=tri:c2=tri[a]" -map "[v]" -map "[a]" "${ENC[@]}" "$3"; }
CAPA="$C/${N}_marca_v.mov"; [ -s "$CAPA" ] || CAPA="$C/${N}_bfun_v.mov"
CIERRE="$C/cierre_916.mp4"; [ -s "$CIERRE" ] || CIERRE="$C/firma1_916.mp4"
ffmpeg -v error -y -i "${N}.mp4" -i "$CAPA" -filter_complex "[0:v][1:v]overlay=eof_action=pass:format=auto,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]" -map "[v]" -map 0:a "${ENC[@]}" "_${N}_sub.mp4"
une "${N}.mp4" "$CIERRE" "$F/viral-${N}_limpio.mp4"
une "_${N}_sub.mp4" "$CIERRE" "$F/viral-${N}_diseno.mp4"; rm -f "_${N}_sub.mp4"
for f in "$F/viral-${N}_limpio.mp4" "$F/viral-${N}_diseno.mp4"; do echo "$(basename "$f") video $(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$f") audio $(ffprobe -v error -select_streams a -show_entries stream=duration -of csv=p=0 "$f")"; done
