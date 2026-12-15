#!/usr/bin/env python3
"""Capítulo v3: cortes por CONVERSACIÓN (no por tiempo). Cámara fija, sin zoom animado.
Reglas: cada turno abre en quien habla; dentro de un turno solo se corta al final de una frase;
tras una frase fuerte (palabra clave) la siguiente frase va en la reacción de quien escucha (toma sincrónica);
en frases fuertes el que habla pasa a primer plano (corte seco). Inicio de cada intercambio en plano abierto de los dos."""
import json, re
from collections import Counter
W = json.load(open('../demo/palabras_master.json'))
ID = {"I": ("http://127.0.0.1:8765/1lxFu3dabfyxWvTyufBKZoE7EX_C_rS2t", 1.07), "G": ("http://127.0.0.1:8765/110mTARhv4Xi7CBDjpDudFpfCQ4CoOGnU", 3.98),
      "M": ("http://127.0.0.1:8765/1tf-GUpnOVBAmnZZDzUgRRlXYqIPZZcEU", 0.0), "M9": ("http://127.0.0.1:8765/15b7CvDov5ntocFTzxRquxgnPy1FMBw3n", 891.0)}
CLAVE = re.compile(r"muerte|muerto|condena|pecado|juicio|bufo|liberaci|dios|divina|guerra|sexual|renuncio|mierda|psic|brote|choque|incondicional|oscuridad|sombra|obsesionado|eras tú|tú eras", re.I)
COLD = [[(987.4, 996.0)], [(1470.2, 1475.0), (1482.8, 1488.5)]]
RESTO = [[(7.0, 12.6), (36.6, 40.4), (47.2, 55.8), (68.6, 76.1), (97.1, 114.4), (114.7, 124.4)],     # presentación
         [(216, 237.6), (237.8, 250.6)],                                                            # misa → oscuridad
         [(1036.9, 1046.8)],                                                                        # bufo
         [(1459.3, 1469.0), (1469.7, 1470.2), (1470.3, 1475.0), (1482.8, 1493.9), (1538.4, 1575.1)],  # clímax con ida y vuelta
         [(1884, 1902.5)],                                                                          # Dios y la sombra
         [(2414.9, 2427.0), (2427.9, 2459.5), (2487.9, 2496.5)],                                    # renuncio
         [(2636.1, 2646.3), (2656.8, 2690.2)]]                                                      # contraindicaciones
POOL = json.load(open("pool.json"))
def cutaway(d):
    for c in POOL:
        if c[1] - c[0] >= d + 0.5:
            s = c[0] + 0.3; c[0] = s + d + 0.5; return s
    raise SystemExit("sin planos de escucha")
def quien(w): return w[2] or "Mel"
def palabras(a, b): return [w for w in W if w[0] >= a - 0.15 and w[0] < b - 0.05 and w[1] <= b + 0.6 and not w[3].strip(',.').isdigit()]
def turnos(rangos):
    ws = [w for a, b in rangos for w in palabras(a, b)]; out = []
    for w in ws:
        if out and quien(out[-1][-1]) == quien(w) and w[0] - out[-1][-1][1] < 1.2: out[-1].append(w)
        else: out.append([w])
    return out
def frases(t):
    out = [[t[0]]]
    for w in t[1:]:
        prev = out[-1][-1]; d = w[1] - out[-1][0][0]
        if re.search(r"[.?!]$", prev[3]) or (prev[3].endswith(",") and d > 6) or (d > 9) or (w[0] - prev[1] > 0.7 and d > 4): out.append([w])
        else: out[-1].append(w)
    return out
def plano(cam, ini, fin, src=None, zoom=None):
    f, off = ID[cam]; s = src if src is not None else ini - off
    d = {"cam": cam, "archivo": f, "ini": round(ini, 2), "fin": round(fin, 2), "src_ini": round(s, 3), "src_fin": round(s + fin - ini, 3)}
    if zoom: d["zoom"] = zoom
    return d
