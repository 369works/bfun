# subs.sh : color + subtítulos de las ventanas, antes de arma.sh.
# Color: el tablero EST dio nuestras animaciones más oscuras y más neón que las grabaciones de Jefe; se baja la saturación (x0,72) y se
# suben los medios tonos (gamma 1,25). El ajuste entra y sale en rampa dentro de las transiciones, para que el video real no cambie.
# Subtítulos: la capa webm tiene tiempos en milisegundos y, puesta directo sobre el capítulo, parpadeaba; aquí cada cuadro se numera de nuevo.
X="-r 30 -c:v libx264 -preset fast -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709"
col(){ K="clip((n-$1)/$2,0,1)*clip(($3-n)/$4,0,1)"; echo "settb=1/30,setpts=N,eq=eval=frame:saturation='1-0.28*$K':gamma='1+0.25*$K'"; }
sub(){ ffmpeg -v error -y -i b/V_$1.mp4 -c:v libvpx-vp9 -i capas/resto_v3_frases.webm -filter_complex "[0]$4[v];[1]trim=start_frame=$2:end_frame=$(($2+$3)),settb=1/30,setpts=N,format=yuva420p[s];[v][s]overlay=eof_action=repeat,format=yuv420p[o]" -map "[o]" $X b/S_$1.mp4; }
ffmpeg -v error -y -i b/V_intro.mp4 -vf "$(col 10 60 694 60),format=yuv420p" $X b/S_intro.mp4 &
sub morir 4287 225 "$(col 6 36 215 36)" & sub mente 5658 889 "$(col 6 44 879 55)" & wait
