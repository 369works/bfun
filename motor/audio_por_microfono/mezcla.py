#!/usr/bin/env python3
"""mezcla.py — audio del capítulo con el micrófono de quien habla.

Uso: python3 mezcla.py <carpeta_audio> <edl_cold.json> <edl_resto.json> <capitulo.mp4> <salida.wav>

Medido el 24 dic (piloto Ítalo):
- La cámara de MEL (IMG_0007, IMG_0009) graba solo el micrófono de Mel: Ítalo se oye lejos, por la sala.
- La cámara GENERAL (IMG_8554, IMG_8556) recibe los micrófonos de cerca: ahí está el de Ítalo.
- La cámara de ÍTALO (IMG_5640, IMG_5643) graba con el micrófono del teléfono: es la de más ruido y eco. No se usa.
Quién habla sale de la diferencia de nivel entre las dos pistas: con Mel, su micrófono sube frente al general; con Ítalo, baja.
El reloj sigue siendo el de MEL (el de la v6), así que la imagen y los subtítulos no se mueven.
"""
import json, subprocess, sys
import numpy as np
SR = 48000; FPS = 30
def leer(p, extra=()):
    r = subprocess.run(["ffmpeg", "-v", "error", *extra, "-i", p, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)
def retraso(a, b):
    n = 2 * len(a); A, B = np.fft.rfft(a, n), np.fft.rfft(b, n); f = np.fft.rfftfreq(n, 1 / SR)
    C = B * np.conj(A); C /= np.abs(C) + 1e-12; C[(f < 150) | (f > 5000)] = 0
    c = np.abs(np.fft.irfft(C)); w = SR // 5; c = np.concatenate([c[-w:], c[:w]]); k = int(np.argmax(c))
    return (k - w) / SR, c[k] / c.std()
def tramo(x, t0, t1):
    i, n = int(round(t0 * SR)), int(round((t1 - t0) * SR)); y = np.zeros(n); a, b = max(0, i), min(len(x), i + n)
    if b > a: y[a - i:b - i] = x[a:b]
    return y
def env(x, ms=10):
    k = SR * ms // 1000; e = np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)); return 20 * np.log10(e + 1e-9)
def suave(x, n):
    return np.convolve(np.pad(x, (n // 2, n - 1 - n // 2), mode="edge"), np.ones(n) / n, "valid")
def eq(x, puntos):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); fr, db = zip(*puntos)
    return np.fft.irfft(F * 10 ** (np.interp(np.log10(f + 1), np.log10(np.array(fr) + 1), db) / 20), len(x))
EQ_ITALO = [(0, -60), (50, -30), (75, 0), (1200, 0), (2500, 5), (4000, 7), (8000, 6), (12000, 2), (24000, 0)]   # el micrófono llega opaco a la cámara general
EQ_MEL = [(0, -60), (50, -30), (75, 0), (24000, 0)]

def segmento(M, G, oM, oG, s, f):
    """Devuelve (mezcla, parte de Mel 0..1 cada 10 ms) entre s y f del reloj del episodio."""
    m = tramo(M, s - oM, f - oM)
    lag, conf = retraso(tramo(M, s - 6 - oM, f + 6 - oM), tramo(G, s - 6 - oG, f + 6 - oG))
    if conf < 8: raise SystemExit(f"alineación dudosa en {s}: {conf:.1f}")
    g = tramo(G, s - oG + lag, f - oG + lag)
    em, eg = env(m), env(g); n = min(len(em), len(eg)); em, eg = em[:n], eg[:n]
    p = lambda e: suave(10 ** (e / 10), 25)
    dif = 10 * np.log10(p(em) / p(eg)); voz = 10 * np.log10(p(eg)) > -42
    return m, g, dif, voz, lag, conf

def decide(dif, voz, umbral):
    """1 = Mel, 0 = Ítalo. En silencio sigue el último; un turno dura al menos 0,35 s."""
    q = np.where(voz, (dif > umbral).astype(int), -1); v = q[q >= 0]
    if not len(v): return np.zeros(len(q))
    act = v[0]; out = np.zeros(len(q), int); i = 0
    while i < len(q):
        if q[i] >= 0 and q[i] != act:
            w = q[i:i + 35]; w = w[w >= 0]
            if len(w) >= 12 and (w == q[i]).mean() > .7: act = q[i]
        out[i] = act; i += 1
    # adelanta cada cambio 60 ms para no comerse el ataque de la palabra
    a = np.concatenate([out[6:], np.repeat(out[-1], 6)])
    return a.astype(float)
