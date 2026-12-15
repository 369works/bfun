#!/usr/bin/env python3
"""voces.py — pone «quien» a cada palabra de la transcripción con el volumen de cada micrófono.

Uso: python3 voces.py tr.json --mic host=mic_host.wav --mic invitado=mic_inv.wav [--offset-host 0 ...] --out tr_voces.json
Sirve cuando cada persona tiene su micrófono (pista aparte o audio de su cámara). Para cada palabra
gana el micrófono con más energía relativa (dB sobre su propio piso de ruido). Si no hay pistas
separadas, usar Scribe de ElevenLabs (diarización) con cotización previa.
"""
import argparse, json, subprocess
import numpy as np
SR = 16000
def env(path):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32)
    k = SR // 100; x = x[: len(x) // k * k].reshape(-1, k)
    db = 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-7)
    return db - np.percentile(db, 10)
ap = argparse.ArgumentParser(); ap.add_argument("tr"); ap.add_argument("--mic", action="append", required=True)
ap.add_argument("--offset", action="append", default=[], help="persona=segundos (suma al reloj del mic)")
ap.add_argument("--out", required=True); a = ap.parse_args()
offs = dict(o.split("=") for o in a.offset)
mics = {n: (env(p), float(offs.get(n, 0))) for n, p in (m.split("=", 1) for m in a.mic)}
d = json.load(open(a.tr))
for s in d["segmentos"]:
    for w in s["palabras"]:
        sc = {}
        for n, (e, off) in mics.items():
            i0, i1 = int((w["ini"] - off) * 100), int((w["fin"] - off) * 100) + 1
            sc[n] = float(e[max(0, i0):max(i0 + 1, i1)].mean()) if i0 < len(e) else -99
        w["quien"] = max(sc, key=sc.get)
    qs = [w["quien"] for w in s["palabras"]]
    s["quien"] = max(set(qs), key=qs.count) if qs else None
json.dump(d, open(a.out, "w"), ensure_ascii=False)
