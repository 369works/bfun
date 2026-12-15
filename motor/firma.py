#!/usr/bin/env python3
"""firma.py — firma B FUN provisional, dibujada con los esquemas de la dirección creativa (sin créditos).

Uso: python3 firma.py --dur 5|1 --formato 16:9|9:16 --out firma.mp4
- 5 s (capítulo, después del cold open): red ramificada crema→turquesa, ramas, espiral que converge,
  corte a ojo cerrado (3,0–3,5 s) y ojo abierto con «B FUN» y «Wake up. Have fun.» hasta el final.
- 1 s (virales, al final): ojo cerrado → ojo abierto con «B FUN» y tagline.
Es provisional: reemplazar por el logo aprobado y las imágenes reales (galaxias, iris, neuronas) cuando existan.
Sale con pista de audio en silencio para poder concatenar.
"""
import argparse, math, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser(); ap.add_argument("--dur", type=float, default=5); ap.add_argument("--formato", default="16:9")
ap.add_argument("--out", required=True); ap.add_argument("--fps", type=int, default=30); a = ap.parse_args()
W, H = (1920, 1080) if a.formato == "16:9" else (1080, 1920)
FONDO, CREMA, TURQ = (19, 35, 43), (233, 196, 140), (154, 217, 198)
FB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; FR = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
S = min(W, H)

def mezcla(c1, c2, t): return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

def arbol(d, x, y, ang, largo, nivel, col, w):
    if nivel == 0 or largo < 2: return
    x2, y2 = x + largo * math.cos(ang), y + largo * math.sin(ang)
    d.line([(x, y), (x2, y2)], fill=col, width=max(1, int(w)))
    for da in (-0.45, 0.45):
        arbol(d, x2, y2, ang + da, largo * 0.72, nivel - 1, col, w * 0.75)

def red(d, t, zoom):
    col = mezcla(CREMA, TURQ, t); cx, cy = W / 2, H / 2; L = S * 0.16 * zoom
    for k in range(3):
        arbol(d, cx, cy, -math.pi / 2 + k * 2 * math.pi / 3, L, 6, col, S * 0.006)

def ramas(d, t, zoom):
    col = mezcla(CREMA, TURQ, t)
    arbol(d, W / 2, H / 2 + S * 0.3 * zoom, -math.pi / 2, S * 0.2 * zoom, 7, col, S * 0.007)

def espiral(d, t, zoom):
    col = mezcla(CREMA, TURQ, t); cx, cy = W / 2, H / 2; n = 140
    for i in range(n):
        th = i * 0.35 + t * 3; r = S * 0.004 * i * zoom * (1 - 0.5 * t)
        x, y = cx + r * math.cos(th), cy + r * math.sin(th); q = S * 0.004
        d.ellipse([x - q, y - q, x + q, y + q], fill=col)

def ojo(d, abierto, y0):
    cx, cy = W / 2, y0; ew, eh = S * 0.34, S * 0.2
    col = mezcla(CREMA, TURQ, abierto)
    pts = [(cx - ew / 2 + ew * i / 60, cy - eh / 2 * math.sin(math.pi * i / 60)) for i in range(61)]
    pts += [(cx + ew / 2 - ew * i / 60, cy + eh / 2 * math.sin(math.pi * i / 60)) for i in range(61)]
    d.line(pts, fill=col, width=max(2, int(S * 0.004)))
    if abierto > 0.35:
        r = S * 0.06 * min(1, (abierto - 0.35) / 0.65)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TURQ)
        p = r * 0.45; d.ellipse([cx - p, cy - p, cx + p, cy + p], fill=FONDO)

def marca(d, alfa, y0):
    f1 = ImageFont.truetype(FB, int(S * 0.11)); f2 = ImageFont.truetype(FR, int(S * 0.045))
    c = mezcla(FONDO, (245, 245, 240), alfa); c2 = mezcla(FONDO, TURQ, alfa)
    for txt, f, col, y in (("B FUN", f1, c, y0 + S * 0.18), ("Wake up. Have fun.", f2, c2, y0 + S * 0.32)):
        w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=col)

n = int(round(a.dur * a.fps)); tmp = tempfile.mkdtemp()
for k in range(n):
    t = k / a.fps; im = Image.new("RGB", (W, H), FONDO); d = ImageDraw.Draw(im)
    yo = H / 2 - S * 0.12
    if a.dur >= 4:
        if t < 1: red(d, t, 0.8 + 0.4 * t)
        elif t < 2: ramas(d, t - 1, 0.8 + 0.3 * (t - 1))
        elif t < 3: espiral(d, t - 2, 1.2 - 0.4 * (t - 2))
        elif t < 3.5: ojo(d, 0.0, yo)
        else:
            u = min(1, (t - 3.5) / 0.35); ojo(d, u, yo); marca(d, min(1, (t - 3.6) / 0.3) if t > 3.6 else 0, yo)
    else:
        if t < 0.3: ojo(d, 0.0, yo)
        else:
            u = min(1, (t - 0.3) / 0.25); ojo(d, u, yo); marca(d, min(1, (t - 0.35) / 0.2) if t > 0.35 else 0, yo)
    im.save(os.path.join(tmp, f"{k:04d}.png"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", os.path.join(tmp, "%04d.png"),
                "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(a.dur), "-c:v", "libx264", "-crf", "17",
                "-pix_fmt", "yuv420p", "-r", str(a.fps), "-c:a", "aac", "-b:a", "320k", "-shortest", a.out], check=True)
print("->", a.out)
