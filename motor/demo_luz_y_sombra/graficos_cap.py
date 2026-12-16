#!/usr/bin/env python3
"""graficos_cap.py — pone las gráficas explicativas en el capítulo (Santi 16 dic: con discreción, 1 o 2 momentos que valgan la pena).

Para cada gráfica elegida: (1) en su ventana deja en la EDL solo la cámara de quien explica, sin zoom (el tablero acompaña
a una cara quieta); (2) escribe capas/graficos_resto.json con la ventana en el tiempo del capítulo, el formato y la capa, para
que capas.py centre los subtítulos en la mitad libre y quite los rótulos que la gráfica ya dice, y capitulo_mac.sh la superponga.
Uso: python3 graficos_cap.py edl_resto.json split_muerte lista_morir
"""
import json, sys
OFF = {"I": (1.07, None), "G": (3.98, None), "M": (0.0, None), "M9": (891.0, None), "I2": (892.17, "IMG_5643"), "G2": (893.05, "IMG_8556")}
GRAF = {  # nombre: (formato, ini, fin en el reloj del episodio, cámara de quien explica, rótulos de capas.py que ya dice la gráfica)
    "split_muerte": ("split", 1482.50, 1518.20, "I2", ["subjetivo"]),
    "tablero_misa": ("tablero", 211.95, 248.60, "I", []),
    "lista_morir": ("lista", 1017.40, 1046.10, "I2", ["bufo"]),
}
edl_f, elegidas = sys.argv[1], sys.argv[2:]
d = json.load(open(edl_f))
def archivo_de(cam):
    for s in d:
        for p in s["planos"]:
            if p["cam"] == cam: return p["archivo"]
    return OFF[cam][1]
out = []
for nom in elegidas:
    fmt, a, b, cam, quita = GRAF[nom]; hecho = False; t = 0.0
    for s in d:
        s0, s1 = s["planos"][0]["ini"], s["planos"][-1]["fin"]
        if s0 <= a + 0.05 and b <= s1 + 0.6:
            b2 = min(b, s1); nuevos = []
            for p in s["planos"]:
                if p["fin"] <= a or p["ini"] >= b2: nuevos.append(p); continue
                if p["ini"] < a: q = dict(p); q["fin"] = round(a, 2); q["src_fin"] = round(p["src_ini"] + a - p["ini"], 3); nuevos.append(q)
                if p["fin"] > b2: q = dict(p); q["src_ini"] = round(p["src_ini"] + b2 - p["ini"], 3); q["ini"] = round(b2, 2); nuevos.append(q)
            off = OFF[cam][0]; g = {"cam": cam, "archivo": archivo_de(cam), "ini": round(a, 2), "fin": round(b2, 2),
                                    "src_ini": round(a - off, 3), "src_fin": round(b2 - off, 3)}
            nuevos.append(g); nuevos.sort(key=lambda p: p["ini"])
            k = 1   # el mismo plano partido en dos alrededor de la ventana vuelve a ser uno solo si es la misma cámara seguida
            while k < len(nuevos):
                x, y = nuevos[k - 1], nuevos[k]
                if x["cam"] == y["cam"] and abs(x["fin"] - y["ini"]) < 0.01 and abs(x["src_fin"] - y["src_ini"]) < 0.02 and not x.get("zoom") and not y.get("zoom"):
                    x["fin"], x["src_fin"] = y["fin"], y["src_fin"]; nuevos.pop(k)
                else: k += 1
            s["planos"] = nuevos
            ini_cap = t + (a - s0); out.append({"nombre": nom, "formato": fmt, "ini": round(ini_cap, 3), "fin": round(ini_cap + b2 - a, 3),
                                                "capa": f"graf_{nom}.mov", "quita_rotulos": quita}); hecho = True
        t += s["planos"][-1]["fin"] - s["planos"][0]["ini"]
    if not hecho: raise SystemExit(f"{nom}: su ventana {a}–{b} no cae entera dentro de un segmento de la EDL")
json.dump(d, open(edl_f, "w"), ensure_ascii=False, indent=1)
json.dump(out, open(edl_f.replace("edl_resto.json", "capas/graficos_resto.json"), "w"), ensure_ascii=False, indent=1)
for g in out: print(g)
