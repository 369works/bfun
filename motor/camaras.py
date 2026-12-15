#!/usr/bin/env python3
"""camaras.py — elige la cámara de cada instante de un tramo (no solo quien habla).

Uso:
  python3 camaras.py --config camaras.json --transcripcion tr.json --tramos tramos.json --out edl.json

camaras.json:
  {"master_audio": "audio.wav",
   "camaras": {"A": {"archivo": "camA.mp4", "offset": 0.0, "tipo": "cerrado", "persona": "host",   "caras": "caras_A.json"},
               "B": {"archivo": "camB.mp4", "offset": 1.2, "tipo": "cerrado", "persona": "invitado","caras": "caras_B.json"},
               "W": {"archivo": "camW.mp4", "offset": 0.4, "tipo": "general"}}}
tr.json: salida de transcribe.py con "quien" en cada palabra (voces.py o Scribe).
tramos.json: [{"ini": 812.3, "fin": 840.1, "modo": "raw|expanded", "clave": [825.0, 829.4]}]   (reloj común)

Reglas (versión 1, se ajustan con la disección del referente):
  1. Base: primer plano de quien habla.
  2. Si quien escucha tiene un pico de reacción (z>=2) mientras el otro habla, corte a él 0,8–2 s y volver.
  3. Al empezar un tramo o un cambio de tema: plano general, si existe (máx. 2,5 s).
  4. Frase clave (campo "clave"): primer plano con zoom lento (push-in) en el render.
  5. Silencio con valor (>0,8 s sin palabras): se queda en la cara de quien habló último.
  6. Los cortes caen en el hueco entre palabras más cercano (nunca a mitad de palabra).
  7. Plano mínimo 1,2 s; máximo 8 s salvo en modo raw (12 s).
"""
import argparse, json

def cargar_caras(path):
    d = json.load(open(path)); picos = d.get("picos", [])
    return picos

def huecos(palabras):
    """Momentos seguros para cortar: mitad de cada espacio entre palabras."""
    return [(a["fin"] + b["ini"]) / 2 for a, b in zip(palabras, palabras[1:])]

def al_hueco(t, hs):
    return min(hs, key=lambda h: abs(h - t)) if hs else t

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True); ap.add_argument("--transcripcion", required=True)
    ap.add_argument("--tramos", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cfg = json.load(open(a.config)); cams = cfg["camaras"]
    persona_cam = {c.get("persona"): k for k, c in cams.items() if c.get("tipo") == "cerrado"}
    general = next((k for k, c in cams.items() if c.get("tipo") == "general"), None)
    picos = {c.get("persona"): cargar_caras(c["caras"]) for c in cams.values() if c.get("caras")}
    pal = [w for s in json.load(open(a.transcripcion))["segmentos"] for w in s["palabras"]]

    edl = []
    for tr in json.load(open(a.tramos)):
        ini, fin = tr["ini"], tr["fin"]; raw = tr.get("modo", "raw") == "raw"
        ws = [w for w in pal if w["ini"] >= ini - 0.05 and w["fin"] <= fin + 0.05]
        hs = huecos(ws)
        maxp = 12 if raw else 8
        # 1. quien habla por instante (bloques contiguos del mismo hablante)
        bloques = []
        for w in ws:
            q = w.get("quien")
            if bloques and bloques[-1]["quien"] == q: bloques[-1]["fin"] = w["fin"]
            else: bloques.append({"quien": q, "ini": w["ini"], "fin": w["fin"]})
        planos = []
        t = ini
        # 3. arranque en general
        if general and bloques:
            g_fin = al_hueco(min(ini + 2.5, bloques[0]["fin"]), hs)
            if g_fin - ini >= 1.2:
                planos.append({"cam": general, "ini": ini, "fin": g_fin, "por": "arranque"}); t = g_fin
        for i, b in enumerate(bloques):
            b_fin = bloques[i + 1]["ini"] if i + 1 < len(bloques) else fin
            cam = persona_cam.get(b["quien"]) or general
            # 2. reacciones del que escucha dentro del bloque
            otros = [p for q, ps in picos.items() if q != b["quien"] for p in ps
                     if max(t, b["ini"]) + 1.2 < p["t"] < b_fin - 1.2]
            cortes = []
            for p in sorted(otros, key=lambda p: -p["reaccion"]):
                r_ini = al_hueco(p["t"] - 0.4, hs); r_fin = al_hueco(p["t"] + 1.4, hs)
                if r_fin - r_ini < 0.8: r_fin = r_ini + 1.2
                if all(r_fin < c[0] - 1.2 or r_ini > c[1] + 1.2 for c in cortes):
                    cortes.append((r_ini, r_fin, persona_cam.get(next(q for q, ps in picos.items() if p in ps)), p))
            for r_ini, r_fin, rcam, p in sorted(cortes):
                if r_ini - t >= 1.2: planos.append({"cam": cam, "ini": t, "fin": r_ini, "por": "habla"})
                else: r_ini = t
                planos.append({"cam": rcam, "ini": r_ini, "fin": r_fin, "por": f"reacción {p['tipo']} z={p['reaccion']}"})
                t = r_fin
            if b_fin > t: planos.append({"cam": cam, "ini": t, "fin": b_fin, "por": "habla"}); t = b_fin
        # 7. partir planos largos alternando con general; unir los muy cortos
        final = []
        for p in planos:
            if final and (p["fin"] - p["ini"] < 1.2 or p["cam"] == final[-1]["cam"]):
                final[-1]["fin"] = p["fin"]; continue
            final.append(dict(p))
        salida = []
        for p in final:
            while p["fin"] - p["ini"] > maxp and general and p["cam"] != general:
                c = al_hueco(p["ini"] + maxp * 0.7, hs)
                salida.append({**p, "fin": c}); salida.append({"cam": general, "ini": c, "fin": min(c + 2, p["fin"]), "por": "respiro"})
                p = {**p, "ini": min(c + 2, p["fin"])}
            if p["fin"] - p["ini"] > 0.05: salida.append(p)
        # 4. frase clave
        for k0, k1 in [tuple(tr["clave"])] if tr.get("clave") else []:
            for p in salida:
                if p["ini"] <= k0 < p["fin"]: p["zoom"] = "push-in"
        for p in salida:
            c = cams[p["cam"]]; p["archivo"] = c["archivo"]; p["src_ini"] = round(p["ini"] - c.get("offset", 0), 3)
            p["src_fin"] = round(p["fin"] - c.get("offset", 0), 3)
        edl.append({"tramo": tr, "planos": salida})
    json.dump(edl, open(a.out, "w"), indent=1, ensure_ascii=False)
    print(sum(len(e["planos"]) for e in edl), "planos ->", a.out)

if __name__ == "__main__":
    main()
