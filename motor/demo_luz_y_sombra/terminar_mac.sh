#!/bin/bash
# Termina el demo en el Mac sin libass: superpone las capas transparentes (subtítulos y rótulos hechos en la nube) y pega la firma.
# Uso: bash terminar_mac.sh /ruta/a/B-Fun   (después de render_mac.sh)
set -e
B="${1:-$HOME/Documents/B-Fun}"; H="$(cd "$(dirname "$0")" && pwd)"; O="$B/render_demo"; F="$O/final"; C="$H/capas"; mkdir -p "$F"
ENC=(-c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -r 30 -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart)
sub() { ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[0:v][1:v]overlay=eof_action=pass:format=auto,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]" -map "[v]" -map 0:a "${ENC[@]}" "$3"; }
une() { local out="${@: -1}"; local n=$(($#-1)); local ins=(); local f=""; local i=0
  for x in "${@:1:$n}"; do ins+=(-i "$x"); f+="[$i:v]setsar=1,fps=30,format=yuv420p[v$i];[$i:a]aresample=48000,aformat=channel_layouts=stereo[a$i];"; i=$((i+1)); done
  for ((i=0;i<n;i++)); do f+="[v$i][a$i]"; done; f+="concat=n=$n:v=1:a=1[v][a]"
  ffmpeg -v error -y "${ins[@]}" -filter_complex "$f" -map "[v]" -map "[a]" "${ENC[@]}" "$out"; }
cd "$O"
for n in misa ceremonias; do
  sub ${n}_limpio.mp4 "$C/${n}_v.mov" "$F/_${n}_sub.mp4"
  une ${n}_limpio.mp4 "$C/firma1_916.mp4" "$F/viral-${n}_limpio.mp4"
  une "$F/_${n}_sub.mp4" "$C/firma1_916.mp4" "$F/viral-${n}_subtitulado.mp4"
done
sub cold.mp4 "$C/cold_v.mov" "$F/_cold_sub.mp4"; sub resto.mp4 "$C/resto_v.mov" "$F/_resto_sub.mp4"
une cold.mp4 "$C/firma5_169.mp4" resto.mp4 "$F/capitulo_limpio.mp4"
une "$F/_cold_sub.mp4" "$C/firma5_169.mp4" "$F/_resto_sub.mp4" "$F/capitulo_subtitulado.mp4"
rm -f "$F"/_*.mp4
for f in "$F"/*.mp4; do echo "$(basename "$f") video $(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$f") audio $(ffprobe -v error -select_streams a -show_entries stream=duration -of csv=p=0 "$f") $(du -m "$f" | cut -f1) MB"; done
