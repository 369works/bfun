#!/usr/bin/env python3
"""Capítulo v4: UN hilo conductor (presentación → la iglesia y la sombra → la pregunta por la muerte → el bufo → la experiencia: liberación y amor → Dios en la luz y en la sombra → renuncio → precaución → cierre: saber respirar). Aire de 0,45 s tras la última palabra de cada tramo; golpe solo en emoción (máx. 1 cada 12 s); zoom lento en frases largas.
Base v3: cortes por CONVERSACIÓN (no por tiempo). Cámara fija, sin zoom animado.
Reglas: cada turno abre en quien habla; dentro de un turno solo se corta al final de una frase;
tras una frase fuerte (palabra clave) la siguiente frase va en la reacción de quien escucha (toma sincrónica);
en frases fuertes el que habla pasa a primer plano (corte seco). Inicio de cada intercambio en plano abierto de los dos."""
import json, re
from collections import Counter
W = json.load(open('../demo/palabras_master.json'))
ID = {"I": ("http://127.0.0.1:8765/1lxFu3dabfyxWvTyufBKZoE7EX_C_rS2t", 1.07), "G": ("http://127.0.0.1:8765/110mTARhv4Xi7CBDjpDudFpfCQ4CoOGnU", 3.98),
      "M": ("http://127.0.0.1:8765/1tf-GUpnOVBAmnZZDzUgRRlXYqIPZZcEU", 0.0), "M9": ("http://127.0.0.1:8765/15b7CvDov5ntocFTzxRquxgnPy1FMBw3n", 891.0)}
# Toma larga paralela a MEL 0009 (Premiere: ITALO IMG_5643 2197,9 s, GENERAL IMG_8556 2196,6 s), sincronizada en el Mac:
# tiempo_en_archivo = tiempo_en_0009 + X  →  offset en el reloj del episodio = 891 − X
import os
X_I2, X_G2 = float(os.environ.get("X_5643", "nan")), float(os.environ.get("X_8556", "nan"))
if X_I2 == X_I2: ID["I2"] = ("IMG_5643", 891.0 - X_I2)
if X_G2 == X_G2: ID["G2"] = ("IMG_8556", 891.0 - X_G2)
def juego(t):
    """Cámaras con las tres tomas en ese instante: (Mel, Ítalo, general) o None."""
    if t < 622: return ("M", "I", "G")
    if "I2" in ID and "G2" in ID and 891 + 2 < t < 891 + 2190: return ("M9", "I2", "G2")
    return None
CLAVE = re.compile(r"muerte|muerto|condena|pecado|juicio|bufo|liberaci|dios|divina|guerra|sexual|renuncio|mierda|psic|brote|choque|incondicional|oscuridad|sombra|obsesionado|eras tú|tú eras", re.I)
def R(t0, w0, t1, w1):
    """Tramo por palabras: desde la palabra w0 (cerca de t0) hasta el final de w1 (cerca de t1)."""
    def busca(t, txt, k):
        c = [w for w in W if abs(w[k] - t) < 3 and w[3].lower().strip(",.¿?¡!") == txt]
        if not c: raise SystemExit(f"no encuentro «{txt}» cerca de {t}")
        return min(c, key=lambda w: abs(w[k] - t))
    return (round(busca(t0, w0, 0)[0] - 0.08, 2), round(busca(t1, w1, 1)[1], 2))
COLD = [[R(1470.3, "nos", 1475.1, "medicina"), R(1483.5, "en", 1487.9, "liberación")]]
RESTO = [[R(7.07, "hola", 12.5, "sombra"), R(93.0, "hoy", 114.5, "espiritualidad"), R(114.7, "bueno", 124.77, "años")],   # presentación
         [R(212.09, "me", 227.41, "sermón"), R(231.77, "pues", 237.55, "pecado"), R(237.86, "el", 248.55, "oscuridad")],  # la iglesia y la sombra
         [R(979.0, "más", 995.91, "momento"), R(996.79, "quién", 999.5, "nadie"), R(1036.99, "entonces", 1045.91, "medicina")],  # la muerte → el bufo
         [R(1459.29, "ok", 1469.57, "físico"), R(1469.67, "exactamente", 1470.29, "exactamente"), R(1470.29, "nos", 1475.13, "medicina"),
          R(1475.23, "claro", 1487.95, "liberación"), R(1488.61, "cuando", 1494.2, "necesita"), R(1533.0, "pero", 1537.31, "amor"),
          R(1538.45, "amor", 1575.23, "así")],                                                                      # la experiencia
         [R(1884.0, "siempre", 1904.31, "conciencia")],                                                            # Dios en la luz y en la sombra
         [R(2414.89, "cómo", 2426.99, "ahí"), R(2427.95, "pues", 2457.76, "padres")],                              # renuncio
         [R(2636.12, "bueno", 2646.38, "no"), R(2656.82, "algunos", 2672.0, "psiquiátrico"), R(2690.32, "hay", 2696.54, "precaución")],  # precaución
         [R(3006.15, "la", 3013.53, "presente"), R(3014.27, "entonces", 3019.33, "respirar"), R(3020.55, "así", 3021.51, "es")]]  # cierre
