#!/bin/bash
# Capítulo (cold open + intro en pintura + resto) en el Mac, con capas de subtítulos y rótulos B FUN hechas en la nube.
# Uso: bash capitulo_mac.sh /ruta/a/B-Fun → render_demo/final/capitulo_limpio.mp4 y capitulo_diseno.mp4
set -e
B="${1:-$HOME/Documents/B-Fun}"; H="$(cd "$(dirname "$0")" && pwd)"; O="$B/render_demo"; F="$O/final"; C="$H/capas"; mkdir -p "$F"
[ -s "$O/master48.wav" ] || { echo "falta master48.wav: corre render_mac.sh primero"; exit 1; }
python3 - "$B" "$H" "$O" <<'PY'
import json, sys
B, H, O = sys.argv[1:4]
M = {"1lxFu3dabfyxWvTyufBKZoE7EX_C_rS2t": "IMG_5640.MOV", "110mTARhv4Xi7CBDjpDudFpfCQ4CoOGnU": "IMG_8554.MOV",
     "1tf-GUpnOVBAmnZZDzUgRRlXYqIPZZcEU": "IMG_0007.MOV", "15b7CvDov5ntocFTzxRquxgnPy1FMBw3n": "IMG_0009.MOV",
     "IMG_5643": "IMG_5643.MOV", "IMG_8556": "IMG_8556.MOV"}   # toma larga de ITALO y GENERAL en paralelo con 0009
for n in ["cold", "resto"]:
    d = json.load(open(f"{H}/edl_{n}.json"))
    for s in d:
        for p in s["planos"]: p["archivo"] = f"{B}/{M[p['archivo'].split('/')[-1]]}"
    json.dump(d, open(f"{O}/edl_{n}_local.json", "w"), indent=1)
