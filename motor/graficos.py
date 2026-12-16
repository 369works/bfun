#!/usr/bin/env python3
"""graficos.py — gráficas explicativas que acompañan a quien habla (capítulo largo, 16:9).

Santi 16 dic: aprovechar la edición para ayudar a entender lo que dicen: un flujo, una comparación o una lista que se arma
al lado del personaje mientras explica. Cada elemento aparece en la palabra exacta que lo nombra (palabras_master.json),
con fundido corto y sin movimientos bruscos. Sale una capa transparente (qtrle argb, 30 fps) que el Mac superpone.

Tres formatos:
  split   — pantalla partida: quien habla a la izquierda, tablero a la derecha (el Mac recorta la cámara). Para un flujo.
  tablero — tarjeta semitransparente al lado de la cara, sobre el plano completo. Para una comparación.
  lista   — columna que se arma en el lado libre del cuadro y cierra con la respuesta destacada. Para una enumeración.
Uso: python3 graficos.py palabras_master.json salida_dir [nombre ...]
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
NOCHE, CREMA, BLANCO, GRIS = (19, 35, 43), (233, 196, 140), (246, 241, 234), (150, 164, 170)
FD = "/usr/share/fonts/opentype/inter/"
def f(peso, t): return ImageFont.truetype(FD + f"Inter-{peso}.otf", t)
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
PAL = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def t_de(palabra, cerca):
    """Momento (s, reloj del episodio) en que arranca la palabra más cercana a «cerca»."""
    c = [w for w in PAL if w[3].lower().strip(",.¿?¡!") == palabra and abs(w[0] - cerca) < 3]
    if not c: raise SystemExit(f"no encuentro «{palabra}» cerca de {cerca}")
    return min(c, key=lambda w: abs(w[0] - cerca))[0]

def txt(d, xy, s, fuente, color, a, ancla="la"):
    if a <= 0: return
    d.text(xy, s, font=fuente, fill=color + (int(255 * a),), anchor=ancla)

def caja(img, box, r, fill, a):
    if a <= 0: return
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(capa).rounded_rectangle(box, r, fill=fill + (int(255 * a),))
    img.alpha_composite(capa)

def pill(d, cx, cy, s, fuente, a, activo, tachado=0.0):
    if a <= 0: return
    w = d.textlength(s, font=fuente) + 96; x0, y0, x1, y1 = cx - w / 2, cy - 44, cx + w / 2, cy + 44
    col = CREMA if activo else GRIS
    if activo: d.rounded_rectangle((x0, y0, x1, y1), 44, fill=CREMA + (int(235 * a),))
    else: d.rounded_rectangle((x0, y0, x1, y1), 44, outline=col + (int(255 * a),), width=3)
    txt(d, (cx, cy), s, fuente, NOCHE if activo else BLANCO, a * (1 - 0.55 * tachado), "mm")
    if tachado > 0: d.line((x0 + 30, cy, x0 + 30 + (x1 - x0 - 60) * ease(tachado), cy), fill=CREMA + (int(255 * a),), width=4)

def flecha(d, x, y0, y1, p, a):
    if p <= 0 or a <= 0: return
    y = y0 + (y1 - y0) * ease(p); d.line((x, y0, x, y), fill=CREMA + (int(255 * a),), width=4)
    if p >= 1: d.polygon([(x - 13, y1 - 16), (x + 13, y1 - 16), (x, y1 + 2)], fill=CREMA + (int(255 * a),))

def aparece(t, t0, d=0.45): return ease((t - t0) / d)

# ── 1) SPLIT · flujo: «trascendí el cuerpo y la mente y llegué a un estado de conciencia donde solo había luz» ──
def split_muerte(t, T):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a0 = aparece(t, T["ini"], 0.6)
    caja(img, (960, 0, 1920, 1080), 0, NOCHE, a0)
    d = ImageDraw.Draw(img); cx = 1440
    txt(d, (cx, 118), "LA MUERTE, SEGÚN SU EXPERIENCIA", f("SemiBold", 30), CREMA, a0, "mm")
    txt(d, (cx, 162), "testimonio personal de Ítalo", f("Italic", 26), GRIS, a0, "mm")
    tach = aparece(t, T["trasc"], 0.8)
    pill(d, cx, 290, "CUERPO", f("Bold", 40), aparece(t, T["cuerpo"]), False, tach)
    for k, (s, tk) in enumerate([("demanda", "demanda"), ("necesita", "necesita"), ("envejece", "envejece"), ("desea", "deseos")]):
        txt(d, (cx - 270 + k * 180, 372), s, f("Medium", 28), BLANCO, aparece(t, T[tk]) * (1 - 0.6 * tach), "mm")
    flecha(d, cx, 410, 478, aparece(t, T["mente"], 0.5), a0)
    pill(d, cx, 528, "MENTE", f("Bold", 40), aparece(t, T["mente"]), False, tach)
    for k, (s, tk) in enumerate([("historias", "historias"), ("recuerdos", "recuerdos"), ("conocimiento", "conocimiento"), ("lenguaje", "lenguaje")]):
        txt(d, (cx - 300 + k * 200, 610), s, f("Medium", 28), BLANCO, aparece(t, T[tk]) * (1 - 0.6 * tach), "mm")
    flecha(d, cx, 648, 716, aparece(t, T["conciencia"], 0.5), a0)
    pill(d, cx, 766, "CONCIENCIA", f("Bold", 40), aparece(t, T["conciencia"]), False)
    flecha(d, cx, 814, 870, aparece(t, T["luz"], 0.5), a0)
    al = aparece(t, T["luz"], 0.9)
    if al > 0:   # la luz: halo suave, sin destellos
        halo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(halo).ellipse((cx - 150, 830, cx + 150, 1050), fill=CREMA + (int(120 * al),))
        img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(img)
        pill(d, cx, 940, "LUZ", f("Bold", 44), al, True)
    return img

# ── 2) TABLERO · comparación: meditar o ir a misa ──
def tablero_misa(t, T):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a0 = aparece(t, T["meditar"], 0.6)
    X0, Y0, X1, Y1 = 1250, 250, 1860, 830
    caja(img, (X0, Y0, X1, Y1), 28, NOCHE, 0.86 * a0); d = ImageDraw.Draw(img)
    txt(d, ((X0 + X1) / 2, Y0 + 58), "DE NIÑO, LOS DOMINGOS", f("SemiBold", 26), CREMA, a0, "mm")
    d.line(((X0 + X1) / 2, Y0 + 110, (X0 + X1) / 2, Y1 - 130), fill=GRIS + (int(120 * a0),), width=2)
    cL, cR = X0 + 153, X1 - 153
    txt(d, (cL, Y0 + 140), "MEDITAR", f("Bold", 38), BLANCO, aparece(t, T["meditar"]), "mm")
    txt(d, (cR, Y0 + 140), "MISA", f("Bold", 38), BLANCO, aparece(t, T["misa"]), "mm")
    txt(d, (cL, Y0 + 230), "paz", f("SemiBold", 36), CREMA, aparece(t, T["paz"]), "mm")
    for k, (s, tk) in enumerate([("juicio", "juicio"), ("separación", "separación"), ("condena", "condena"), ("del pecado", "condena")]):
        txt(d, (cR, Y0 + 230 + k * 58), s, f("Medium", 32), BLANCO, aparece(t, T[tk] + (0.25 if k == 3 else 0)), "mm")
    ab = aparece(t, T["coexistir"], 0.7)
    txt(d, ((X0 + X1) / 2, Y1 - 70), "la luz no existe sin la sombra", f("Italic", 30), CREMA, ab, "mm")
    return img

# ── 3) LISTA · enumeración que se arma y cierra con la respuesta: ¿qué pasa al morir? ──
def lista_morir(t, T):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a0 = aparece(t, T["teorías"], 0.6)
    X0 = 90; Y = 300
    caja(img, (X0 - 30, Y - 80, X0 + 560, Y + 470), 26, NOCHE, 0.84 * a0); d = ImageDraw.Draw(img)
    txt(d, (X0, Y - 40), "¿QUÉ PASA AL MORIR?", f("SemiBold", 30), CREMA, a0)
    dim = aparece(t, T["bufo"], 0.6)
    for k, (s, tk) in enumerate([("La reencarnación", "reencarnación"), ("La transmigración de almas", "transmigración"),
                                 ("El túnel", "túnel"), ("Ver la luz", "ver")]):
        a = aparece(t, T[tk]); y = Y + 30 + k * 66
        d.ellipse((X0, y + 10, X0 + 14, y + 24), fill=CREMA + (int(255 * a * (1 - 0.6 * dim)),))
        txt(d, (X0 + 34, y), s, f("Medium", 34), BLANCO, a * (1 - 0.55 * dim))
    if dim > 0:
        caja(img, (X0, Y + 320, X0 + 530, Y + 440), 20, CREMA, 0.95 * dim); d = ImageDraw.Draw(img)
        txt(d, (X0 + 26, Y + 344), "LO QUE LE PROPUSO UN AMIGO", f("SemiBold", 22), NOCHE, dim)
        txt(d, (X0 + 26, Y + 380), "Bufo alvarius · 5-MeO-DMT", f("Bold", 34), NOCHE, dim)
    return img

def hacer(nombre, fn, ini, fin, marcas):
    T = {"ini": ini}; T.update({k: t_de(p, c) for k, (p, c) in marcas.items()})
    n = int(round((fin - ini) * FPS)); out = f"{OUT}/graf_{nombre}.mov"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "qtrle", "-pix_fmt", "argb", out], stdin=subprocess.PIPE)
    for i in range(n):
        im = fn(ini + i / FPS, T); ff.stdin.write(im.tobytes())
        if i == int(n * 0.8): im.save(f"{OUT}/graf_{nombre}.png")
    ff.stdin.close(); ff.wait(); print(nombre, f"{fin - ini:.2f} s", os.path.getsize(out) // 1024, "KB")

GRAF = {
  "split_muerte": (split_muerte, 1482.50, 1518.20, {"cuerpo": ("cuerpo", 1490), "demanda": ("demanda", 1492.4), "necesita": ("necesita", 1493.8),
                   "envejece": ("envejece", 1494.6), "deseos": ("deseos", 1498.6), "mente": ("mente", 1500.5), "historias": ("historias", 1502.5),
                   "recuerdos": ("recuerdos", 1504.4), "conocimiento": ("conocimiento", 1506.6), "lenguaje": ("lenguaje", 1507.8),
                   "trasc": ("trascendí", 1511.7), "conciencia": ("conciencia", 1514.6), "luz": ("luz", 1516.7)}),
  "tablero_misa": (tablero_misa, 211.95, 248.60, {"meditar": ("meditar", 214.4), "misa": ("misa", 217.2), "paz": ("paz", 223.5),
                   "juicio": ("juicio", 232.2), "separación": ("separación", 233.3), "condena": ("condena", 236.3), "coexistir": ("coexistir", 247.2)}),
  "lista_morir": (lista_morir, 1017.40, 1046.10, {"teorías": ("teorías", 1028.3), "reencarnación": ("reencarnación", 1031.0),
                   "transmigración": ("transmigración", 1031.8), "túnel": ("túnel", 1034.5), "ver": ("ver", 1035.1), "bufo": ("bufo", 1041.3)}),
}
if __name__ == "__main__":
    for nom in (sys.argv[3:] or GRAF):
        fn, a, b, m = GRAF[nom]; hacer(nom, fn, a, b, m)
    json.dump({k: [v[1], v[2]] for k, v in GRAF.items()}, open(f"{OUT}/graficos.json", "w"))
