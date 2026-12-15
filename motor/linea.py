#!/usr/bin/env python3
"""linea.py — arma el reloj común de todas las cámaras y el audio master del episodio.

Uso: python3 linea.py trabajo/manifiesto.json --ref GENERAL --out trabajo/linea.json [--master trabajo/master.wav]

1. Posición gruesa: creation_time de cada archivo (reloj del iPhone, precisión 1 s) menos el más temprano.
2. Ajuste fino: correlación de la envolvente del audio contra la cámara de referencia (±8 s alrededor
   de la posición gruesa, 100 Hz = 10 ms). Confianza = pico / segundo pico; < 2,5 queda la gruesa y se avisa.
   Los relojes de dos iPhone pueden diferir varios segundos: por eso la ventana es de ±8 s.
3. master.wav: el audio de la cámara de referencia puesto en el reloj común (silencio donde no grabó;
   ahí se rellena con la cámara que sí grabó). Es lo que se transcribe.
Salida: linea.json {"t0", "duracion", "archivos":[{camara, nombre, inicio, fin, confianza, proxy, wav, id}]}
"""
import argparse, datetime as dt, json, subprocess, wave
import numpy as np

SR = 16000
def leer(path):
    with wave.open(path) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
def env(x):
    k = SR // 100; x = np.abs(x[: len(x) // k * k]).reshape(-1, k).mean(1)
    return (x - x.mean()) / (x.std() + 1e-6)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("manifiesto"); ap.add_argument("--ref", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--master"); ap.add_argument("--ventana", type=float, default=8)
    a = ap.parse_args()
    fs = json.load(open(a.manifiesto))["archivos"]
    ts = [dt.datetime.fromisoformat(f["creation_time"].replace("Z", "+00:00")) for f in fs]
    t0 = min(ts)
    for f, t in zip(fs, ts): f["inicio"] = (t - t0).total_seconds(); f["confianza"] = None
    dur = max(f["inicio"] + f["duracion"] for f in fs)
    n = int(dur * 100) + 1
    ref = np.zeros(n, np.float32); tiene = np.zeros(n, bool); ref_audio = np.zeros(int(dur * SR) + 1, np.float32)
    for f in [f for f in fs if f["camara"] == a.ref]:
        x = leer(f["wav"]); e = env(x); i = int(f["inicio"] * 100)
        ref[i:i + len(e)] = e[: n - i]; tiene[i:i + len(e)] = True
        j = int(f["inicio"] * SR); ref_audio[j:j + len(x)] = x[: len(ref_audio) - j]
        f["confianza"] = "referencia"
    for f in [f for f in fs if f["camara"] != a.ref]:
        e = env(leer(f["wav"])); i0 = int(f["inicio"] * 100); w = int(a.ventana * 100)
        mejores = []
        for lag in range(-w, w + 1, 1):
            i = i0 + lag
            if i < 0 or i + len(e) > n: mejores.append(-1e9); continue
            m = tiene[i:i + len(e)]
            mejores.append(float((ref[i:i + len(e)][m] * e[m]).mean()) if m.sum() > 1000 else -1e9)
        mejores = np.array(mejores); k = int(np.argmax(mejores)); pico = mejores[k]
        otro = np.max(np.concatenate([mejores[: max(0, k - 30)], mejores[k + 30:]])) if len(mejores) > 60 else 0
        conf = pico / otro if otro > 0 else 99
        if pico > -1e8 and conf >= 2.5: f["inicio"] = round(f["inicio"] + (k - w) / 100, 2)
        f["confianza"] = round(float(conf), 2) if pico > -1e8 else "sin solape"
    for f in fs: f["fin"] = round(f["inicio"] + f["duracion"], 2)
    if a.master:
        for f in [f for f in fs if f["camara"] != a.ref]:  # rellenar huecos de la referencia
            x = leer(f["wav"]); j = int(f["inicio"] * SR); seg = ref_audio[j:j + len(x)]
            hueco = np.abs(seg) < 1e-5; seg[hueco] = x[: len(seg)][hueco]
        with wave.open(a.master, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(ref_audio, -1, 1) * 32767).astype(np.int16).tobytes())
    json.dump({"t0": t0.isoformat(), "duracion": round(dur, 2), "archivos": sorted(fs, key=lambda f: (f["camara"], f["inicio"]))},
              open(a.out, "w"), indent=1, ensure_ascii=False)
    for f in sorted(fs, key=lambda f: f["inicio"]):
        print(f"{f['camara']:8s} {f['nombre']:14s} {f['inicio']:8.2f} → {f['fin']:8.2f}  conf {f['confianza']}")

if __name__ == "__main__":
    main()
