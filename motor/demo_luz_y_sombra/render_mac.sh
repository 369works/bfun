#!/bin/bash
# Render del demo «Luz y Sombra» en el Mac con los originales locales (sin Drive).
# Uso: bash render_mac.sh /ruta/a/B-Fun   (carpeta con IMG_5640.MOV, IMG_8554.MOV, IMG_0007.MOV, IMG_0009.MOV)
set -e
B="${1:-$HOME/Documents/B-Fun}"; H="$(cd "$(dirname "$0")" && pwd)"; O="$B/render_demo"; mkdir -p "$O"
R="$H/../render.py"
# 1) audio maestro a 48 kHz estéreo: MEL 0007 desde 0 s y MEL 0009 desde 891 s (reloj del episodio)
[ -s "$O/master48.wav" ] || ffmpeg -v error -y -i "$B/IMG_0007.MOV" -i "$B/IMG_0009.MOV" -filter_complex \
  "[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=891[a];[1:a]aresample=48000,aformat=channel_layouts=stereo[b];[a][b]concat=n=2:v=0:a=1[o]" \
  -map "[o]" -c:a pcm_s16le "$O/master48.wav"
# 2) EDL con rutas locales
python3 - "$B" "$H" "$O" <<'PY'
import json, sys
B, H, O = sys.argv[1:4]
M = {"1lxFu3dabfyxWvTyufBKZoE7EX_C_rS2t": "IMG_5640.MOV", "110mTARhv4Xi7CBDjpDudFpfCQ4CoOGnU": "IMG_8554.MOV",
     "1tf-GUpnOVBAmnZZDzUgRRlXYqIPZZcEU": "IMG_0007.MOV", "15b7CvDov5ntocFTzxRquxgnPy1FMBw3n": "IMG_0009.MOV"}
for n in ["misa", "ceremonias", "cold", "resto"]:
    d = json.load(open(f"{H}/edl_{n}.json"))
    for s in d:
        for p in s["planos"]: p["archivo"] = f"{B}/{M[p['archivo'].split('/')[-1]]}"
    json.dump(d, open(f"{O}/edl_{n}.json", "w"), indent=1)
PY
cd "$O"
python3 "$R" edl_misa.json --audio master48.wav --formato 9:16 --encuadre "$H/encuadre916.json" --out misa_limpio.mp4
python3 "$R" edl_ceremonias.json --audio master48.wav --formato 9:16 --encuadre "$H/encuadre916.json" --out ceremonias_limpio.mp4
python3 "$R" edl_cold.json --audio master48.wav --formato 16:9 --encuadre "$H/encuadre169.json" --out cold.mp4
python3 "$R" edl_resto.json --audio master48.wav --formato 16:9 --encuadre "$H/encuadre169.json" --out resto.mp4
for f in misa_limpio ceremonias_limpio cold resto; do
  echo "$f video $(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 $f.mp4) audio $(ffprobe -v error -select_streams a -show_entries stream=duration -of csv=p=0 $f.mp4) $(du -m $f.mp4 | cut -f1) MB"
done
# 3) devolver los 4 videos limpios como borrador de release privado del repo (subtítulos y firma se agregan en la nube)
gh release create "demo-luz-y-sombra-$(date +%m%d%H%M)" --repo 369works/bfun --draft --title "Demo Luz y Sombra (limpios)" \
  --notes "Render local sin subtitulos ni firma" misa_limpio.mp4 ceremonias_limpio.mp4 cold.mp4 resto.mp4
echo "SUBIDO"
