#!/usr/bin/env python3
"""Pule las EDL antes de renderizar: (1) planos seguidos dentro de cada segmento (sin huecos: render.py arma el audio del
segmento completo y un hueco desfasa la imagen); (2) nunca dos planos seguidos de la misma cámara con el mismo tamaño final."""
import json, sys
def tam(p, f169):
    z = p.get("zoom")
    if z in ("golpe",): return "cara" if f169 else "punch"
    if z in ("cara-in",): return "cara"
    if z in ("push-in",): return "abierto"   # el lento arranca en plano abierto
    return z or "abierto"
for f in sys.argv[1:]:
    d = json.load(open(f)); f169 = any(k in f for k in ("cold", "resto")); huecos = cambios = 0
    for s in d:
        pl = s["planos"]
        for a, b in zip(pl, pl[1:]):
            g = b["ini"] - a["fin"]
            if abs(g) > 0.001:
                a["fin"] = b["ini"]; a["src_fin"] = round(a["src_ini"] + a["fin"] - a["ini"], 3); huecos += 1
    for s in d:                                                                    # mismo plano continuo con el mismo zoom lento: uno solo
        pl, k = s["planos"], 1                                                     # (si no, el acercamiento vuelve a empezar: salto hacia atrás)
        while k < len(pl):
            a, b = pl[k - 1], pl[k]
            seguido = abs(a["fin"] - b["ini"]) < 0.01 and abs(a["src_fin"] - b["src_ini"]) < 0.01 and a["cam"] == b["cam"]
            if seguido and a.get("zoom") == b.get("zoom") and a.get("zoom") in ("push-in", None):
                a["fin"] = b["fin"]; a["src_fin"] = b["src_fin"]; pl.pop(k); cambios += 1; continue
            if seguido and a.get("zoom") == "push-in" and b.get("zoom") == "golpe": a.pop("zoom"); cambios += 1   # el golpe arranca abierto
            k += 1
    ps = [p for s in d for p in s["planos"]]
    for a, b in zip(ps, ps[1:]):
        seguido = abs(a["fin"] - b["ini"]) < 0.01 and abs(a["src_fin"] - b["src_ini"]) < 0.01
        if b.get("zoom") == "golpe" and a["cam"] == b["cam"] and tam(a, f169) == "abierto" and not seguido:
            b["zoom"] = "cara" if f169 else "punch"; cambios += 1; continue   # golpe empieza abierto: tras otro abierto de la misma cámara sería un salto
        if seguido: continue                                                     # mismo plano continuo (el zoom ocurre dentro): no es corte
        if a["cam"] == b["cam"] and tam(a, f169) == tam(b, f169) and b["cam"] != "G":
            if tam(b, f169) == "abierto": b["zoom"] = "punch"
            else: b.pop("zoom", None)
            cambios += 1
    json.dump(d, open(f, "w"), ensure_ascii=False, indent=1)
    print(f, "huecos cerrados", huecos, "tamaños cambiados", cambios)