EMO = re.compile(r"muerte|liberaci|incondicional|eras tú|tú eras|renuncio|condena|guerra|sexual|obsesionado|precauci|gran medicina", re.I)
POOL = json.load(open("pool.json"))
def cutaway(d):
    for c in POOL:
        if c[1] - c[0] >= d + 0.5:
            s = c[0] + 0.3; c[0] = s + d + 0.5; return s
    raise SystemExit("sin planos de escucha")
def quien(w): return w[2] or "Mel"
def palabras(a, b): return [w for w in W if w[0] >= a - 0.01 and w[0] < b - 0.05 and w[1] <= b + 0.6 and not w[3].strip(',.').isdigit()]
def turnos(rangos):
    ws = [w for a, b in rangos for w in palabras(a, b)]; out = []
    for w in ws:
        if out and quien(out[-1][-1]) == quien(w) and 0 <= w[0] - out[-1][-1][1] < 1.2: out[-1].append(w)   # un salto atrás en el episodio abre turno nuevo
        else: out.append([w])
    return out
def frases(t):
    out = [[t[0]]]
    for w in t[1:]:
        prev = out[-1][-1]; d = w[1] - out[-1][0][0]
        if w[0] < prev[1] - 0.01 or w[0] - prev[1] > 2 or re.search(r"[.?!]$", prev[3]) or (prev[3].endswith(",") and d > 6) or (d > 9) or (w[0] - prev[1] > 0.7 and d > 4): out.append([w])
        else: out[-1].append(w)
    return out
def plano(cam, ini, fin, src=None, zoom=None):
    f, off = ID[cam]; s = src if src is not None else ini - off
    d = {"cam": cam, "archivo": f, "ini": round(ini, 2), "fin": round(fin, 2), "src_ini": round(s, 3), "src_fin": round(s + fin - ini, 3)}
    if zoom: d["zoom"] = zoom
    return d
def zoom_de(fuerte_emo, i, fin, k):
    global ULT_GOLPE
    if fuerte_emo and i - ULT_GOLPE >= 12: ULT_GOLPE = i; return "golpe"
    return "push-in" if (fin - i >= 3.5 and k % 2 == 0) else ("punch" if k % 2 else None)
