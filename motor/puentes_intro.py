#!/usr/bin/env python3
"""puentes_intro.py — arma la base del intro con puentes de pintura sobre el video real (Santi 16 dic).

real (último cuadro del inicio en frío) → metamorfosis Seedance real→pintura → intro de metamorfosis → ojo sostenido
(ahí entra el rótulo) → metamorfosis Seedance pintura→estudio real → cuadro real del primer plano del resto.
Las costuras con los cuadros reales van con un fundido corto (0,3 s), porque el modelo no clava el cuadro real exacto.
Uso: python3 puentes_intro.py cold_fin.png p1.mp4 intro_x2.mp4 p2.mp4 resto_ini.png salida.mp4 [--t1 0.4:2.0 --t2 0.6:2.6 --hold 1.6]
Imprime el segundo del rótulo y de su salida para intro_pintura.py (--titulo/--titulo-fin, --hold 0).
"""
import argparse, subprocess, json
ap = argparse.ArgumentParser()
for x in ["cold_fin", "p1", "intro", "p2", "resto_ini", "salida"]: ap.add_argument(x)
ap.add_argument("--t1", default="0.0:2.0"); ap.add_argument("--t2", default="0.6:2.6"); ap.add_argument("--hold", type=float, default=1.6)
ap.add_argument("--fundido", type=float, default=0.3, help="fundido de salida al cuadro real del resto")
ap.add_argument("--fundido-entrada", type=float, default=0.2, help="corto y desde el cuadro 0 del modelo (misma pose que el real); si el modelo ya movió la cabeza, el fundido deja dos poses encimadas")
ap.add_argument("--alinea1", default="1.03:18:12", help="escala:dx:dy del puente 1 para calzar con el cuadro real (el modelo lo devuelve ~3 %% más chico y corrido)")
ap.add_argument("--vel1", type=float, default=1.0, help="velocidad del puente 1 (0,65 = más lento y suave; Santi 23:45Z)")
ap.add_argument("--vel2", type=float, default=1.0, help="velocidad del puente 2")
ap.add_argument("--cola", type=float, default=0.034, help="cuadro real sostenido al final (más largo se ve congelado)")
a = ap.parse_args(); W, H, FPS, F, FE = 1920, 1080, 30, a.fundido, a.fundido_entrada
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
k, dx, dy = map(float, a.alinea1.split(":")); SW, SH = int(round(W * k / 2) * 2), int(round(H * k / 2) * 2); CX, CY = int((SW - W) / 2 - dx), int((SH - H) / 2 - dy)
p1a, p1b = map(float, a.t1.split(":")); p2a, p2b = map(float, a.t2.split(":")); di = dur(a.intro)
N = f"scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1,format=yuv420p,settb=1/{FPS}"
fc = (f"[0:v]{N},trim=0:{max(FE, 0.034) + 0.034},setpts=PTS-STARTPTS[c];"
      f"[1:v]trim={p1a}:{p1b},setpts=(PTS-STARTPTS)/{a.vel1},{N},scale={SW}:{SH}:flags=lanczos,crop={W}:{H}:{CX}:{CY},setsar=1[s1];"
      f"[2:v]{N},tpad=stop_mode=clone:stop_duration={a.hold}[i];"
      f"[3:v]trim={p2a}:{p2b},setpts=(PTS-STARTPTS)/{a.vel2},{N}[s2];"
      f"[4:v]{N},trim=0:{F + a.cola},setpts=PTS-STARTPTS[r];" +
      (f"[c][s1]xfade=transition=fade:duration={FE}:offset=0.034[x1];" if FE > 0 else "[c]nullsink;[s1]null[x1];"))
# sin fundido de entrada: el puente arranca directo (la pintura ya venía cayendo en el inicio en frío, pintura_entrada.py)
L1 = (0.034 if FE > 0 else 0) + (p1b - p1a) / a.vel1                       # largo de [c]+[s1] tras el fundido
fc += f"[x1][i]concat=n=2:v=1:a=0[x2];"
L2 = L1 + di + a.hold
fc += f"[x2][s2]concat=n=2:v=1:a=0,settb=1/{FPS}[x3];"
L3 = L2 + (p2b - p2a) / a.vel2
fc += f"[x3][r]xfade=transition=fade:duration={F}:offset={L3 - F:.3f},setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", "2", "-i", a.cold_fin, "-i", a.p1, "-i", a.intro, "-i", a.p2, "-loop", "1", "-t", "2", "-i", a.resto_ini,
                "-filter_complex", fc, "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", a.salida], check=True)
print(json.dumps({"salida": a.salida, "dur": round(dur(a.salida), 3), "titulo": round(L1 + di - 1.0, 3), "titulo_fin": round(L2 + 0.2, 3)}))
