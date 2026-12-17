#!/usr/bin/env python3
"""pintura_entrada.py — la pintura empieza a caer sobre el video real ANTES del puente (Santi 16 dic 23:43Z:
"si no se ve demasiado de la nada").

La pintura no se dibuja: se recorta de un cuadro del propio puente Seedance (p1) ya alineado con el video real, comparando
contra el último cuadro real del inicio en frío. Esa cortina de pintura baja desde arriba durante los últimos segundos del
inicio en frío y llega justo a la posición que tiene en el cuadro `--desde-puente` del puente, que es donde arranca el puente.
Sale una capa qtrle argb transparente del largo del inicio en frío, para superponer en el Mac.

Uso: python3 pintura_entrada.py p1.mp4 cold_fin.png salida.mov --dur 13.367 --entra 10.8 --desde-puente 0.7 [--alinea1 1.03:18:12]
"""
import argparse, subprocess
import numpy as np
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser(); ap.add_argument("p1"); ap.add_argument("cold_fin"); ap.add_argument("salida")
ap.add_argument("--dur", type=float, required=True, help="largo del inicio en frío")
ap.add_argument("--entra", type=float, required=True, help="segundo del inicio en frío en que asoman las primeras gotas")
ap.add_argument("--desde-puente", type=float, default=0.7, help="cuadro del puente cuya pintura se recorta (y donde arranca el puente)")
ap.add_argument("--alinea1", default="1.03:18:12"); ap.add_argument("--muestra", help="mp4 de muestra sobre este video (inicio en frío)")
a = ap.parse_args(); W, H, FPS = 1920, 1080, 30
k, dx, dy = map(float, a.alinea1.split(":")); SW, SH = int(round(W * k / 2) * 2), int(round(H * k / 2) * 2)
CX, CY = int((SW - W) / 2 - dx), int((SH - H) / 2 - dy)
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.desde_puente), "-i", a.p1, "-frames:v", "1", "-vf",
                      f"scale={SW}:{SH}:flags=lanczos,crop={W}:{H}:{CX}:{CY}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
P = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(float)
R = np.asarray(Image.open(a.cold_fin).convert("RGB").resize((W, H))).astype(float)
# pintura = donde el puente ya no es el cuadro real y el color es de la paleta (saturado)
dif = np.abs(P - R).mean(2); mx, mn = P.max(2), P.min(2); sat = (mx - mn) / (mx + 1)
m = ((dif > 38) & (sat > 0.45)).astype(np.uint8) * 255
m = Image.fromarray(m).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.5))
M = np.asarray(m).astype(float) / 255
# solo la cortina que cuelga de arriba: lo conectado al borde superior (columna a columna, hasta el primer hueco)
col = np.cumprod(M > 0.5, axis=0).astype(float)
col = np.asarray(Image.fromarray((col * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255
A = np.minimum(M, np.maximum(col, 0)); fondo = int(np.max(np.where(A.max(1) > 0.5)[0])) + 4 if (A > 0.5).any() else 200
RGBA = np.dstack([P, A * 255]).astype(np.uint8)

def cuadro(t):
    if t < a.entra: return None
    u = min(1.0, (t - a.entra) / (a.dur - a.entra))
    e = u * u * (3 - 2 * u) * 0.35 + u ** 2.2 * 0.65          # entra muy despacio (solo las puntas) y se acelera hacia el puente
    off = int(round(-fondo * (1 - e)))
    im = np.zeros((H, W, 4), np.uint8)
    if off > -fondo: im[:H + off] = RGBA[-off:] if off < 0 else RGBA
    return im

n = int(round(a.dur * FPS))
if a.muestra:
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.muestra, "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-filter_complex", "[0:v][1:v]overlay=eof_action=pass,format=yuv420p", "-map", "0:a?", "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-shortest", a.salida]
else:
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-vf", "mpdecimate=hi=1:lo=1:frac=0", "-fps_mode", "vfr", "-c:v", "qtrle", "-pix_fmt", "argb", a.salida]
pr = subprocess.Popen(cmd, stdin=subprocess.PIPE); vacio = np.zeros((H, W, 4), np.uint8).tobytes()
for i in range(n):
    c = cuadro(i / FPS); pr.stdin.write(vacio if c is None else c.tobytes())
pr.stdin.close(); pr.wait(); print(a.salida, "cortina hasta y =", fondo)
