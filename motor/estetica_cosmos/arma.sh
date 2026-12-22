# arma.sh : capítulo v6 = v5 1080p + 3 ventanas nuevas (ya con color y subtítulos, ver subs.sh); audio de la v5 intacto
C="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart"
ffmpeg -v error -y -i v5/c1080.mp4 -i b/S_intro.mp4 -i b/S_morir.mp4 -i b/S_mente.mp4 -filter_complex "
[1]setpts=PTS-STARTPTS+653/30/TB[a];[2]setpts=PTS-STARTPTS+5644/30/TB[b];[3]setpts=PTS-STARTPTS+7015/30/TB[c];
[0]setpts=PTS-STARTPTS[v];[v][a]overlay=eof_action=pass:enable='between(n,653,1356)'[x];[x][b]overlay=eof_action=pass:enable='between(n,5644,5868)'[y];[y][c]overlay=eof_action=pass:enable='between(n,7015,7903)',format=yuv420p,split[o][p];[p]scale=1280:720:flags=lanczos[q]" \
 -map "[o]" -map 0:a -c:a copy -r 30 -c:v libx264 -preset fast -crf 16 -maxrate 14M -bufsize 28M $C fin/c1080.mp4 \
 -map "[q]" -map 0:a -c:a copy -r 30 -c:v libx264 -preset fast -crf 18 -maxrate 6M -bufsize 12M $C fin/c720.mp4
