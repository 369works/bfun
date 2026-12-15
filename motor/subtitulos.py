#!/usr/bin/env python3
"""subtitulos.py — subtítulos palabra por palabra (.ass) para un corte hecho con render.py.

Uso: python3 subtitulos.py edl.json tr_X_voces.json[:offset] ... --out corte.ass [--formato 9:16|16:9]
     [--max 3] [--clave "pecado,miedo"] [--color FFD400]
- Toma las palabras de las transcripciones (reloj de cada archivo + offset al reloj master) que caen dentro
  de cada segmento del edl y las pasa al reloj del corte (segmentos uno tras otro, como los arma render.py).
- Muestra bloques de hasta --max palabras. Solo las de --clave van en color y un poco más grandes (la guía de
  B FUN pide destacar palabras estratégicas sin animar cada palabra). --activa pinta además la que suena.
- Quemar: ffmpeg -i corte.mp4 -vf "ass=corte.ass" -c:a copy final.mp4
"""
import argparse, json, re

ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("tr", nargs="+")
ap.add_argument("--out", required=True); ap.add_argument("--formato", default="9:16")
ap.add_argument("--max", type=int, default=3); ap.add_argument("--clave", default="")
ap.add_argument("--color", default="FFD400"); ap.add_argument("--activa", action="store_true"); ap.add_argument("--fuente", default="Inter ExtraBold")
ap.add_argument("--estilo", default="contorno", choices=["contorno", "caja"])  # caja: texto blanco sobre recuadro negro, centro de cuadro (referente manosfera)
a = ap.parse_args()
W, H = (1080, 1920) if a.formato == "9:16" else (1920, 1080)
clave = {c.strip().lower() for c in a.clave.split(",") if c.strip()}
rgb = a.color; bgr = rgb[4:6] + rgb[2:4] + rgb[0:2]

palabras = []
for t in a.tr:
    ruta, _, off = t.partition(":"); off = float(off or 0)
    for s in json.load(open(ruta))["segmentos"]:
        for w in s["palabras"]:
            palabras.append((w["ini"] + off, w["fin"] + off, w["p"].strip()))
palabras.sort()

# reloj del corte: cada segmento del edl dura de su primer ini a su último fin
salida, t0 = [], 0.0
for e in json.load(open(a.edl)):
    ini, fin = e["planos"][0]["ini"], e["planos"][-1]["fin"]
    seg = [(max(i, ini) - ini + t0, min(f, fin) - ini + t0, p) for i, f, p in palabras
           if (i + f) / 2 >= ini and (i + f) / 2 <= fin and p]
    salida.append(seg); t0 += fin - ini

def limpio(p): return re.sub(r"[^\wáéíóúüñÁÉÍÓÚÜÑ¿?¡!]", "", p).lower()
def ts(t):
    t = max(t, 0); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

grande = 92 if a.formato == "9:16" else 70
if a.estilo == "caja":
    estilo = f"Style: S,{a.fuente},{64 if a.formato == '9:16' else 52},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,3,12,0,2,60,60,{int(H * (0.40 if a.formato == '9:16' else 0.10))},1"
else:
    estilo = f"Style: S,{a.fuente},{grande},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,5,2,2,60,60,{int(H * (0.30 if a.formato == '9:16' else 0.08))},1"
cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{estilo}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
for seg in salida:
    bloques, b = [], []
    for w in seg:
        if b and (len(b) >= a.max or w[0] - b[-1][1] > 0.35 or re.search(r"[.,?!;:]$", b[-1][2])):
            bloques.append(b); b = []
        b.append(w)
    if b: bloques.append(b)
    for k, b in enumerate(bloques):
        fin_b = b[-1][1]
        if k + 1 < len(bloques) and bloques[k + 1][0][0] - fin_b < 0.35: fin_b = bloques[k + 1][0][0]
        for j, (i, f, _) in enumerate(b):
            fj = b[j + 1][0] if j + 1 < len(b) else fin_b
            txt = []
            for jj, (_, _, p) in enumerate(b):
                p2 = re.sub(r"[,.;:]$", "", p); p2 = p2 if a.estilo == "caja" else p2.upper()  # caja: como se habla, sin mayúsculas sostenidas
                es_clave = limpio(p) in clave
                if (a.activa and jj == j) or es_clave:
                    tam = f"\\fs{int(grande * 1.12)}" if es_clave and a.estilo != "caja" else ""
                    txt.append(f"{{\\c&H{bgr}&{tam}}}{p2}{{\\r}}")
                else:
                    txt.append(p2)
            ev.append(f"Dialogue: 0,{ts(i)},{ts(fj)},S,,0,0,0,,{' '.join(txt)}")
open(a.out, "w").write(cab + "\n".join(ev) + "\n")
print(f"{len(ev)} eventos -> {a.out}")
