#!/usr/bin/env python3
"""diariza.py — quién habla, gratis, aunque solo haya un micrófono (huella de voz ECAPA de SpeechBrain).

Uso:
  python3 diariza.py --tr tr.json --wav audio.wav [--tr tr2.json --wav audio2.wav ...] \
      [--ancla "Italo=ITALO.wav,MEL.wav,1.07" ...] --personas 2 --out-sufijo _voces

1. Corta cada segmento de Whisper en ventanas de ≤3 s y saca su huella de voz (vector de 192 números).
2. Agrupa todas las ventanas de todos los archivos en N personas (k-medias con coseno, 20 arranques).
3. Nombra los grupos con anclas opcionales: «Persona=mic_cerca.wav,mic_ref.wav,offset» toma los tramos
   donde el micrófono cercano a esa persona suena mucho más que el de referencia y asigna ese nombre
   al grupo que más coincide. Sin anclas quedan «Persona A», «Persona B».
4. Pone «quien» en cada palabra y cada segmento y escribe tr<sufijo>.json al lado de cada entrada.
"""
import argparse, json, os, wave
import numpy as np, torch
from speechbrain.inference.speaker import EncoderClassifier

SR = 16000
def leer(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tr", action="append", required=True); ap.add_argument("--wav", action="append", required=True)
    ap.add_argument("--ancla", action="append", default=[]); ap.add_argument("--personas", type=int, default=2)
    ap.add_argument("--out-sufijo", default="_voces")
    ap.add_argument("--modelo", default=os.path.expanduser("~/.cache/bfun/ecapa"))
    a = ap.parse_args()
    enc = EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb", savedir=a.modelo, run_opts={"device": "cpu"})
    items, embs = [], []
    docs = []
    for k, (trp, wp) in enumerate(zip(a.tr, a.wav)):
        d = json.load(open(trp)); x = leer(wp); docs.append(d)
        for si, s in enumerate(d["segmentos"]):
            t = s["ini"]
            while t < s["fin"] - 0.6:
                t1 = min(s["fin"], t + 3.0)
                seg = x[int(t * SR):int(t1 * SR)]
                if len(seg) > SR * 0.6:
                    with torch.no_grad():
                        e = enc.encode_batch(torch.from_numpy(seg).unsqueeze(0)).squeeze().numpy()
                    embs.append(e / (np.linalg.norm(e) + 1e-9)); items.append((k, si, t, t1))
                t = t1
    E = np.array(embs)
    rng = np.random.default_rng(0); mejor = None
    for _ in range(20):
        C = E[rng.choice(len(E), a.personas, replace=False)]
        for _ in range(50):
            lab = np.argmax(E @ C.T, 1)
            C2 = np.array([E[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(a.personas)])
            C2 /= np.linalg.norm(C2, axis=1, keepdims=True)
            if np.allclose(C, C2): break
            C = C2
        score = (E * C[lab]).sum()
        if mejor is None or score > mejor[0]: mejor = (score, lab, C)
    _, lab, C = mejor
    nombres = {j: f"Persona {chr(65 + j)}" for j in range(a.personas)}
    for an in a.ancla:  # Persona=mic_cerca.wav,mic_ref.wav,offset_cerca_respecto_ref
        nom, resto = an.split("=", 1); cerca, ref, off = resto.split(","); off = float(off)
        xc, xr = leer(cerca), leer(ref)
        votos = np.zeros(a.personas)
        for (k, si, t0, t1), l in zip(items, lab):
            if a.wav[k] != ref: continue
            c = xc[int((t0 - off) * SR):int((t1 - off) * SR)]; r = xr[int(t0 * SR):int(t1 * SR)]
            if len(c) < SR // 2 or len(r) < SR // 2: continue
            dif = 20 * np.log10((np.sqrt((c ** 2).mean()) + 1e-7) / (np.sqrt((r ** 2).mean()) + 1e-7))
            if dif > 3: votos[l] += 1
        if votos.sum(): nombres[int(np.argmax(votos))] = nom
        print(nom, "votos por grupo:", votos.tolist())
    por_seg = {}
    for (k, si, t0, t1), l in zip(items, lab): por_seg.setdefault((k, si), []).append((t0, t1, nombres[int(l)]))
    for k, d in enumerate(docs):
        for si, s in enumerate(d["segmentos"]):
            vs = por_seg.get((k, si), [])
            for w in s["palabras"]:
                m = (w["ini"] + w["fin"]) / 2
                w["quien"] = next((n for t0, t1, n in vs if t0 <= m < t1), vs[-1][2] if vs else None)
            qs = [w["quien"] for w in s["palabras"] if w.get("quien")]
            s["quien"] = max(set(qs), key=qs.count) if qs else None
        out = a.tr[k].replace(".json", a.out_sufijo + ".json")
        json.dump(d, open(out, "w"), ensure_ascii=False)
        cuenta = {}
        for s in d["segmentos"]: cuenta[s["quien"]] = cuenta.get(s["quien"], 0) + s["fin"] - s["ini"]
        print(out, {q: round(v / 60, 1) for q, v in cuenta.items()}, "min")

if __name__ == "__main__":
    main()