PY
cd "$O"
python3 "$H/../render.py" edl_cold_local.json --audio master48.wav --formato 16:9 --encuadre "$H/encuadre169.json" --out cold.mp4
python3 "$H/../render.py" edl_resto_local.json --audio master48.wav --formato 16:9 --encuadre "$H/encuadre169.json" --out resto.mp4
ENC=(-c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 30 -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart)
sub() { ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[0:v][1:v]overlay=eof_action=repeat:format=auto,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]" -map "[v]" -map 0:a "${ENC[@]}" "$3"; }
une() { local out="${@: -1}"; local n=$(($#-1)); local ins=(); local f=""; local i=0
  # cada pedazo: el audio se rellena/corta a la duración exacta de su video (el AAC puede decodificar menos muestras y adelantar la voz)
  for x in "${@:1:$n}"; do local d; d=$(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$x" | head -1 | cut -d, -f1); ins+=(-i "$x")
    f+="[$i:v]setsar=1,fps=30,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v$i];[$i:a]aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,apad,atrim=end=$d,asetpts=PTS-STARTPTS[a$i];"; i=$((i+1)); done
  for ((i=0;i<n;i++)); do f+="[v$i][a$i]"; done; f+="concat=n=$n:v=1:a=1[v][a]"
  ffmpeg -v error -y "${ins[@]}" -filter_complex "$f" -map "[v]" -map "[a]" "${ENC[@]}" "$out"; }
# gráficas explicativas (graficos_cap.py): split = quien habla pasa a la mitad izquierda (recorte centrado en SPLIT_X) y el
# tablero ocupa la derecha; tablero/lista = la capa va sobre el plano completo. Solo en el capítulo con diseño.
RG=resto.mp4
if [ -s "$C/graficos_resto.json" ]; then
  FG=$(python3 - "$C" "${SPLIT_X:-765}" <<'PY'
import json, sys
C, X = sys.argv[1], sys.argv[2]; g = json.load(open(f"{C}/graficos_resto.json")); ins = ""; f = "[0:v]setsar=1[b0];"; k = 0
for i, x in enumerate(g):
    a, b = x["ini"], x["fin"]; en = f"enable='between(t,{a:.3f},{b:.3f})'"
    if x["formato"] == "split":
        f += f"[b{k}]split[b{k}x][c{k}];[c{k}]crop=960:1080:{X}:0[cr{k}];[b{k}x][cr{k}]overlay=0:0:{en}[b{k+1}];"; k += 1
    fu = x.get("fundido", 0); fd = f"format=yuva420p,fade=t=in:st=0:d={fu}:alpha=1,fade=t=out:st={b - a - fu:.3f}:d={fu}:alpha=1," if fu else ""
    f += f"[{i+1}:v]{fd}setpts=PTS+{a:.3f}/TB[g{i}];[b{k}][g{i}]overlay={x.get('x',0)}:{x.get('y',0)}:eof_action=pass:{en}[b{k+1}];"; k += 1
    ins += f" -i {C}/{x['capa']}"
print(ins + "|" + f + f"[b{k}]format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]")
PY
)
  ffmpeg -v error -y -i resto.mp4 ${FG%%|*} -filter_complex "${FG#*|}" -map "[v]" -map 0:a "${ENC[@]}" resto_g.mp4; RG=resto_g.mp4
fi
# pintura que cae sobre el final del inicio en frío antes del puente (pintura_entrada.py; la capa empieza en COLD_PINTURA_T)
CP=cold.mp4
# Ítalo hablando se vuelve pintura al final del inicio en frío (Muse video_edit + mancha líquida, motor/italo_pintura_muse.py); la capa empieza en COLD_ITALO_T = 9,867 con cuadros reales y termina en el cuadro real final
if [ -s "$C/pintura_italo_cold_169.mp4" ]; then
  ffmpeg -v error -y -i cold.mp4 -i "$C/pintura_italo_cold_169.mp4" -filter_complex "[1:v]format=yuva420p,fade=t=in:st=0:d=0.3:alpha=1,setpts=PTS+${COLD_ITALO_T:-9.867}/TB[p];[0:v][p]overlay=eof_action=repeat:format=auto,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]" -map "[v]" -map 0:a "${ENC[@]}" _cold_p.mp4; CP=_cold_p.mp4
elif [ -s "$C/cold_pintura.mov" ]; then
  ffmpeg -v error -y -i cold.mp4 -i "$C/cold_pintura.mov" -filter_complex "[1:v]setpts=PTS+${COLD_PINTURA_T:-10.8}/TB[p];[0:v][p]overlay=eof_action=pass:format=auto,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]" -map "[v]" -map 0:a "${ENC[@]}" _cold_p.mp4; CP=_cold_p.mp4
fi
sub "$CP" "$C/cold_v.mov" _cold_sub.mp4; sub "$RG" "$C/resto_v.mov" _resto_sub.mp4
# cierre CTA de marca (16:9) con la transición circular del manual: 0,6 s de cruce de imagen y de audio
cta() { local D; D=$(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$1"); local OF; OF=$(python3 -c "print(max(float('$D'.split(',')[0])-0.6,0))")
  ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[0:v]setsar=1,fps=30,format=yuv420p,settb=1/30[v0];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:v]setsar=1,fps=30,format=yuv420p,settb=1/30[v1];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];[v0][v1]xfade=transition=circleopen:duration=0.6:offset=$OF,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v];[a0][a1]acrossfade=d=0.6:c1=tri:c2=tri[a]" -map "[v]" -map "[a]" "${ENC[@]}" -shortest "$3"; }
CTA="$C/cierre_169.mp4"
# intro del podcast: metamorfosis en pintura (intro_pintura.py); INTRO=$C/firma5_169.mp4 vuelve a la firma de 5 s
INTRO="${INTRO:-$C/intro_puentes_169.mp4}"
une cold.mp4 "$INTRO" resto.mp4 _cap_limpio.mp4; cta _cap_limpio.mp4 "$CTA" "$F/capitulo_limpio.mp4"
une _cold_sub.mp4 "$INTRO" _resto_sub.mp4 _cap_diseno.mp4; cta _cap_diseno.mp4 "$CTA" "$F/capitulo_diseno.mp4"
rm -f _cold_p.mp4 _cold_sub.mp4 _resto_sub.mp4 _cap_limpio.mp4 _cap_diseno.mp4
for f in "$F/capitulo_limpio.mp4" "$F/capitulo_diseno.mp4"; do echo "$(basename "$f") video $(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$f") audio $(ffprobe -v error -select_streams a -show_entries stream=duration -of csv=p=0 "$f")"; done
