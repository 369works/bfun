#!/usr/bin/env python3
"""Capítulo v5 (guion de entrevista, ver GUION). Antes, v4: UN hilo conductor (presentación → la iglesia y la sombra → la pregunta por la muerte → el bufo → la experiencia: liberación y amor → Dios en la luz y en la sombra → renuncio → precaución → cierre: saber respirar). Aire de 0,45 s tras la última palabra de cada tramo; golpe solo en emoción (máx. 1 cada 12 s); zoom lento en frases largas.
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
# ── Guion v5 (16 dic, Santi): el capítulo es una ENTREVISTA. Se arma como un capítulo de 10 min con la arquitectura del manual
# (cold open → firma → contextualización → desarrollo → clímax y cierre) y el demo corta en el minuto 4 en un cierre natural.
# Cada tema lo abre una pregunta o un puente de Mel; cada pieza es una frase completa (compuerta: motor/hilo.py).
import unicodedata
def _n(x): return re.sub(r"[¿?¡!.,;:…\"«»]", "", x.lower()).strip()
TOK = [_n(w[3]) for w in W]
def P(t, a, b, ok="", ini=None, fin=None):
    """Pieza por texto: desde la frase «a» (cerca de t) hasta el final de la frase «b». ok = avisos de hilo.py aceptados a mano."""
    A, B = [_n(x) for x in a.split()], [_n(x) for x in b.split()]
    cand = [i for i in range(len(W)) if abs(W[i][0] - t) < 30 and TOK[i:i + len(A)] == A]
    if not cand: raise SystemExit(f"no encuentro «{a}» cerca de {t}")
    i = min(cand, key=lambda k: abs(W[k][0] - t))
    for j in range(i + len(A) - len(B), min(i + 400, len(W))):
        if j >= i and TOK[j:j + len(B)] == B:
            r = (ini if ini is not None else round(W[i][0] - 0.08, 2), round(W[j + len(B) - 1][1], 2)); OK[r] = ok
            if fin is not None: FIN_FIJO[r[1]] = fin   # fin medido en el audio propio de la cámara (el master no lo oye)
            return r   # ini: inicio medido en el audio cuando la marca miente
    raise SystemExit(f"no encuentro el final «{b}» después de «{a}»")
OK = {}; FIN_FIJO = {}
GUION = [  # (bloque, demo?, piezas)
 ("cold open", True, [P(2102, "tú crees que la medicina del bufo", "después de la muerte"), P(2110, "por supuesto", "por supuesto", fin=2111.22),
                      P(1483, "en ese momento sentí que la muerte", "estado total de liberación", "H1H2H3")]),
 ("contexto: el espacio y el invitado", True, [P(10, "bienvenidos a todos a este espacio de luz y sombra", "un poquito de lo trascendental", "H2"),
                      P(100, "tu historia me parece muy linda", "camino tan profundo de la espiritualidad", "H1"),
                      P(114, "bueno pues es algo que me ha acompañado", "desde hace 50 años")]),
 ("contexto: la meditación y la iglesia", True, [P(205, "me acuerdo mucho que al mismo tiempo", "condena no del pecado", "H1H3"),
                      P(237, "el pecado la oscuridad la sombra", "sin la oscuridad")]),
 ("contexto: la doctrina y el cuerpo", False, [P(300, "en la doctrina religiosa católica", "empezar a profundizar", "H3")]),
 # Santi 16 dic 04:45Z: después del min 2 se cortaba la intención de Ítalo. Cada respuesta va entera, de su arranque a su cierre.
 ("contexto: la búsqueda y la ayahuasca", False, [P(324, "entonces empecé a explorar muchas cosas", "como dicen ellos no", "H1H3"),
                      P(894, "entonces ayahuasca 18 años", "envolviendo en este camino", "H1H2H3H5")]),
 ("desarrollo: el actor", False, [P(908, "después al mismo tiempo", "no podía expresarlo", "H1H2")]),
 ("desarrollo: la pregunta por la muerte", True, [P(975, "entonces empecé a explorar por ahí", "oportunidad a esta medicina", "H1H2H3H5")]),
 ("desarrollo: la experiencia con el bufo", True, [P(1459, "ok o sea tu acercamiento", "más allá de este cuerpo físico"),
                      P(1469, "exactamente", "exactamente"), P(1470, "nos puedes compartir esa respuesta", "esa medicina"),
                      P(1475, "claro bueno pues voy a tener que aclarar", "lo mismo con eso"),
                      P(1561, "eras tú", "así es")]),
 # ── de aquí en adelante, el capítulo de 10 min (fuera del demo de 4 min). Hilo: volver al cuerpo → luz y sombra son lo mismo
 # → el cuerpo, el placer y Dios → la sombra sin juicio → renuncio → la precaución → clímax: la guerra interna → cierre: respirar.
 ("desarrollo: volver al cuerpo", False, [P(1575, "y si esta es una llave", "regalo", "H2"),
                      P(1608, "el proceso duró unos 15 a 20 minutos", "al cuerpo de it", "H2")]),
 ("desarrollo: luz y sombra son lo mismo", False, [P(1622, "ahora pregunto yo si estabas en esa luz", "estas dos dualidades", "H2"),
                      P(1650, "pues yo siento que al ser humano le encanta separar", "todo hace parte de lo mismo", "H1"),
                      P(1725, "entonces para mí el cuerpo y lo mundano", "en el miedo", "H2H3H5")]),
 ("desarrollo: el cuerpo, el placer y dios", False, [P(1755, "cómo ves tú eso si el sexo hace parte", "de nuestra humanidad", "H1H3"),
                      P(1880, "siempre he dicho que la presencia divina", "estar presente", "H1H3")]),
 ("desarrollo: la sombra sin juicio", False, [P(1931, "wow es muy profundo", "en este plano terrenal"),
                      P(1944, "antes que nada es sin juicio", "nos han condicionado", "H1H2")]),
 ("desarrollo: renuncio", False, [P(2414, "cómo pasa ítalo de ser modelo", "medicina tan preciosa", "H2"),
                      P(2427, "pues realmente la primera experiencia", "contra la voluntad de mis padres", "H2H5"),
                      P(2462, "entonces el poder ver las transformaciones", "cumpliendo con tu misión de alguna manera", "H5")]),
 ("desarrollo: precaución", False, [P(2636, "bueno y ahora que tú eres facilitador", "lista para recibir el bufo y no", "H2"),
                      P(2655, "algunos factores que impiden", "hay que tener precaución", "H1"),
                      P(2699, "pero precauciones que", "experiencia tan profunda", "H5"),
                      P(2708, "si tienen problemas de corazón es mejor no arriesgarse", "yo no corro riesgos", "H1H2")]),
 ("clímax: la guerra interna", False, [P(2225, "cuáles son esos caminos para uno poder entender", "esa paz que tú dices", "H1H3"),
                      P(2253, "bueno antes que nada hay que saber que nos están manipulando", "todo lo que estamos cultivando adentro se muestra afuera")]),
 ("cierre: saber respirar", False, [P(2958, "respira respira para mí ha sido mi ancla", "mi norte", "H2H3"),
                      P(3006, "la respiración es el anclar la meditación", "saber respirar", "H1"), P(3020, "así es", "así es", "H2")]),
]
DEMO = os.environ.get("CAPITULO", "demo") == "demo"
SOBRIO = os.environ.get("ESTILO", "sobrio") == "sobrio"   # «viral» = cortes rápidos y zoom (solo nuggets/shorts)
COLD = [GUION[0][2]]
RESTO = [b for _, d, b in GUION[1:] if d or not DEMO]
EMO = re.compile(r"muerte|liberaci|incondicional|eras tú|tú eras|renuncio|condena|guerra|sexual|obsesionado|precauci|gran medicina", re.I)
POOL = json.load(open("pool.json"))
def cutaway(d):
    for c in POOL:
        if c[1] - c[0] >= d + 0.5:
            s = c[0] + 0.3; c[0] = s + d + 0.5; return s
    raise SystemExit("sin planos de escucha")
def quien(w): return w[2] or "Mel"
def palabras(a, b): return [w for w in W if w[0] >= a - 0.01 and w[0] < b - 0.05 and w[1] <= b + 0.6 and not (w[3].strip(',.').isdigit() and len(w[3].strip(',.')) == 1)]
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
    global ULT_GOLPE, ULT_EMPUJE; ULT_GOLPE = ULT_EMPUJE = -99
    edl = []
    for rangos in bloques:
        pl = []
        for ti, t in enumerate(turnos(rangos)):
            habla = quien(t[0]); J = juego(t[0][0]); zona3 = J is not None; fuerte_prev = False; ya_reacciono = False
            fr = frases(t)
            if SOBRIO:   # formato largo (Santi 16 dic): entrevista sobria, quien habla en su cámara, sin zoom ni cortes rápidos
                yo = ({"Mel": J[0], "Italo": J[1]}[habla] if zona3 else "M9"); en_cam, t_cam, empuje, reac_pend = None, None, False, False
                for k, f in enumerate(fr):
                    i = f[0][0] - 0.06; sig = fr[k + 1][0][0] if k + 1 < len(fr) else None
                    fin = (sig - 0.06) if (sig is not None and 0 <= sig - f[-1][1] < 2) else f[-1][1] + 0.2
                    if en_cam is None: cam = J[2] if (zona3 and ti == 0 and len(rangos) > 1 and bloques is not COLD) else yo   # abre el tema en el plano de los dos
                    elif en_cam == J[2] if zona3 else False: cam = yo if i - t_cam >= 5 else en_cam   # del general a quien habla tras ≥5 s
                    elif zona3 and i - t_cam >= 16 and fin - i >= 4: cam = J[2]                      # turno largo: respiro en el general cada ≥16 s
                    else: cam = en_cam
                    if cam != en_cam: en_cam, t_cam, empuje = cam, i, False
                    # Santi 16 dic: zoom SOLO en los momentos emocionantes o emocionales que valgan la pena: acercamiento lento
                    # (100→108 %) sobre quien habla, que sigue hasta que cambia la cámara (nunca vuelve de golpe al abierto).
                    txt = " ".join(w[3] for w in f)
                    if reac_pend and zona3 and fin - i >= 1.5:   # tras la frase impactante: la cara de quien escucha, en sincronía
                        otro = J[1] if habla == "Mel" else J[0]; corte = min(fin, i + 3.5); reac_pend = False
                        p = plano(otro, i, corte, zoom="push-in"); p["turno"] = ti; pl.append(p)
                        if fin - corte < 0.8: p["fin"] = round(fin, 2); p["src_fin"] = round(p["src_ini"] + fin - i, 3); en_cam = otro; continue
                        i = corte; cam = yo; en_cam, t_cam, empuje = yo, i, False
                    if not empuje and cam == yo and EMO.search(txt) and fin - i >= 3 and i - ULT_EMPUJE >= 40:
                        empuje = True; ULT_EMPUJE = i; reac_pend = True
                    p = plano(cam, i, fin, zoom="push-in" if empuje else None); p["turno"] = ti; pl.append(p)
                continue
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
GEN = {"M": "G", "I": "G", "M9": "G2", "I2": "G2"}
def sin_salto(e):
    """Formato sobrio: dos planos seguidos de la misma cámara con un salto en el tiempo serían un jump cut. En vez de un zoom,
    el plano nuevo abre en el general (los dos en cuadro, en tiempo real) hasta 4 s y luego vuelve a quien habla."""
    ps = [p for sg in e for p in sg["planos"]]; n = 0
    for sg in e:
        pl = sg["planos"]; k = 0
        while k < len(pl):
            b = pl[k]; idx = ps.index(b); a = ps[idx - 1] if idx else None
            salto = a is not None and (b["ini"] - a["fin"] > 2.5 or b["ini"] < a["fin"] - 0.05)   # salto en el episodio, no una pausa
            if salto and a["cam"] == b["cam"] and GEN.get(b["cam"]) in ID:
                d = b["fin"] - b["ini"]; g = GEN[b["cam"]]; corte = b["ini"] + (d if d < 3 else min(4.0, d / 2))
                q = plano(g, b["ini"], corte); pl.insert(k, q)
                if corte < b["fin"] - 0.01:
                    b["src_ini"] = round(b["src_ini"] + corte - b["ini"], 3); b["ini"] = round(corte, 2)
                else: pl.pop(k + 1)
                n += 1; ps = [p for sg2 in e for p in sg2["planos"]]
            k += 1
    return n
for nom, bl in [("cold", COLD), ("resto", RESTO)]:
    e = armar(bl)
    if SOBRIO: print(nom, "saltos al general:", sin_salto(e))
    for sg in e:
        for p in sg["planos"]: p.pop("turno", None)
        a0, b0 = sg["planos"][0]["ini"], sg["planos"][-1]["fin"]
        ok = "".join(v for (x, y), v in OK.items() if x < b0 and y > a0)
        if ok: sg["hilo_ok"] = sorted(set(re.findall(r"H\d", ok)))
        for y, v in FIN_FIJO.items():
            if a0 < y <= b0 + 0.6: sg["fin_fijo"] = v
    json.dump(e, open(f"edl_{nom}.json", "w"), ensure_ascii=False, indent=1)
    ps = [p for s in e for p in s["planos"]]
    print(nom, f"{sum(p['fin']-p['ini'] for p in ps):.1f} s", len(ps), "planos", dict(Counter(p["cam"] for p in ps)), dict(Counter(p.get("zoom") for p in ps)))
