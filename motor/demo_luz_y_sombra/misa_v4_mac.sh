#!/bin/bash
# Viral de la misa v4 (hilo narrativo: tesis → sermón → niñez → conclusión → eco de la host) con subtítulos B FUN.
# Uso: bash misa_v4_mac.sh /ruta/a/B-Fun   → render_demo/final/viral-misa_v4_limpio.mp4 y viral-misa_v4_diseno.mp4
set -e
B="${1:-$HOME/Documents/B-Fun}"; H="$(cd "$(dirname "$0")" && pwd)"; O="$B/render_demo"; F="$O/final"; C="$H/capas"; mkdir -p "$F"
[ -s "$O/master48.wav" ] || { echo "falta master48.wav: corre render_mac.sh primero"; exit 1; }
python3 - "$B" "$H" "$O" <<'PY'
import json, sys
B, H, O = sys.argv[1:4]
M = {"1lxFu3dabfyxWvTyufBKZoE7EX_C_rS2t": "IMG_5640.MOV", "110mTARhv4Xi7CBDjpDudFpfCQ4CoOGnU": "IMG_8554.MOV",
     "1tf-GUpnOVBAmnZZDzUgRRlXYqIPZZcEU": "IMG_0007.MOV", "15b7CvDov5ntocFTzxRquxgnPy1FMBw3n": "IMG_0009.MOV"}
d = json.load(open(f"{H}/edl_misa.json"))
for s in d:
    for p in s["planos"]: p["archivo"] = f"{B}/{M[p['archivo'].split('/')[-1]]}"
json.dump(d, open(f"{O}/edl_misa_v4.json", "w"), indent=1)
PY
cd "$O"
python3 "$H/../render.py" edl_misa_v4.json --audio master48.wav --formato 9:16 --encuadre "$H/encuadre916.json" --out misa_v4.mp4
ENC=(-c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -r 30 -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart)
une() { ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[0:v]setsar=1,fps=30,format=yuv420p[v0];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:v]setsar=1,fps=30,format=yuv420p[v1];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" "${ENC[@]}" "$3"; }
ffmpeg -v error -y -i misa_v4.mp4 -i "$C/misa_bfun_v.mov" -filter_complex "[0:v][1:v]overlay=eof_action=pass:format=auto[v]" -map "[v]" -map 0:a "${ENC[@]}" _misa_v4_sub.mp4
une misa_v4.mp4 "$C/firma1_916.mp4" "$F/viral-misa_v4_limpio.mp4"
une _misa_v4_sub.mp4 "$C/firma1_916.mp4" "$F/viral-misa_v4_diseno.mp4"; rm -f _misa_v4_sub.mp4
for f in "$F"/viral-misa_v4_*.mp4; do echo "$(basename "$f") video $(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$f") audio $(ffprobe -v error -select_streams a -show_entries stream=duration -of csv=p=0 "$f")"; done
