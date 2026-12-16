#!/usr/bin/env python3
"""Mide cuánto se MUEVE un video, para copiar el ritmo de animación de un referente.

El extractor de estéticas (diseca/ficha) mira cortes, color y tiempos de plano, pero no la
velocidad de la animación DENTRO del plano. Este módulo la mide:
  - cuadros únicos por segundo (animación "en dos" = ~12),
  - cambio medio de imagen cada 0,25 s (0-255, escala de grises 96x54),
  - transformaciones grandes (>20) por segundo.
Uso: python3 movimiento.py referente.mp4 [nuestro1.mp4 ...] [--recorte 118] [--desde 3.5 --dur 60]
Regla aprendida (B-Fun, 16 dic): la pintura animada del referente cambia ~35 por 0,25 s y tiene una
transformación grande cada 0,4 s; Seedance 2.5 sale entre 1 y 14 sin ninguna. Si el nuestro queda
por debajo de la mitad del referente, NO se entrega.
"""
import argparse, subprocess, numpy as np

def gris(path, fps, desde=None, dur=None, recorte=0):
    vf = (f"crop=iw-{2*recorte}:ih:{recorte}:0," if recorte else "") + f"fps={fps},scale=96:54,format=gray"
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(desde)] if desde else []) + (["-t", str(dur)] if dur else []) + ["-i", path, "-vf", vf, "-f", "rawvideo", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.uint8).reshape(-1, 54, 96).astype(float)

def unicos(path, desde=None, dur=None):
    cmd = ["ffmpeg", "-v", "info"] + (["-ss", str(desde)] if desde else []) + (["-t", str(dur)] if dur else []) + ["-i", path, "-vf", "scale=320:-1,mpdecimate=hi=768:lo=320:frac=0.1,showinfo", "-an", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    return err.count("pts_time:")

def mide(path, a):
    g = gris(path, 4, a.desde, a.dur, a.recorte)
    d = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))
    seg = len(g) / 4
    return dict(seg=seg, cambio=d.mean(), mediana=float(np.median(d)), grandes_s=(d > 20).sum() / seg,
                unicos_s=unicos(path, a.desde, a.dur) / seg)

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("videos", nargs="+"); p.add_argument("--recorte", type=int, default=0)
    p.add_argument("--desde", type=float); p.add_argument("--dur", type=float); a = p.parse_intermixed_args()
    ref = None
    for i, v in enumerate(a.videos):
        r = mide(v, a); ref = ref or r
        ok = "" if i == 0 else ("  OK" if r["cambio"] >= ref["cambio"] / 2 else "  FALTA MOVIMIENTO")
        print(f"{v}: {r['seg']:.1f} s | únicos/s {r['unicos_s']:.1f} | cambio/0,25 s {r['cambio']:.1f} (med {r['mediana']:.1f}) | transformaciones grandes/s {r['grandes_s']:.2f}{ok}")
        a.recorte = 0; a.desde = None; a.dur = None