def armar(bloques):
    global ULT_GOLPE; ULT_GOLPE = -99
    edl = []
    for rangos in bloques:
        pl = []
        for ti, t in enumerate(turnos(rangos)):
            habla = quien(t[0]); J = juego(t[0][0]); zona3 = J is not None; fuerte_prev = False; ya_reacciono = False
            fr = frases(t)
            for k, f in enumerate(fr):
                i = f[0][0] - 0.06; sig = fr[k + 1][0][0] if k + 1 < len(fr) else None
                fin = (sig - 0.06) if (sig is not None and 0 <= sig - f[-1][1] < 2) else f[-1][1] + 0.2
                txt = " ".join(w[3] for w in f); fuerte = bool(CLAVE.search(txt)); emo = bool(EMO.search(txt))
                le_habla = bool(re.search(r"\b(tú|tu|te|ti|contigo|ítalo)\b", txt.lower())) and k > 0   # se dirige al otro: su reacción
                reaccion = (fuerte_prev or le_habla) and not ya_reacciono
                if zona3:
                    yo, otro = (J[0], J[1]) if habla == "Mel" else (J[1], J[0])
                    if ti == 0 and k == 0 and len(rangos) > 1: cam, z, src = J[2], None, None            # abre el intercambio: los dos
                    elif reaccion and fin - i <= 5: cam, z, src = otro, "punch", None                # reacción sincrónica
                    else: cam, z, src = yo, zoom_de(emo, i, fin, k), None
                else:
                    if habla == "Mel": cam, z, src = "M9", zoom_de(emo, i, fin, k), None
                    elif reaccion and fin - i <= 5: cam, z, src = "M9", "punch", None                  # Mel reacciona (sincrónico)
                    else:   # sin cámara de Ítalo en este tramo: Mel escuchando en sincronía (nunca un Ítalo mudo sobre su voz)
                        cam, z, src = "M9", zoom_de(emo, i, fin, k), None
                es_reac = (zona3 and cam != {"Mel": J[0], "Italo": J[1]}.get(habla) and cam != J[2]) or (not zona3 and habla != "Mel" and cam == "M9")
                p = plano(cam, i, fin, src, z); p["turno"] = ti; pl.append(p)
                ya_reacciono = es_reac          # tras una reacción se vuelve siempre a quien habla
                fuerte_prev = fuerte and not es_reac
        k = 0
        while len(pl) > 1 and k < len(pl):                     # fundir planos de menos de 1,2 s con el anterior de la misma toma
            lim = 0.6 if pl[k]["turno"] != pl[k - 1]["turno"] else 1.2   # un turno corto («Eras tú», «Así es») se respeta
            if k > 0 and pl[k]["fin"] - pl[k]["ini"] < lim:
                p = pl[k - 1]; p["fin"] = pl[k]["fin"]; p["src_fin"] = round(p["src_ini"] + p["fin"] - p["ini"], 3); pl.pop(k); continue
            k += 1
        # cortes en el audio: cada rango es un segmento (render.py corta el audio por segmento). Los planos se parten en los
        # bordes de cada rango, así ninguna frase que cruza un corte se pierde. Rangos pegados (< 0,3 s) van juntos.
        rs = []
        for a, b in rangos:
            if rs and -0.6 < a - rs[-1][1] < 0.3: rs[-1][1] = max(rs[-1][1], b)
            else: rs.append([a, b])
        for a, b in rs:
            sig = min([w[0] for w in W if w[0] > b + 0.01] or [b + 1])
            fin_b = round(max(b + 0.15, min(b + 0.45, sig - 0.05)), 2)   # aire tras la última palabra, sin pisar la siguiente
            seg = []; cand = [p for p in pl if p["ini"] < fin_b - 0.05 and p["fin"] > a + 0.05]   # solo los planos de ESTE rango
            for ci, p in enumerate(cand):
                lo = max(p["ini"], a, seg[-1]["fin"] if seg else a); hi = fin_b if ci == len(cand) - 1 else min(p["fin"], fin_b)
                if hi - lo < 0.05 or lo >= fin_b: continue
                q = dict(p); q["ini"] = round(lo, 2); q["fin"] = round(hi, 2)
                q["src_ini"] = round(p["src_ini"] + lo - p["ini"], 3); q["src_fin"] = round(q["src_ini"] + hi - lo, 3); seg.append(q)
            if seg:
                seg[-1]["fin"] = fin_b; seg[-1]["src_fin"] = round(seg[-1]["src_ini"] + fin_b - seg[-1]["ini"], 3)
                while len(seg) > 1 and seg[0]["fin"] - seg[0]["ini"] < 0.6:      # trozo mínimo al inicio: va con el siguiente plano
                    x = seg.pop(0); seg[0]["src_ini"] = round(seg[0]["src_ini"] - (seg[0]["ini"] - x["ini"]), 3); seg[0]["ini"] = x["ini"]
                k = 1
                while k < len(seg):
                    if seg[k]["fin"] - seg[k]["ini"] < 0.6:
                        seg[k - 1]["fin"] = seg[k]["fin"]; seg[k - 1]["src_fin"] = round(seg[k - 1]["src_ini"] + seg[k - 1]["fin"] - seg[k - 1]["ini"], 3); seg.pop(k)
                    else: k += 1
                edl.append({"planos": seg})
    return edl
for nom, bl in [("cold", COLD), ("resto", RESTO)]:
    e = armar(bl)
    for sg in e:
        for p in sg["planos"]: p.pop("turno", None)
    json.dump(e, open(f"edl_{nom}.json", "w"), ensure_ascii=False, indent=1)
    ps = [p for s in e for p in s["planos"]]
    print(nom, f"{sum(p['fin']-p['ini'] for p in ps):.1f} s", len(ps), "planos", dict(Counter(p["cam"] for p in ps)), dict(Counter(p.get("zoom") for p in ps)))
