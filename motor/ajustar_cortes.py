#!/usr/bin/env python3
"""ajustar_cortes.py — mueve el inicio y el final de cada segmento de una EDL a un silencio real del audio.

Las marcas de tiempo de la transcripción se corren 50–200 ms; cortar con ellas deja uniones en mitad de una palabra.
Uso: python3 ajustar_cortes.py edl.json master.wav [--aire 0.35] [--palabras palabras_master.json]   (master.wav en el reloj del episodio)
- Inicio: el último silencio (≥ 60 ms) antes de que arranque la voz, dentro de −0,35/+0,15 s; arranca 60 ms antes de la voz.
- Final: el primer silencio (≥ 80 ms) después de la última palabra, dentro de −0,20/+0,45 s; deja hasta --aire de ese silencio.
- Entrada: si la voz real arranca más de --max-entrada (0,12 s) después del inicio, el inicio se corre hasta ahí (sin silencios incómodos).
- Silencio = energía por debajo del piso de ruido del tramo + 8 dB (ventanas de 10 ms).
Solo cambia el primer plano (ini) y el último (fin) de cada segmento; los cortes de cámara internos no tocan el audio."""
import argparse, json, subprocess, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("wav"); ap.add_argument("--aire", type=float, default=0.35)
ap.add_argument("--max-entrada", type=float, default=0.12, help="silencio máximo al inicio de un segmento antes de la voz (regla Santi 16 dic: sin segundos incómodos)")
ap.add_argument("--cola", type=float, default=0.15, help="aire tras el final real de la voz")
ap.add_argument("--palabras", default="", help="palabras_master.json: las ventanas se miden desde la primera y la última palabra")
a = ap.parse_args(); SR = 16000; H = 0.01
def leer(t0, t1):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t0, 0):.3f}", "-t", f"{t1 - t0:.3f}", "-i", a.wav, "-ac", "1", "-ar", str(SR),
                        "-f", "s16le", "-"], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.int16).astype(np.float32); n = int(SR * H)
    e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2) + 1e-9) for i in range(0, len(x) - n + 1, n)])
    return 20 * np.log10(e + 1e-9)
def corridas(sil):
    out, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]: j += 1
            out.append((i, j)); i = j
        else: i += 1
    return out
