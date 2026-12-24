#!/usr/bin/env python3
"""mezcla.py — audio del capítulo con el micrófono de quien habla.

Uso: python3 mezcla.py <carpeta_audio> <edl_cold.json> <edl_resto.json> <audio_v6.wav> <salida.wav>
     carpeta_audio: M0007, G8554, M0009, I5643 (.m4a, pista de audio de cada .MOV sacada con ffmpeg -vn -c copy)

Qué micrófono trae cada grabación (medido el 24 dic por la caída del eco y el ruido):
- Cámara de MEL (0007 y 0009): solo el micrófono de Mel. Ítalo se cuela 10 a 25 dB más bajo, con eco. De ahí salía todo el audio hasta la v6.
- Cámara de ÍTALO, segunda parte (5643): el micrófono de Ítalo, limpio.
- Cámara de ÍTALO, primera parte (5640): entró el micrófono del teléfono, con ruido y eco. No sirve.
- Cámara GENERAL (8554 y 8556): las dos voces de cerca, algo opacas. Es la fuente de Ítalo en la primera parte.
Quién habla sale de la diferencia de nivel entre la pista de Mel y la de Ítalo.
El reloj es el de la pista de MEL, igual que en la v6: la imagen y los subtítulos no se mueven.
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
VOZ = [(0, -60), (50, -30), (75, 0), (24000, 0)]
C = 50 * 2 ** (np.arange(0, 27) / 3)   # tercios de octava para igualar el timbre
def tercios(x):
    P = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR)
    v = np.array([10 * np.log10(P[(f >= c / 1.122) & (f < c * 1.122)].sum() + 1e-12) for c in C]); return v - v[(C > 250) & (C < 1200)].mean()

def segmento(M, I, oM, oI, s, f):
    """Pistas de Mel y de Ítalo alineadas entre s y f del reloj del episodio, y la diferencia de nivel cada 10 ms."""
    lag, conf = retraso(tramo(M, s - 6 - oM, f + 6 - oM), tramo(I, s - 6 - oI, f + 6 - oI))
    if conf < 8: raise SystemExit(f"alineación dudosa en {s}: {conf:.1f}")
    m, i = tramo(M, s - oM, f - oM), tramo(I, s - oI + lag, f - oI + lag)
    p = lambda e: suave(10 ** (e / 10), 25); pm, pi = p(env(m)), p(env(i))
    return m, i, 10 * np.log10(pm / pi), lag, conf

def decide(dif, voz, umbral):
    """1 = Mel, 0 = Ítalo. En silencio sigue el último; para cambiar hace falta voz clara del otro durante 0,2 s."""
    q = np.where(voz & (np.abs(dif - umbral) > 2), (dif > umbral).astype(int), -1); v = q[q >= 0]
    act = v[0] if len(v) else 1; out = np.zeros(len(q), int)
    for k in range(len(q)):
        if q[k] >= 0 and q[k] != act:
            w = q[k:k + 30]; w = w[w >= 0]
            if len(w) >= 15 and (w == q[k]).mean() > .8: act = q[k]
        out[k] = act
    return np.concatenate([out[8:], np.repeat(out[-1], 8)])   # adelanta 80 ms para no comerse el ataque de la palabra

def nivela(x, voz, fuerza, meta=-20.0):
    """Lleva la voz a un nivel parejo: ganancia fija del micrófono + corrección lenta (3 s, ±5 dB)."""
    e = env(x)[:len(voz)]; v = np.where(voz, 10 ** (e / 10), 0)
    if voz.sum() < 20: return x * 0
    g0 = meta - fuerza; w = 300
    loc = suave(v, w) / np.maximum(suave(voz.astype(float), w), .02)
    d = np.clip(.7 * (meta - g0 - 10 * np.log10(loc + 1e-9)), -5, 5) * np.minimum(1, suave(voz.astype(float), w) / .15)
    g = g0 + suave(d, 100); t = np.arange(len(x)) / (SR / 100)
    return x * 10 ** (np.interp(t, np.arange(len(g)) + .5, g) / 20)

COLD, FIN = 652 / FPS, 319.80   # fin del inicio en frío; el último «Así es» es de Mel y ya se cruza con el cierre
def desesea(x, techo=-31.0, razon=4.0):
    """El micrófono de Ítalo marca mucho las «s»: baja solo la banda de 4,5 a 11 kHz, y solo cuando se pasa del techo."""
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); b = np.fft.irfft(F * (np.clip((f - 3800) / 900, 0, 1) * np.clip((12500 - f) / 1500, 0, 1)), len(x))
    k = SR // 500; e = 10 * np.log10(suave((b[:len(b) // k * k].reshape(-1, k) ** 2).mean(1), 5) + 1e-12)
    g = suave(-np.maximum(0, e - techo) * (1 - 1 / razon), 4); t = np.arange(len(x)) / k
    return x + b * (10 ** (np.interp(t, np.arange(len(g)) + .5, g) / 20) - 1)
def aire(ref, n, nivel=-62.0):
    """Tono de sala muy bajo y continuo: el micrófono de Ítalo queda en silencio digital entre frases y se notaría el salto con el de Mel."""
    P = np.abs(np.fft.rfft(ref * np.hanning(len(ref)))); f0 = np.fft.rfftfreq(len(ref), 1 / SR); P = suave(P, 41); f = np.fft.rfftfreq(n, 1 / SR)
    y = np.fft.irfft(np.interp(f, f0, P) * (f > 80) * np.exp(2j * np.pi * np.random.default_rng(3).random(len(f))), n); return y * 10 ** (nivel / 20) / y.std()
def lufs(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(r.split("I:")[-1].split()[0])
def limita(x, techo=1.5):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"alimiter=limit={10 ** (techo / 20) / 2}:attack=3:release=60:level=disabled:latency=1", "-f", "f32le", "-"], input=(x / 2).astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).astype(np.float64) * 2   # alimiter no acepta un techo mayor que 1

def main():
    D, cold, resto, v6, out = sys.argv[1:6]
    X = {k: leer(f"{D}/{k}.m4a") for k in ("M0007", "G8554", "M0009", "I5643")}; V = leer(v6)
    # bloque: pista de Mel y su inicio, pista de Ítalo y su inicio, umbral (dB) entre las dos voces, piso de voz
    A, B = ("M0007", 0.0, "G8554", 3.98, -18), ("M0009", 891.0, "I5643", 892.17, -11)
    ref = tercios(np.concatenate([tramo(X["I5643"], a - 892.17, b - 892.17) for a, b in ((1020, 1045), (1476, 1517))]))
    de = tercios(np.concatenate([tramo(X["G8554"], a - 3.98, b - 3.98) for a, b in ((217.7, 237), (115, 124))]))
    igual = np.clip(np.convolve(np.pad(ref - de, 1, mode="edge"), np.ones(3) / 3, "valid"), -9, 9)
    print("timbre de Ítalo, general -> su micrófono:", dict(zip(C.round().astype(int).tolist(), igual.round(1).tolist())))
    N = len(V); voces = np.zeros(N); turnos = []; todo = []; nivel = {}
    for nombre, t in ((cold, 0.0), (resto, 1357 / FPS)):
        for seg in json.load(open(nombre)):
            s, f = seg["planos"][0]["ini"], seg["planos"][-1]["fin"]; kM, oM, kI, oI, um = A if s < 891 else B
            m, i, dif, lag, conf = segmento(X[kM], X[kI], oM, oI, s, f)
            m = eq(m, VOZ); i = eq(eq(i, VOZ), [(20, igual[0]), *zip(C, igual), (24000, 0)] if kI == "G8554" else [(1, 0), (24000, 0)])
            em, ei = env(m), env(i); n = min(len(em), len(ei), len(dif)); em, ei, dif = em[:n], ei[:n], dif[:n]
            piso = max(-60, np.percentile(em, 5) + 8)
            suena = np.where(dif > um, em > piso, ei > np.percentile(ei, 95) - 24)
            mel = decide(dif, suena, um); q = mel.astype(bool)
            for k, x, v in ((kM, m, suena & q), (kI, i, suena & ~q)): nivel.setdefault(k, []).append(10 ** (env(x)[:n][v] / 10))
            todo.append((t, m, i, q, suena, kM, kI))
            c = [0, *(np.flatnonzero(np.diff(mel)) + 1).tolist(), n]
            for a, b in zip(c, c[1:]): turnos.append((round(t + a / 100, 2), round(t + b / 100, 2), "Mel" if mel[a] else "Ítalo", round(float(np.median(dif[a:b])), 1)))
            print(f"{t:7.2f} episodio {s}-{f} {kM}/{kI} desfase {lag*1000:.1f} ms conf {conf:.0f}"); t += f - s
    # la fuerza de cada micrófono se mide en todo el capítulo: así un «mm» suelto no se sube al nivel de una frase
    nivel = {k: 10 * np.log10(np.concatenate(v).mean()) for k, v in nivel.items()}; print("nivel de voz por micrófono:", {k: round(float(v), 1) for k, v in nivel.items()})
    for t, m, i, q, suena, kM, kI in todo:
        m, i = nivela(m, suena & q, nivel[kM]), desesea(nivela(i, suena & ~q, nivel[kI]))
        w = np.interp(np.arange(len(m)) / (SR / 100), np.arange(len(q)) + .5, suave(q.astype(float), 6))   # cruce de 60 ms
        y = m * np.sqrt(w) + i * np.sqrt(1 - w); k = SR // 50; r = np.linspace(0, 1, k); y[:k] *= r; y[-k:] *= r[::-1]
        p = int(round(t * SR)); z = min(len(y), N - p); voces[p:p + z] += y[:z]
    json.dump(turnos, open(out.replace(".wav", "_turnos.json"), "w"), ensure_ascii=False)
    for x in turnos: print("  ", *x)
    e = suave(env(X["M0009"]), 200); j = int(np.argmin(e[100:-100])) + 100; sala = X["M0009"][(j - 95) * SR // 100:(j + 95) * SR // 100]
    # cada zona de voz queda con la misma sonoridad que en la v6; el intro y el cierre son los de la v6 sin tocar
    E = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v6, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    # ffmpeg pasa dos canales iguales a mono con +3 dB: V está en esa escala, por eso la voz se divide por raíz de 2 al volver a estéreo
    final = E.astype(np.float64)   # estéreo: el intro y el cierre lo son; la voz va al centro
    for a, b in ((0.0, COLD), (1357 / FPS, FIN)):
        i0, i1 = int(round(a * SR)), int(round(b * SR)); x = voces[i0:i1]
        g = lufs(V[i0:i1]) - lufs(x)
        for _ in range(3): y = limita(x * 10 ** (g / 20)); g += lufs(V[i0:i1]) - lufs(y)
        y = y + aire(sala, len(y))
        k = SR * 6 // 100; r = np.ones(len(x)); r[-k:] = np.linspace(1, 0, k)
        final[i0:i1] = (y * r)[:, None] / np.sqrt(2) + (E[i0:i1] * (1 - r)[:, None] if b == FIN else 0)
        print(f"zona {a:.2f}-{b:.2f}: v6 {lufs(V[i0:i1]):.1f} LUFS, nueva {lufs(final[i0:i1].mean(1) * np.sqrt(2)):.1f}, ganancia {g:.1f} dB")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", out], input=final.astype(np.float32).tobytes(), check=True)

if __name__ == "__main__":
    main()
