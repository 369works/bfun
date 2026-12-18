import json, subprocess, numpy as np, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1920, 1080, 30
AZUL, ROJO = (19, 35, 43), (206, 42, 28)
CLAVE = set("sombra luz oscuridad pecado muerte medicina bufo liberación amor".split())
FUENTE = "/home/user/bfun/motor/fuentes/BricolageGrotesque.ttf"
f = ImageFont.truetype(FUENTE, 44)
try: f.set_variation_by_axes([96, 680, 100])
except Exception as e: print("ejes", e)
def limpia(t): return re.sub(r"[,.;:]+$", "", t.strip())
def pill(txt):
    ws = limpia(txt).split(); esp = f.getlength(" ")
    ancho = int(sum(f.getlength(w) for w in ws) + esp * (len(ws) - 1)) + 6; alto = int(44 * 1.3)
    tx = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0)); d = ImageDraw.Draw(tx); x = 2
    for w in ws:
        c = ROJO if re.sub(r"[^\wáéíóúñ]", "", w.lower()) in CLAVE else AZUL
        d.text((x, alto * 0.52), w, font=f, fill=c + (255,), anchor="lm"); x += f.getlength(w) + esp
    w_, h_ = tx.width + 56, 70; S = 3
    im = Image.new("RGBA", (w_ * S, h_ * S), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w_ * S - 1, h_ * S - 1), radius=12 * S, fill=(238, 222, 192, 250))
    pl = im.resize((w_, h_), Image.LANCZOS); pl.alpha_composite(tx, (28, (h_ - tx.height) // 2 + 1))
    sh = Image.new("RGBA", pl.size, (0, 0, 0, 0))
    sh.putalpha(Image.fromarray((np.asarray(pl.getchannel("A")).astype(float) * 0.22).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)))
    return pl, sh
fr = [[0.0, 2.10, "¿Tú crees que la medicina del bufo"], [2.10, 4.20, "te llevó a ti a entender"], [4.20, 7.20, "que había más después de la muerte?"],
      [7.24, 8.06, "Por supuesto,"], [8.06, 9.36, "pero en ese momento"], [9.36, 11.26, "sentí que la muerte"], [11.26, 13.30, "era un estado total de liberación"],
      [13.30, 15.08, "porque me sentía eterno al mismo tiempo"], [15.08, 17.28, "y me sentía infinito"], [17.28, 18.90, "porque no había límites."],
      [18.98, 19.95, "Si esta es la muerte,"], [19.98, 21.80, "es la gran liberación"], [21.95, 23.00, "y esto es volver"], [23.00, 25.567, "a la fuente divina y eterna"]]
def pill_frio(txt, av):
    ws = limpia(txt).split(); g = fnt(50, 760); esp = g.getlength(" ")
    ancho = int(sum(g.getlength(w) for w in ws) + esp * (len(ws) - 1)) + 6; alto = int(50 * 1.3)
    tx = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0)); d = ImageDraw.Draw(tx); x = 2
    for w in ws:
        c = ROJO if re.sub(r"[^\wáéíóúñ]", "", w.lower()) in CLAVE else NEGRO
        d.text((x, alto * 0.52), w, font=g, fill=c + (255,), anchor="lm"); x += g.getlength(w) + esp
    w_, h_ = tx.width + 64, int(50 * 1.62)
    pl = recorta(placa_lisa(w_, h_, av, CREMA), tx, (32, (h_ - tx.height) // 2 + 1))
    sh = Image.new("RGBA", pl.size, (0, 0, 0, 0)); sh.putalpha(Image.fromarray((np.asarray(pl.getchannel("A")).astype(float) * 0.32).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)))
    return pl, sh
PC = {}
dur = 25.567; N = int(round(dur * FPS))
CREMA, NEGRO, AMAR = (238, 222, 192), (22, 19, 18), (247, 178, 12)
def fnt(t, p):
    g = ImageFont.truetype(FUENTE, t)
    try: g.set_variation_by_axes([96, p, 100])
    except Exception: pass
    return g
def texto(t, tam, peso, color):
    g = fnt(tam, peso); w = int(g.getlength(t)) + 6; h = int(tam * 1.3)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((2, h * 0.52), t, font=g, fill=color + (255,), anchor="lm"); return im
def placa_lisa(w, h, av, color, radio=None):
    S = 3; im = Image.new("L", (w * S, h * S), 0); r0 = (radio or h // 2) * S
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=r0, fill=255)
    if av < 1:
        r = h * S / 2; fx = av * (w * S + r) - r; m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
        d.rectangle((0, 0, max(0, fx), h * S), fill=255); d.ellipse((fx - r, 0, fx + r, h * S), fill=255)
        im = Image.fromarray(np.minimum(np.asarray(im), np.asarray(m)))
    pl = Image.new("RGBA", (w, h), color + (255,)); pl.putalpha(im.resize((w, h), Image.LANCZOS)); return pl
def recorta(pl, tx, pos):
    c = Image.new("RGBA", pl.size, (0, 0, 0, 0)); c.alpha_composite(tx, pos)
    c.putalpha(Image.fromarray(np.minimum(np.asarray(c.getchannel("A")), np.asarray(pl.getchannel("A"))))); pl.alpha_composite(c); return pl
def nombre(nom, papel, paso):
    av = min(1.0, (paso + 1) / 4); av2 = min(1.0, max(0.0, (paso - 2) / 4))
    t1 = texto(nom, 60, 800, NEGRO); t2 = texto(papel, 24, 700, CREMA)
    p1 = recorta(placa_lisa(t1.width + 64, 88, av, AMAR), t1, (32, (88 - t1.height) // 2 + 1))
    out = Image.new("RGBA", (max(p1.width, t2.width + 70), 148), (0, 0, 0, 0)); out.alpha_composite(p1, (0, 0))
    if av2 > 0: out.alpha_composite(recorta(placa_lisa(t2.width + 40, 40, av2, ROJO), t2, (20, (40 - t2.height) // 2 + 1)), (30, 96))
    return out
def rotulo(tit, cuerpo, paso):
    av = min(1.0, (paso + 1) / 4)
    t1 = texto(tit, 38, 800, CREMA); t2 = texto(cuerpo, 24, 560, CREMA)
    w = max(t1.width, t2.width) + 76; h = 112
    pl = placa_lisa(w, h, av, ROJO, radio=22)
    tx = Image.new("RGBA", (w, h), (0, 0, 0, 0)); tx.alpha_composite(t1, (38, 14)); tx.alpha_composite(t2, (38, 14 + t1.height + 4))
    return recorta(pl, tx, (0, 0))
OTROS = [(0.10, 2.70, "N", ("MEL", "HOST DE B FUN"), (96, H - 400)),
         (7.30, 9.90, "N", ("ÍTALO", "INVITADO"), (96, H - 400))]
_X = [
         (131.7, 138.2, "L", ("BUFO ALVARIUS (INCILIUS ALVARIUS)", "Sapo del desierto de Sonora. Su secreción contiene 5-MeO-DMT, un psicodélico de la familia de las triptaminas."), (64, 56)),
         (176.433, 182.933, "L", ("TESTIMONIO PERSONAL", "Es la experiencia de Ítalo, no una recomendación ni un resultado garantizado."), (64, 56))]
CACHE = {}
def otro(i, paso):
    k = (i, paso)
    if k not in CACHE:
        a, e, tipo, txt, pos = OTROS[i]; pl = nombre(*txt, paso) if tipo == "N" else rotulo(*txt, paso)
        sh = Image.new("RGBA", pl.size, (0, 0, 0, 0)); sh.putalpha(Image.fromarray((np.asarray(pl.getchannel("A")).astype(float) * 0.25).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)))
        CACHE[k] = (pl, sh)
    return CACHE[k]
out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", "cold_v3.mov"], stdin=subprocess.PIPE)
Y0 = 860; last = None
for n in range(N):
    t = n / FPS; im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, (a, e, tipo, txt, pos) in enumerate(OTROS):
        if a <= t < e:
            pl, sh = otro(i, min(8, int((t - a) * 12)))
            fo = min(1.0, (e - t) / 0.25)
            if fo < 1:
                pl = pl.copy(); pl.putalpha(Image.fromarray((np.asarray(pl.getchannel("A")) * fo).astype(np.uint8)))
                sh = sh.copy(); sh.putalpha(Image.fromarray((np.asarray(sh.getchannel("A")) * fo).astype(np.uint8)))
            im.alpha_composite(pl, pos)
    for i, (a, e, _) in enumerate(fr):
        if a <= t < e:
            st = min(4, int((t - a) * 12)); k = (i, st)
            if k not in PC: PC[k] = pill_frio(fr[i][2], min(1.0, (st + 1) / 4))
            pl, sh = PC[k]; fa = 1
            if fa < 1:
                pl = pl.copy(); pl.putalpha(Image.fromarray((np.asarray(pl.getchannel("A")) * fa).astype(np.uint8)))
                sh = sh.copy(); sh.putalpha(Image.fromarray((np.asarray(sh.getchannel("A")) * fa).astype(np.uint8)))
            x, y = W // 2 - pl.width // 2, H - 190
            im.alpha_composite(pl, (x, y))
    out.stdin.write(im.tobytes())
out.stdin.close(); out.wait(); print("ok", N)
