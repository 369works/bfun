# arma_inf.sh entrada.mp4 a0 a1 dur_e muse.mp4 salida.mp4 b0 b1 dur_x out.mp4   (puentes alineados x1,03 +20/+16)
set -e
E=$1; A0=$2; A1=$3; DE=$4; M=$5; X=$6; B0=$7; B1=$8; DX=$9; O=${10}
AL="scale=1978:1112:flags=lanczos,crop=1920:1080:9:0"
fe=$(python3 -c "print(($A1-$A0)/$DE)"); fx=$(python3 -c "print(($B1-$B0)/$DX)")
ffmpeg -v error -y -i $E -i $M -i $X -filter_complex "\
[0:v]trim=$A0:$A1,setpts=(PTS-STARTPTS)/$fe,fps=30,$AL,setsar=1[e];\
[1:v]fps=30,scale=1920:1080:flags=lanczos,setsar=1[m];\
[2:v]trim=$B0:$B1,setpts=(PTS-STARTPTS)/$fx,fps=30,$AL,setsar=1[x];\
[e][m][x]concat=n=3:v=1:a=0,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]" \
 -map "[v]" -an -c:v libx264 -crf 18 -pix_fmt yuv420p $O
ffprobe -v error -show_entries format=duration -of csv=p=0 $O
