#!/usr/bin/env python3
"""prosodia.py — señales de emoción en la voz, por segundo (gratis): volumen, velocidad, pausas, tono.

Uso: python3 prosodia.py master.wav --transcripcion tr_voces.json --out prosodia.json

Por cada segundo: energía en dB (z contra la propia persona que habla), tono medio (autocorrelación
80–400 Hz, z contra su persona), palabras por segundo en ventana de 5 s (z) y pausas > 1,5 s.
«agitacion» = media de los z positivos de energía, tono y velocidad: sube cuando alguien levanta la voz,
se acelera o se le quiebra el tono. Las pausas largas en medio de un tema (silencio dramático) se marcan aparte.
"""
import argparse, json, wave
import numpy as np
SR = 16000
ap = argparse.ArgumentParser(); ap.add_argument("wav"); ap.add_argument("--transcripcion", required=True)
ap.add_argument("--out", required=True); a = ap.parse_args()
with wave.open(a.wav) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
n = len(x) // SR
pal = [p for s in json.load(open(a.transcripcion))["segmentos"] for p in s["palabras"]]
quien = [None] * n; habla = np.zeros(n, bool)
for p in pal:
    for t in range(int(p["ini"]), min(n, int(p["fin"]) + 1)): quien[t] = p.get("quien", "?"); habla[t] = True
db = np.zeros(n); f0 = np.full(n, np.nan)
lags = np.arange(SR // 400, SR // 80)
for t in range(n):
    s = x[t * SR:(t + 1) * SR]; db[t] = 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-7)
    if habla[t]:
        v = s[:4096] - s[:4096].mean(); ac = np.correlate(v, v, "full")[len(v) - 1:]
        if ac[0] > 0:
            k = lags[np.argmax(ac[lags])]
            if ac[k] / ac[0] > 0.3: f0[t] = SR / k
ini = np.array([p["ini"] for p in pal])
vel = np.array([((ini >= t - 2.5) & (ini < t + 2.5)).sum() / 5 for t in range(n)])
def z(v):
    out = np.zeros(n)
    for q in set(q for q in quien if q):
        m = np.array([qq == q for qq in quien]) & ~np.isnan(v)
        if m.sum() > 10: out[m] = (v[m] - np.nanmedian(v[m])) / (np.nanstd(v[m]) + 1e-6)
    return out
zdb, zf0, zvel = z(db), z(f0), z(vel.astype(float))
agit = (np.clip(zdb, 0, None) + np.clip(zf0, 0, None) + np.clip(zvel, 0, None)) / 3
pausas = []
fins = [p["fin"] for p in pal]
for a_, b_ in zip(pal, pal[1:]):
    if b_["ini"] - a_["fin"] > 1.5: pausas.append({"t": round(a_["fin"], 2), "dur": round(b_["ini"] - a_["fin"], 2), "antes": a_.get("quien"), "despues": b_.get("quien")})
serie = [{"t": t, "quien": quien[t], "db": round(float(db[t]), 1), "z_vol": round(float(zdb[t]), 2), "z_tono": round(float(zf0[t]), 2),
          "z_vel": round(float(zvel[t]), 2), "agitacion": round(float(agit[t]), 2)} for t in range(n)]
picos = [s for s in serie if s["agitacion"] >= 1.5]
json.dump({"serie": serie, "pausas": pausas, "picos": picos}, open(a.out, "w"), ensure_ascii=False)
print(n, "s,", len(picos), "picos de agitación,", len(pausas), "pausas largas ->", a.out)
