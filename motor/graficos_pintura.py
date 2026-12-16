#!/usr/bin/env python3
"""graficos_pintura.py — las gráficas explicativas del capítulo con el estilo de PINTURA LÍQUIDA del intro de metamorfosis.

Mismo contenido y mismos tiempos que graficos.py (cada elemento entra en la palabra exacta), pero dibujado con
motor/pintura.py: el panel entra como pintura que inunda, cada concepto es una mancha que se vierte y gotea, los tachones
son pinceladas, hay un poliedro 3D de papel que gira y al final todo se derrite hacia abajo. Animado "en dos" (hervor a
12 fps) como el referente. Sale capa transparente qtrle argb 30 fps, igual que graficos.py (el Mac la superpone igual).
Uso: python3 graficos_pintura.py palabras_master.json salida_dir [split_muerte lista_morir]
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pintura import derrite, mancha, inunda, trazo, piramide, ease, hervor, ROJO, AMARILLO, AZUL, CREMA, NEGRO

W, H, FPS = 1920, 1080, 30
FD = "/usr/share/fonts/opentype/inter/"
def f(peso, t): return ImageFont.truetype(FD + f"Inter-{peso}.otf", t)
PAL = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)

def t_de(palabra, cerca):
    c = [w for w in PAL if w[3].lower().strip(",.¿?¡!") == palabra and abs(w[0] - cerca) < 3]
    if not c: raise SystemExit(f"no encuentro «{palabra}» cerca de {cerca}")
    return min(c, key=lambda w: abs(w[0] - cerca))[0]
def ap(t, t0, d=0.5): return max(0.0, min(1.0, (t - t0) / d))

def txt(img, xy, s, fuente, color, a, ancla="mm", t=0.0):
    """Texto con un temblor de 1 px "en dos", como si estuviera pintado en cada cuadro."""
    if a <= 0: return
    j = hervor(t) % 3 - 1
    ImageDraw.Draw(img).text((xy[0] + j * 0.8, xy[1] + (hervor(t) // 3 % 3 - 1) * 0.8), s, font=fuente,
                             fill=color + (int(255 * min(a, 1)),), anchor=ancla)

def salida_de(t, T): return 0.0   # la salida se hace sobre la capa entera en hacer()

# ── 1) SPLIT · «trascendí el cuerpo y la mente y llegué a un estado de conciencia donde solo había luz» ──
def split_muerte(t, T):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sal = salida_de(t, T); cx = 1440
    inunda(img, (960, 0, 1920, 1140), AZUL, ap(t, T["ini"], 0.9), t, seed=3, salida=sal)
    if sal >= 1: return img
    a0 = ap(t, T["ini"] + 0.5, 0.4) * (1 - sal)
    txt(img, (cx, 112), "LA MUERTE, SEGÚN SU EXPERIENCIA", f("ExtraBold", 34), CREMA, a0, t=t)
    txt(img, (cx, 158), "testimonio personal de Ítalo", f("Italic", 26), CREMA, a0 * 0.8, t=t)
    tach = ap(t, T["trasc"], 0.7)
    # CUERPO
    mancha(img, (cx - 190, 245, cx + 190, 335), ROJO, ap(t, T["cuerpo"], 0.6), t, seed=11, goteos=2, salida=0, gota=(14, 26))
    txt(img, (cx, 290), "CUERPO", f("ExtraBold", 44), CREMA, ap(t, T["cuerpo"] + 0.25, 0.3) * (1 - sal) * (1 - 0.45 * tach), t=t)
    for k, (s, tk) in enumerate([("demanda", "demanda"), ("necesita", "necesita"), ("envejece", "envejece"), ("desea", "deseos")]):
        txt(img, (cx - 285 + k * 190, 380), s, f("SemiBold", 30), CREMA, ap(t, T[tk], 0.3) * (1 - sal) * (1 - 0.6 * tach), t=t)
    trazo(img, (cx, 405), (cx, 480), AMARILLO, ap(t, T["mente"] - 0.2, 0.5) * (1 - sal), t, ancho=12, seed=21)
    # MENTE
    mancha(img, (cx - 175, 485, cx + 175, 575), AMARILLO, ap(t, T["mente"], 0.6), t, seed=12, goteos=2, salida=0, gota=(14, 26))
    txt(img, (cx, 530), "MENTE", f("ExtraBold", 44), NEGRO, ap(t, T["mente"] + 0.25, 0.3) * (1 - sal) * (1 - 0.45 * tach), t=t)
    for k, (s, tk) in enumerate([("historias", "historias"), ("recuerdos", "recuerdos"), ("conocimiento", "conocimiento"), ("lenguaje", "lenguaje")]):
        txt(img, (cx - 315 + k * 210, 620), s, f("SemiBold", 30), CREMA, ap(t, T[tk], 0.3) * (1 - sal) * (1 - 0.6 * tach), t=t)
    if tach > 0 and sal < 1:   # tachones de pincel negro sobre cuerpo y mente
        trazo(img, (cx - 215, 296), (cx + 215, 284), NEGRO, tach, t, ancho=15, seed=31)
        trazo(img, (cx - 200, 536), (cx + 200, 526), NEGRO, ap(t, T["trasc"] + 0.25, 0.6), t, ancho=15, seed=32)
    trazo(img, (cx, 645), (cx, 718), CREMA, ap(t, T["conciencia"] - 0.2, 0.5) * (1 - sal), t, ancho=12, seed=22)
    # CONCIENCIA
    mancha(img, (cx - 235, 722, cx + 235, 812), CREMA, ap(t, T["conciencia"], 0.6), t, seed=13, goteos=3, salida=0, gota=(14, 26))
    txt(img, (cx, 767), "CONCIENCIA", f("ExtraBold", 44), AZUL, ap(t, T["conciencia"] + 0.25, 0.3) * (1 - sal), t=t)
    # LUZ: mancha amarilla con rayos de pincel y la pirámide de papel girando
    al = ap(t, T["luz"], 0.7)
    if al > 0 and sal < 1:
        for k in range(9):
            import math
            ang = -math.pi / 2 + (k - 4) * 0.33; r0, r1 = 120, 120 + 70 * ap(t, T["luz"] + 0.15 + k * 0.04, 0.4)
            trazo(img, (cx + r0 * math.cos(ang), 945 + r0 * 0.55 * math.sin(ang)), (cx + r1 * math.cos(ang), 945 + r1 * 0.55 * math.sin(ang)),
                  AMARILLO, ap(t, T["luz"] + 0.15 + k * 0.04, 0.4) * (1 - sal), t, ancho=9, seed=40 + k)
        mancha(img, (cx - 150, 900, cx + 150, 990), AMARILLO, al, t, seed=14, goteos=2, salida=0, forma="oval", gota=(14, 26))
        txt(img, (cx + 18, 945), "LUZ", f("ExtraBold", 50), NEGRO, ap(t, T["luz"] + 0.25, 0.3) * (1 - sal), t=t)
        piramide(img, cx - 82, 935, 26, t, a=ap(t, T["luz"] + 0.35, 0.3) * (1 - sal))
    return img

# ── 2) LISTA · ¿qué pasa al morir? (enumeración que se arma y cierra con la respuesta) ──
def lista_morir(t, T):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sal = salida_de(t, T)
    X0, Y = 90, 300
    mancha(img, (X0 - 40, Y - 90, X0 + 580, Y + 480), CREMA, ap(t, T["teorías"], 0.8), t, seed=51, origen=(X0 + 40, Y - 40), goteos=4, salida=sal)
    if sal >= 1: return img
    a0 = ap(t, T["teorías"] + 0.45, 0.35) * (1 - sal)
    txt(img, (X0, Y - 40), "¿QUÉ PASA AL MORIR?", f("ExtraBold", 36), ROJO, a0, "lm", t=t)
    dim = ap(t, T["bufo"], 0.6)
    for k, (s, tk) in enumerate([("La reencarnación", "reencarnación"), ("La transmigración de almas", "transmigración"),
                                 ("El túnel", "túnel"), ("Ver la luz", "ver")]):
        a = ap(t, T[tk], 0.35); y = Y + 50 + k * 66
        mancha(img, (X0, y - 11, X0 + 22, y + 11), AZUL, a, t, seed=60 + k, goteos=0, salida=sal, forma="oval")
        txt(img, (X0 + 40, y), s, f("Bold", 34), NEGRO, a * (1 - 0.5 * dim) * (1 - sal), "lm", t=t)
    if dim > 0:
        mancha(img, (X0 - 5, Y + 320, X0 + 540, Y + 445), ROJO, dim, t, seed=70, origen=(X0 + 60, Y + 380), goteos=3, salida=sal)
        txt(img, (X0 + 22, Y + 352), "LO QUE LE PROPUSO UN AMIGO", f("Bold", 22), CREMA, ap(t, T["bufo"] + 0.3, 0.3) * (1 - sal), "lm", t=t)
        txt(img, (X0 + 22, Y + 400), "Bufo alvarius · 5-MeO-DMT", f("ExtraBold", 36), CREMA, ap(t, T["bufo"] + 0.4, 0.3) * (1 - sal), "lm", t=t)
        piramide(img, X0 + 505, Y + 318, 24, t, colores=(AMARILLO, AZUL), a=ap(t, T["bufo"] + 0.5, 0.3) * (1 - sal))
    return img

def hacer(nombre, fn, ini, fin, marcas, caja=(0, 0, W, H)):
    T = {"ini": ini, "fin": fin}; T.update({k: t_de(p, c) for k, (p, c) in marcas.items()})
    n = int(round((fin - ini) * FPS)); out = f"{OUT}/graf_{nombre}.mov"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{caja[2] - caja[0]}x{caja[3] - caja[1]}", "-r", str(FPS), "-i", "-",
                           "-c:v", "qtrle", "-g", "9999", "-pix_fmt", "argb", out], stdin=subprocess.PIPE)
    prev = None
    for i in range(n):
        tt = ini + i / FPS
        if i % 2 == 0 or prev is None:                                 # "en dos": un dibujo cada 2 cuadros
            prev = fn(tt, T); sal = ap(tt, fin - 0.45, 0.45)
            if sal > 0: prev = derrite(prev, sal)   # al salir, la pintura entera se derrite y cae (sin fundidos)
        ff.stdin.write(prev.crop(caja).tobytes())   # solo la zona con pintura (la capa pesa la mitad)
        if i in (int(n * 0.35), int(n * 0.8)): prev.save(f"{OUT}/graf_{nombre}_{int(100 * i / n)}.png")
    ff.stdin.close(); ff.wait(); print(nombre, f"{fin - ini:.2f} s", os.path.getsize(out) // 1024, "KB")

GRAF = {
  "split_muerte": (split_muerte, 1482.50, 1518.20, {"cuerpo": ("cuerpo", 1490), "demanda": ("demanda", 1492.4), "necesita": ("necesita", 1493.8),
                   "envejece": ("envejece", 1494.6), "deseos": ("deseos", 1498.6), "mente": ("mente", 1500.5), "historias": ("historias", 1502.5),
                   "recuerdos": ("recuerdos", 1504.4), "conocimiento": ("conocimiento", 1506.6), "lenguaje": ("lenguaje", 1507.8),
                   "trasc": ("trascendí", 1511.7), "conciencia": ("conciencia", 1514.6), "luz": ("luz", 1516.7)}),
  "lista_morir": (lista_morir, 1017.40, 1046.10, {"teorías": ("teorías", 1028.3), "reencarnación": ("reencarnación", 1031.0),
                   "transmigración": ("transmigración", 1031.8), "túnel": ("túnel", 1034.5), "ver": ("ver", 1035.1), "bufo": ("bufo", 1041.3)}),
}
CAJA = {"split_muerte": (960, 0, 1920, 1080), "lista_morir": (0, 0, 720, 1080)}   # zona que ocupa cada capa
if __name__ == "__main__":
    for nom in (sys.argv[3:] or GRAF):
        fn, a, b, m = GRAF[nom]; hacer(nom, fn, a, b, m, CAJA[nom])
    json.dump({k: {"x": CAJA[k][0], "y": CAJA[k][1]} for k in GRAF}, open(f"{OUT}/graficos_pintura.json", "w"))