d = json.load(open(a.edl)); cambios = []
for s in d:
    p0, p1 = s["planos"][0], s["planos"][-1]
    ini, fin = p0["ini"], p1["fin"]
    if a.palabras:
        PW = PW if "PW" in dir() else json.load(open(a.palabras))
        ws = [w for w in PW if w[0] >= ini - 0.1 and w[0] < fin - 0.05 and w[1] <= fin + 0.05]   # solo palabras enteras dentro del tramo
        if ws: ini, fin = ws[0][0], ws[-1][1]          # anclas: arranque de la primera palabra y final de la última
    db = leer(ini - 2, fin + 2); piso = np.percentile(db, 10); sil = db < piso + 8
    t = lambda k: ini - 2 + k * H
    # inicio
    w0, w1 = int((2 - 0.35) / H), int((2 + 0.15) / H)
    cs = [c for c in corridas(sil[w0:w1]) if c[1] - c[0] >= 6]
    if cs:
        c = cs[-1]; voz = t(w0 + c[1]); nuevo = max(t(w0 + c[0]), voz - 0.06)
    else:   # habla seguida, sin silencio: el valle de energía más hondo (entre palabras) cerca del corte
        v0, v1 = int((2 - 0.30) / H), int((2 + 0.02) / H); sm = np.convolve(db, np.ones(3) / 3, "same")
        nuevo = t(v0 + int(np.argmin(sm[v0:v1])))
    # final
    base = int((fin - ini + 2) / H); w0, w1 = base - int(0.20 / H), base + int(0.45 / H)
    cs = [c for c in corridas(sil[w0:w1]) if c[1] - c[0] >= 8]
    if cs:
        c = cs[0]; nfin = t(w0 + c[0]) + min(a.aire, (c[1] - c[0]) * H - 0.03)
    else:
        v0, v1 = base - int(0.02 / H), base + int(0.30 / H); sm = np.convolve(db, np.ones(3) / 3, "same")
        nfin = t(v0 + int(np.argmin(sm[v0:v1])))
    # sin hueco incómodo al entrar: la voz real (energía sostenida ≥ 100 ms sobre el piso + 10 dB) arranca a lo sumo --max-entrada
    # después del corte. Las marcas de la transcripción pueden ir hasta 1 s adelantadas, así que se mide en el audio, no en el texto.
    k0 = int((nuevo - (ini - 2)) / H); voz_on = (db > piso + 10).astype(int)
    for k in range(k0, min(k0 + int(2.0 / H), len(voz_on) - 10)):
        if voz_on[k:k + 10].sum() >= 9:
            if t(k) - nuevo > a.max_entrada: nuevo = t(k) - a.max_entrada
            break
    if a.palabras:   # el aire nunca se come el arranque de la palabra siguiente (ni de quien sigue hablando)
        sig = [w for w in PW if w[0] >= fin - 0.02 and w[1] > fin + 0.01]   # la palabra siguiente, aunque arranque pegada
        if sig and sig[0][0] - fin < 1.0: nfin = min(nfin, max(sig[0][0] - 0.04, fin))
        ant = [w for w in PW if w[1] < ini - 0.01]
        if ant and ini - ant[-1][1] < 1.0: nuevo = max(nuevo, min(ant[-1][1] + 0.03, ini - 0.05))
    # cola sin hueco (Santi 16 dic: cero silencios incómodos en una unión): el corte cae a --cola s del final REAL de la voz,
    # medido en el audio (las marcas de la transcripción salen hasta 1 s tarde). Voz = 30 ms seguidos sobre el piso + 5 dB (la voz baja de quien no lleva el micrófono del master también cuenta).
    kf = min(int((nfin - (ini - 2)) / H), len(db) - 1); k_min = max(int((fin - 1.2 - (ini - 2)) / H), 3)
    for k in range(kf, k_min, -1):
        if (db[k - 2:k + 1] > piso + 5).all():
            nfin = min(nfin, max(t(k) + a.cola, fin - 1.2)); break
    if s.get("fin_fijo"): nfin = s["fin_fijo"]   # medido a mano en el audio de la cámara
    nuevo, nfin = round(nuevo, 2), round(nfin, 2)
    if nuevo >= p0["fin"] - 0.3 or nfin <= p1["ini"] + 0.3: continue
    p0["src_ini"] = round(p0["src_ini"] + nuevo - p0["ini"], 3); p0["ini"] = nuevo
    p1["fin"] = nfin; p1["src_fin"] = round(p1["src_ini"] + p1["fin"] - p1["ini"], 3)
    if p0 is not p1: p0["src_fin"] = round(p0["src_ini"] + p0["fin"] - p0["ini"], 3)
    cambios.append((round(ini, 2), nuevo, round(fin, 2), nfin))
k = 1                                      # segmentos que quedan pegados o montados en el reloj del episodio: uno solo
while k < len(d):
    x, y = d[k - 1]["planos"], d[k]["planos"]
    if y[0]["ini"] > x[0]["ini"] and y[0]["ini"] - x[-1]["fin"] < 0.3:
        x[-1]["fin"] = y[0]["ini"]; x[-1]["src_fin"] = round(x[-1]["src_ini"] + x[-1]["fin"] - x[-1]["ini"], 3)
        x.extend(y); d.pop(k); print(f"segmentos unidos en {y[0]['ini']:.2f}"); continue
    k += 1
json.dump(d, open(a.edl, "w"), ensure_ascii=False, indent=1)
for c in cambios: print(f"inicio {c[0]:8.2f} → {c[1]:8.2f}   final {c[2]:8.2f} → {c[3]:8.2f}")
