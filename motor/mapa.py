#!/usr/bin/env python3
"""mapa.py — texto compacto del episodio para que Claude lea la narrativa y la emoción de una vez.

Uso: python3 mapa.py --tr tr_voces.json --prosodia prosodia.json [--offset S] --out mapa.txt
       (repetir --tr/--prosodia/--offset por archivo; offset = segundo del reloj común donde empieza)

Cada línea: [mm:ss] Quién: texto   con marcas en línea:
  ⟨pausa 2.4s⟩ silencio largo · ⟨↑voz⟩ agitación ≥1,5 (volumen/tono/velocidad sobre lo normal de esa persona)
  ⟨lento⟩ habla mucho más despacio que lo normal (reflexión) · ⟨risa?⟩ palabra «jaja» o similar de Whisper
"""
import argparse, json
ap = argparse.ArgumentParser(); ap.add_argument("--tr", action="append", required=True)
ap.add_argument("--prosodia", action="append", default=[]); ap.add_argument("--offset", action="append", type=float, default=[])
ap.add_argument("--out", required=True); a = ap.parse_args()
lineas = []
for i, trp in enumerate(a.tr):
    off = a.offset[i] if i < len(a.offset) else 0
    d = json.load(open(trp)); pr = json.load(open(a.prosodia[i])) if i < len(a.prosodia) else {"serie": [], "pausas": []}
    ag = {s["t"]: s for s in pr["serie"]}
    pausas = {round(p["t"], 1): p["dur"] for p in pr["pausas"]}
    for s in d["segmentos"]:
        partes = []
        for w in s["palabras"]:
            t = int(w["ini"]); m = ag.get(t, {})
            txt = w["p"]
            if m.get("agitacion", 0) >= 1.5: txt = "⟨↑voz⟩" + txt
            if m.get("z_vel", 0) <= -1.5: txt = "⟨lento⟩" + txt
            if any(x in w["p"].lower() for x in ("jaja", "jeje", "risa")): txt += "⟨risa?⟩"
            partes.append(txt)
            p = pausas.get(round(w["fin"], 1))
            if p: partes.append(f"⟨pausa {p:.1f}s⟩")
        t = s["ini"] + off
        lineas.append(f"[{int(t // 60):02d}:{int(t % 60):02d}] {s.get('quien') or '?'}: " + " ".join(partes))
open(a.out, "w").write("\n".join(lineas))
print(len(lineas), "líneas ->", a.out)
