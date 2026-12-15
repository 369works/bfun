#!/usr/bin/env python3
"""sync.py — sincroniza las cámaras por la onda del audio (gratis).

Uso: python3 sync.py REFERENCIA.(wav|mp4) CAM1.mp4 CAM2.mp4 ... --out sync.json [--ventana 300]

Toma los primeros VENTANA segundos de cada archivo a 8 kHz y busca el desfase con correlación
cruzada (FFT). offset = segundos que hay que SUMAR al tiempo del archivo para pasar al reloj de la
referencia. Confianza = pico / segundo pico; por debajo de 3 revisar a mano (aplauso o claqueta).
"""
import argparse, json, subprocess
import numpy as np

SR = 8000
def audio(path, seg):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-t", str(seg), "-ac", "1", "-ar", str(SR),
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)
    x = np.abs(x)  # envolvente: robusta a micrófonos distintos
    k = SR // 100
    x = x[: len(x) // k * k].reshape(-1, k).mean(1)  # 100 Hz
    return (x - x.mean()) / (x.std() + 1e-6)

ap = argparse.ArgumentParser()
ap.add_argument("ref"); ap.add_argument("camaras", nargs="+"); ap.add_argument("--out", required=True)
ap.add_argument("--ventana", type=float, default=300)
a = ap.parse_args()
r = audio(a.ref, a.ventana)
res = {"referencia": a.ref, "camaras": []}
for c in a.camaras:
    x = audio(c, a.ventana)
    n = 1 << int(np.ceil(np.log2(len(r) + len(x))))
    cc = np.fft.irfft(np.fft.rfft(r, n) * np.conj(np.fft.rfft(x, n)), n)
    i = int(np.argmax(cc)); lag = i if i < n // 2 else i - n
    pico = cc[i]; cc2 = cc.copy(); cc2[max(0, i - 50): i + 50] = -np.inf
    conf = float(pico / (np.max(cc2) + 1e-6))
    res["camaras"].append({"archivo": c, "offset": round(lag / 100.0, 2), "confianza": round(conf, 2)})
    print(c, lag / 100.0, round(conf, 2))
json.dump(res, open(a.out, "w"), indent=1, ensure_ascii=False)
