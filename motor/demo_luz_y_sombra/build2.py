#!/usr/bin/env python3
"""Capítulo v2: presentación completa, inicio pregunta-respuesta, sin acercamientos lentos, Mel (0009) solo en momentos puntuales."""
import json, re
W = json.load(open('../demo/palabras_master.json'))
ID = {"I": ("http://127.0.0.1:8765/1lxFu3dabfyxWvTyufBKZoE7EX_C_rS2t", 1.07), "G": ("http://127.0.0.1:8765/110mTARhv4Xi7CBDjpDudFpfCQ4CoOGnU", 3.98),
      "M": ("http://127.0.0.1:8765/1tf-GUpnOVBAmnZZDzUgRRlXYqIPZZcEU", 0.0), "M9": ("http://127.0.0.1:8765/15b7CvDov5ntocFTzxRquxgnPy1FMBw3n", 891.0)}
CLAVE = re.compile(r"muerte|muerto|condena|pecado|juicio|bufo|liberaci|dios|divina|guerra|sexual|renuncio|mierda|psic|brote|choque|incondicional|oscuridad|sombra|obsesionado|medicina", re.I)
COLD = [(987.4, 996.0), (1470.2, 1475.0), (1482.8, 1488.5)]
RESTO = [(7.0, 12.6), (36.6, 40.4), (47.2, 55.8), (68.6, 76.1), (97.1, 114.4), (114.7, 124.4),
         (216, 237.6), (249.5, 253.9), (996, 1000.4), (1036.9, 1046.8), (1470, 1474.8), (1482, 1518.5), (1532, 1565.5),
         (1884, 1902.5), (2427, 2459.5), (2487, 2496.5), (2664, 2690.2), (2581, 2587.5), (2592, 2600.5)]
# planos de Italo escuchando (cámara ITALO, zona de 3 cámaras, habla solo Mel), sin repetir lo que sale en la presentación
POOL = json.load(open("pool.json"))  # huecos sin voz de Italo en 0–622 s, sin lo que ya sale en la presentación
def cutaway(d):
    for c in POOL:
        if c[1] - c[0] >= d + 0.5:
            s = c[0] + 0.3; c[0] = s + d + 0.5; return s
    raise SystemExit("sin planos de escucha")
def palabras(a, b): return [w for w in W if w[0] >= a - 0.15 and w[0] < b - 0.05 and w[1] <= b + 0.6 and not w[3].strip(',.').isdigit()]
def subsegs(a, b):
    ws = palabras(a, b); out = []; cur = [ws[0]]
    for w in ws[1:]:
        if w[0] - cur[-1][1] > 1.0 and cur[-1][1] - cur[0][0] >= 1.5: out.append(cur); cur = [w]
        else: cur.append(w)
    return out + [cur]
def cortes(ws, maxd):
    t = []; ini = ws[0][0] - 0.05
    for i in range(1, len(ws)):
        if ws[i][0] - ini >= maxd: t.append((ini, ws[i][0])); ini = ws[i][0]
    return t + [(ini, ws[-1][1] + 0.25)]
def plano(cam, ini, fin, src=None, zoom=None):
    f, off = ID[cam]; s = (src if src is not None else ini - off)
    d = {"cam": cam, "archivo": f, "ini": round(ini, 2), "fin": round(fin, 2), "src_ini": round(s, 3), "src_fin": round(s + fin - ini, 3)}
    if zoom: d["zoom"] = zoom
    return d
def armar(piezas):
    edl = []
    for a, b in piezas:
        for ws in subsegs(a, b):
            quien = max(set(w[2] for w in ws), key=lambda q: sum(1 for w in ws if w[2] == q))
            pl = []; reaccion = False; prev = {}
            for j, (i, f) in enumerate(cortes(ws, 3.8)):
                txt = ' '.join(w[3] for w in palabras(i, f)); clave = bool(CLAVE.search(txt))
                if a < 622:
                    cam = (["M", "G", "M", "I"] if quien == "Mel" else ["I", "G", "I", "M"])[j % 4]
                    src = None
                elif quien == "Mel":
                    cam, src = "M9", None
                elif clave and not reaccion and j > 0:
                    cam, src, reaccion = "M9", None, True        # una reacción de Mel por bloque, en la frase fuerte
                else:                                             # Italo escuchando (voz de Italo encima): ITALO o GENERAL en cara
                    nI = sum(1 for p in pl if p["cam"] in ("I", "G"))
                    cam = "G" if nI % 3 == 2 else "I"
                    src = cutaway(f - i) - ID[cam][1]
                if a >= 891 and cam == "G": z = "cara"               # GENERAL solo cerrado sobre Italo (el abierto muestra a Mel hablando)
                elif clave and cam != "G": z = "cara-in"          # frase polémica: primer plano con acercamiento suave
                elif cam == "G": z = None
                else: z = [None, "punch", "push-in"][j % 3] if f - i >= 3.0 else [None, "punch"][j % 2]
                if z == prev.get(cam) and z is not None and not (a >= 891 and cam == "G"): z = None
                prev[cam] = z
                pl.append(plano(cam, i, f, src=src, zoom=z))
            k = 0
            while len(pl) > 1 and k < len(pl):          # planos de menos de 1,2 s se funden con el anterior
                if pl[k]["fin"] - pl[k]["ini"] < 1.2:
                    if k > 0:
                        p = pl[k - 1]; p["fin"] = pl[k]["fin"]; p["src_fin"] = round(p["src_ini"] + p["fin"] - p["ini"], 3); pl.pop(k); continue
                    n = pl[1]; n["src_ini"] = round(n["src_ini"] - (n["ini"] - pl[0]["ini"]), 3); n["ini"] = pl[0]["ini"]; pl.pop(0); continue
                k += 1
            edl.append({"planos": pl})
    return edl
for nom, pz in [("cold", COLD), ("resto", RESTO)]:
    e = armar(pz); json.dump(e, open(f"edl_{nom}.json", "w"), ensure_ascii=False, indent=1)
    ps = [p for s in e for p in s["planos"]]; from collections import Counter
    print(nom, f"{sum(p['fin']-p['ini'] for p in ps):.1f} s", len(ps), "planos", Counter(p["cam"] for p in ps), Counter(p.get("zoom") for p in ps))
