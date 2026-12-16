#!/usr/bin/env python3
"""intro_pintura.py — arma el intro B FUN de metamorfosis (16:9, 1920x1080, 30 fps) para el capítulo.

Entra: el intro de metamorfosis ya encadenado (Seedance, 720p, ×2). Sale: el intro a 1080p con
  - cierre: el ojo se sostiene 1,6 s y entra una franja de pintura crema (vertida, con goteo) con «B FUN · Wake up. Have fun.»,
  - sonido propio sintetizado (sin créditos): bordón grave, un soplo de pintura en cada metamorfosis y un acorde al título,
  - etiqueta bt709 en todos los campos.
Uso: python3 intro_pintura.py intro_x2.mp4 salida.mp4 [--cortes 2.0,1.98,...]
"""
import argparse, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pintura import mancha, hervor, CREMA, NEGRO, ROJO

ap = argparse.ArgumentParser(); ap.add_argument("entrada"); ap.add_argument("salida")
ap.add_argument("--cortes", default="2.0,1.98,1.81,1.855,1.875,1.875,1.75"); ap.add_argument("--hold", type=float, default=1.6)
ap.add_argument("--titulo", type=float, help="segundo en que entra el rótulo (por defecto 1 s antes del final del video)")
ap.add_argument("--titulo-fin", type=float, help="segundo en que el rótulo se derrite y sale (por defecto no sale)")
ap.add_argument("--musica", help="pista (p. ej. ElevenLabs Music) en lugar del sonido sintetizado")
ap.add_argument("--golpe", type=float, default=8.0, help="segundo de la pista con el golpe final; cae cuando entra el rótulo")
ap.add_argument("--compas", type=float, default=1.0, help="el relleno antes del golpe se corta en múltiplos de esto (s)")
a = ap.parse_args()
W, H, FPS, SR = 1920, 1080, 30, 48000
dur_in = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.entrada], capture_output=True, text=True).stdout)
D = dur_in + a.hold; T0 = a.titulo if a.titulo is not None else dur_in - 1.0; TF = a.titulo_fin or 1e9         # el título entra 1 s antes de que termine el video
tmp = a.salida + ".tmp"; os.makedirs(tmp, exist_ok=True)

# 1) video a 1080p (lanczos) + sostén del último cuadro
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.entrada, "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS},tpad=stop_mode=clone:stop_duration={a.hold}",
                "-an", "-c:v", "libx264", "-crf", "14", f"{tmp}/base.mp4"], check=True)
# 2) capa del título (pintura vertida + texto), "en dos"
FB = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 60)
FR = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 40)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "qtrle", "-pix_fmt", "argb", f"{tmp}/titulo.mov"], stdin=subprocess.PIPE)
n = int(round(D * FPS)); prev = None
for i in range(n):
    t = i / FPS
    if i % 2 == 0 or prev is None:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); p = (t - T0) / 0.7
        sal = max(0.0, (t - TF) / 0.5)
        mancha(im, (560, 968, 1360, 1048), CREMA, p, t, seed=91, origen=(960, 1008), goteos=3, gota=(10, 22), salida=sal)
        if t > T0 + 0.35 and sal < 0.4:
            al = min(1, (t - T0 - 0.35) / 0.3) * (1 - sal / 0.4); dd = ImageDraw.Draw(im); j = hervor(t) % 3 - 1
            dd.text((700 + j * 0.8, 1008), "B FUN", font=FB, fill=NEGRO + (int(255 * al),), anchor="lm")
            dd.text((905 + j * 0.8, 1010), "·  Wake up. Have fun.", font=FR, fill=ROJO + (int(255 * al),), anchor="lm")
        prev = im
    ff.stdin.write(prev.tobytes())
ff.stdin.close(); ff.wait()
# 3) sonido sintetizado
N = int(D * SR); t = np.arange(N) / SR
bordon = 0.16 * (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t) + 0.25 * np.sin(2 * np.pi * 110 * t + 0.4 * np.sin(2 * np.pi * 0.2 * t)))
bordon *= np.minimum(t / 1.5, 1) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t))
r = np.random.default_rng(7); ruido = r.normal(0, 1, N)
k = np.ones(400) / 400; ruido_bajo = np.convolve(ruido, k, "same"); ruido_alto = ruido - np.convolve(ruido, np.ones(30) / 30, "same")
soplo = np.zeros(N); c = 0.0
for d in [float(x) for x in a.cortes.split(",")]:
    c += d; env = np.exp(-((t - (c - 0.35)) / 0.45) ** 2)        # crece hacia cada metamorfosis y se apaga
    soplo += env * (0.9 * ruido_bajo * 6 + 0.12 * ruido_alto)
acorde = np.zeros(N); m = t >= T0
for f, g in [(220, 0.12), (277.2, 0.08), (329.6, 0.09), (440, 0.05), (659.3, 0.025)]:
    acorde[m] += g * np.sin(2 * np.pi * f * (t[m] - T0)) * np.minimum((t[m] - T0) / 0.25, 1)
acorde *= np.exp(-np.maximum(t - T0 - 0.8, 0) * 0.9)
sal = (bordon + 0.22 * soplo + acorde) * np.minimum((D - t) / 0.6, 1)
sal = np.tanh(sal * 1.3) * 0.8
st = np.stack([sal, np.roll(sal, 240)], 1)
with wave.open(f"{tmp}/sonido.wav", "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
# 3b) música: el tramo antes del golpe se repite (cortado en compás) para que el golpe caiga con el rótulo
if a.musica:
    cr = subprocess.run(["ffmpeg", "-v", "error", "-i", a.musica, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    mu = np.frombuffer(cr, np.float32).reshape(-1, 2).astype(float); h = a.golpe; tg = T0 - 0.2
    off = max(0.0, round((2 * h - tg) / a.compas) * a.compas)
    pre = mu[int(off * SR):int(h * SR)] if tg > h else np.zeros((0, 2))
    if tg <= h: mu = mu[int((h - tg) * SR):]
    x = 480; fade = np.linspace(0, 1, x)[:, None]
    if len(pre) > x: pre[-x:] = pre[-x:] * (1 - fade) + mu[:x] * fade; mu = mu[x:]
    st = np.concatenate([pre, mu])[:N]; st = np.pad(st, ((0, max(0, N - len(st))), (0, 0)))
    st *= np.minimum(np.arange(N) / (0.08 * SR), 1)[:, None] * np.minimum((D - t) / 0.5, 1)[:, None]
    with wave.open(f"{tmp}/sonido.wav", "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
    print("música: golpe en", round(len(pre) / SR + 0, 2), "s (rótulo en", round(T0, 2), ")")
# 4) composición final
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/base.mp4", "-i", f"{tmp}/titulo.mov", "-i", f"{tmp}/sonido.wav", "-filter_complex",
                "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v];"
                "[2:a]loudnorm=I=" + ("-17" if a.musica else "-20") + ":TP=-1.5:LRA=11,aresample=48000[a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "slow",
                "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", str(FPS),
                "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", a.salida], check=True)
print(a.salida, f"{D:.2f} s")