def armar(bloques):
    edl = []
    for rangos in bloques:
        pl = []
        for ti, t in enumerate(turnos(rangos)):
            habla = quien(t[0]); zona3 = t[0][0] < 622; fuerte_prev = False; ya_reacciono = False
            fr = frases(t)
            for k, f in enumerate(fr):
                i = f[0][0] - 0.06; fin = (fr[k + 1][0][0] - 0.06) if k + 1 < len(fr) else f[-1][1] + 0.2
                txt = " ".join(w[3] for w in f); fuerte = bool(CLAVE.search(txt))
                le_habla = bool(re.search(r"\b(tú|tu|te|ti|contigo|ítalo)\b", txt.lower())) and k > 0   # se dirige al otro: su reacción
                reaccion = (fuerte_prev or le_habla) and not ya_reacciono
                if zona3:
                    yo, otro = ("M", "I") if habla == "Mel" else ("I", "M")
                    if ti == 0 and k == 0 and len(rangos) > 1: cam, z, src = "G", None, None            # abre el intercambio: los dos
                    elif reaccion and fin - i <= 5: cam, z, src = otro, "punch", None                # reacción sincrónica
                    else: cam, z, src = yo, ("golpe" if fuerte else ("punch" if k % 2 else None)), None
                else:
                    if habla == "Mel": cam, z, src = "M9", ("golpe" if fuerte else ("punch" if k % 2 else None)), None
                    elif reaccion and fin - i <= 5: cam, z, src = "M9", "punch", None                  # Mel reacciona (sincrónico)
                    else:
                        cam = "G" if (k % 3 == 2) else "I"
                        z = "cara" if cam == "G" else "golpe" if fuerte else ("punch" if k % 2 else None)
                        src = cutaway(fin - i) - ID[cam][1]
                es_reac = (zona3 and cam != {"Mel": "M", "Italo": "I"}.get(habla) and cam != "G") or (not zona3 and habla != "Mel" and cam == "M9")
                p = plano(cam, i, fin, src, z); p["turno"] = ti; pl.append(p)
                ya_reacciono = es_reac          # tras una reacción se vuelve siempre a quien habla
                fuerte_prev = fuerte and not es_reac
        k = 0
        while len(pl) > 1 and k < len(pl):                     # fundir planos de menos de 1,2 s con el anterior de la misma toma
            lim = 0.6 if pl[k]["turno"] != pl[k - 1]["turno"] else 1.2   # un turno corto («Eras tú», «Así es») se respeta
            if k > 0 and pl[k]["fin"] - pl[k]["ini"] < lim:
                p = pl[k - 1]; p["fin"] = pl[k]["fin"]; p["src_fin"] = round(p["src_ini"] + p["fin"] - p["ini"], 3); pl.pop(k); continue
            k += 1
        # cortes en el audio: cada rango es un segmento (render.py corta el audio por segmento)
        for a, b in rangos:
            seg = [p for p in pl if p["ini"] >= a - 0.3 and p["ini"] < b]
            if seg:
                seg[-1]["fin"] = min(seg[-1]["fin"], b + 0.25); seg[-1]["src_fin"] = round(seg[-1]["src_ini"] + seg[-1]["fin"] - seg[-1]["ini"], 3)
                edl.append({"planos": seg})
    return edl
for nom, bl in [("cold", COLD), ("resto", RESTO)]:
    e = armar(bl)
    for sg in e:
        for p in sg["planos"]: p.pop("turno", None)
    json.dump(e, open(f"edl_{nom}.json", "w"), ensure_ascii=False, indent=1)
    ps = [p for s in e for p in s["planos"]]
    print(nom, f"{sum(p['fin']-p['ini'] for p in ps):.1f} s", len(ps), "planos", dict(Counter(p["cam"] for p in ps)), dict(Counter(p.get("zoom") for p in ps)))
