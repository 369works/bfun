#!/usr/bin/env python3
"""subtitulos_pintura.py — subtítulos B FUN en estilo pintura, con pintura REAL del intro (Santi 16 dic).

No se dibuja la pintura con código: el borde de arriba de cada brochazo es el borde real entre el amarillo y el negro de
un cuadro del intro, el de abajo son los goteos reales del ojo, y el relleno son píxeles reales de gouache (crema, amarillo,
rojo, azul) recortados de los cuadros. Cada frase entra pintándose de izquierda a derecha en 4 cuadros ("en dos").
Lee el .ass del capítulo (estilos S = frase, N = nombre, L = rótulo) y escribe una capa qtrle argb transparente.

Uso: python3 subtitulos_pintura.py capa.ass cuadros_dir salida.mov [--dur 275.3] [--desde 0 --hasta 12] [--fondo foto.png]
cuadros_dir: f_1.67.png (borde amarillo/negro), ojo.png (goteos), f_5.0.png (crema), f_2.67.png (rojo) del intro 720p.
"""
import argparse, re, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ap = argparse.ArgumentParser(); ap.add_argument("ass"); ap.add_argument("cuadros"); ap.add_argument("salida")
ap.add_argument("--dur", type=float); ap.add_argument("--desde", type=float, default=0); ap.add_argument("--hasta", type=float)
ap.add_argument("--fondo"); ap.add_argument("--sobrio", action="store_true", help="frases en pastilla blanca sobria (resto del capítulo, Santi 17 dic 03:59Z); presentaciones siguen en pintura")
ap.add_argument("--tam", type=int, default=50, help="tamaño de la frase en pintura (inicio en frío)"); ap.add_argument("--fuente", default="/home/user/bfun/motor/fuentes/BricolageGrotesque.ttf")
a = ap.parse_args()
W, H, FPS = 1920, 1080, 30
NEGRO, ROJO, CREMA = (22, 19, 18), (206, 42, 28), (238, 222, 192); AZUL_NOCHE = (19, 35, 43)
COLOR = {"crema": CREMA, "rojo": ROJO, "amarillo": (247, 178, 12)}
C = a.cuadros.rstrip("/")

# ---- material de pintura real -------------------------------------------------------------------------------------
def carga(n): return np.asarray(Image.open(f"{C}/{n}").convert("RGB").resize((1920, 1080), Image.LANCZOS)).astype(float)
borde_img = carga("f_1.67.png"); ojo = carga("ojo.png"); crema_img = carga("f_5.0.png"); rojo_img = carga("f_2.67.png")
def perfil_borde(img, y0, y1, x0, x1):
    """y del borde amarillo→negro por columna (pintura real), sin la curva grande."""
    lum = img[y0:y1, x0:x1].mean(2); osc = lum < 70
    y = np.array([np.argmax(osc[:, i]) if osc[:, i].any() else 0 for i in range(osc.shape[1])], float)
    base = np.convolve(np.pad(y, 150, mode="edge"), np.ones(301) / 301, "same")[150:-150]
    return y - base
def perfil_goteo(img, x0, x1, y0, y1):
    """cuánto baja la pintura clara bajo el borde del ojo en cada columna (goteos reales)."""
    cl = img[y0:y1, x0:x1].mean(2) > 120
    y = np.array([cl.shape[0] - np.argmax(cl[::-1, i]) if cl[:, i].any() else 0 for i in range(cl.shape[1])], float)
    base = np.array([np.percentile(y[max(0, i - 60):i + 60], 30) for i in range(len(y))])
    return np.clip(y - base, 0, None)
ONDA = perfil_borde(borde_img, 420, 700, 0, 1920)                 # ±10–25 px, borde orgánico real
GOTEO = np.convolve(perfil_goteo(ojo, 230, 1700, 520, 1000), np.hanning(9) / np.hanning(9).sum(), "same")                  # goteos del ojo, hasta ~100 px
def parche(img, box):
    x0, y0, x1, y1 = box; p = img[y0:y1, x0:x1]
    return np.tile(np.concatenate([p, p[:, ::-1]], 1), (3, 6, 1))
TEX = {"crema": parche(crema_img, (80, 440, 380, 640)), "rojo": parche(rojo_img, (80, 480, 380, 680)),
       "amarillo": parche(borde_img, (280, 280, 580, 480))}      # parches de color parejo buscados en los cuadros

def ruido1d(n, r, escala, amp):
    """borde suave tipo pintura: ruido de baja frecuencia (sin escalones)."""
    k = max(2, n // escala + 3); v = r.normal(0, 1, k)
    x = np.linspace(0, k - 1.001, n); i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
    return (v[i] * (1 - f) + v[i + 1] * f) * amp

def placa(w, h, color, semilla, avance=1.0, goteo=1.0):
    """brochazo de pintura líquida w×h: cuerpo con bordes orgánicos y 2–4 gotas redondas que se alargan con `goteo`.
    La forma sale de un campo de metabolas (difuminar y umbral), así las uniones son líquidas y no cajas."""
    r = np.random.default_rng(semilla); S = 2; pad_b = 110
    W2, H2 = w * S, (h + pad_b) * S
    yy = np.arange(H2)[:, None] / S; xx = np.arange(W2)[None, :] / S
    top = 6 + ruido1d(W2, r, 90 * S, 4.0)[None, :]; bot = h - 6 + ruido1d(W2, r, 70 * S, 4.5)[None, :]
    campo = ((yy >= top) & (yy <= bot)).astype(float)
    rad = h / 2                                                       # puntas redondeadas, un poco irregulares
    for lado in (0, 1):
        d = xx if lado == 0 else (w - xx); cy = h / 2 + (2 if lado else -2)
        dentro = (d - rad) ** 2 + ((yy - cy) * 1.05) ** 2 <= (rad - 4) ** 2
        campo[np.broadcast_to(d < rad, campo.shape)] = 0; campo = np.maximum(campo, dentro & (d < rad))
    n = int(r.integers(2, 5)) if w > 260 else 1                      # gotas: posiciones lejos de las puntas
    xs = np.sort(r.uniform(rad + 20, w - rad - 20, n)) if w > 2 * rad + 40 else np.array([w / 2])
    for gx in xs:
        if goteo <= 0: break                                          # sin gotas (subtítulos): solo el borde líquido
        largo = r.uniform(26, 78) * goteo; ga = r.uniform(7, 11); y0 = h - 10
        yb = y0 + largo                                               # bulbo al final de la gota
        cuello = (np.abs(xx - gx) <= ga * (0.75 - 0.25 * np.clip((yy - y0) / max(largo, 1), 0, 1))) & (yy >= y0 - 4) & (yy <= yb)
        bulbo = (xx - gx) ** 2 + (yy - yb) ** 2 <= (ga * 1.05) ** 2
        campo = np.maximum(campo, (cuello | bulbo).astype(float))
    if avance < 1:                                                    # entra derramándose: frente líquido que avanza
        fx = avance * (w + rad) - rad + ruido1d(H2, r, 40 * S, 6)[:, None]       # frente redondo, como una gota que avanza
        cab = fx + np.sqrt(np.clip(rad ** 2 - (yy - h / 2) ** 2, 0, None))
        campo *= (xx <= cab)
    m = Image.fromarray((campo * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5 * S))
    a_ = np.asarray(m).astype(float); a_ = np.clip((a_ - 118) * 6, 0, 255)          # umbral suave = metabolas
    alfa = Image.fromarray(a_.astype(np.uint8)).resize((w, h + pad_b), Image.LANCZOS)
    base = np.array(COLOR[color], float)
    t = TEX[color]; oy, ox = int(r.integers(0, t.shape[0] - h - pad_b)), int(r.integers(0, t.shape[1] - w))
    g = t[oy:oy + h + pad_b, ox:ox + w].mean(2); g = (g - g.mean()) / (g.std() + 1e-6)
    luz = 1 + 0.035 * np.clip(g, -1.5, 1.5)                          # grano real del gouache; recortado: las motas oscuras del cuadro hacían huecos negros (Santi 18 dic)
    yy1 = np.arange(h + pad_b)[:, None]
    luz = luz * (1 + 0.05 * np.exp(-((yy1 - h * 0.28) / (h * 0.18)) ** 2))   # brillo húmedo arriba
    rgb = np.clip(base[None, None, :] * luz[..., None], 0, 255).astype(np.uint8)
    im = Image.fromarray(rgb).convert("RGBA"); im.putalpha(alfa); return im

# ---- texto pintado ------------------------------------------------------------------------------------------------
def fuente(tam, peso=780):
    f = ImageFont.truetype(a.fuente, tam)
    try: f.set_variation_by_axes([96, min(peso, 800), 100])       # opsz, wght, wdth (orden real del archivo)
    except Exception: pass
    return f
def texto_pintado(partes, tam, peso=800):
    """partes = [(texto, color)]; letras con borde de pincel (no vector limpio) y grano de la pintura."""
    f = fuente(tam, peso); esp = f.getlength(" ")
    ancho = int(sum(f.getlength(t) for t, _ in partes) + esp * (len(partes) - 1)) + 8; alto = int(tam * 1.35)
    im = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 2
    for t, c in partes:
        d.text((x, alto * 0.52), t, font=f, fill=c + (255,), anchor="lm"); x += f.getlength(t) + esp
    al = np.asarray(im.getchannel("A")).astype(float)
    ru = np.random.default_rng(7).normal(0, 1, al.shape); ru = np.asarray(Image.fromarray(((ru * 30) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4))).astype(float) - 128
    al = np.clip((al - 128) * 1.6 + 128 + ru * 1.0, 0, 255)      # borde que "come" el pincel
    tex = TEX["crema"][:alto, :ancho].mean(2); tex = tex / tex.mean()
    rgb = np.asarray(im.convert("RGB")).astype(float) * np.clip(tex, 0.85, 1.12)[..., None]
    out = Image.fromarray(np.dstack([rgb.clip(0, 255), al]).astype(np.uint8), "RGBA")
    return out.filter(ImageFilter.GaussianBlur(0.35))

def texto_limpio(partes, tam, peso=700):
    f = fuente(tam, peso); esp = f.getlength(" ")
    ancho = int(sum(f.getlength(t) for t, _ in partes) + esp * (len(partes) - 1)) + 6; alto = int(tam * 1.3)
    im = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 2
    for t, c in partes:
        d.text((x, alto * 0.52), t, font=f, fill=c + (255,), anchor="lm"); x += f.getlength(t) + esp
    return im
def limpia(txt):
    """quita la coma o el punto al final de la frase (en pantalla sobran)."""
    return re.sub(r"[,.;:]+(\s*(\{\\r\})?\s*)$", r"\1", txt.strip())
def placa_lisa(w, h, avance=1.0, color=None):
    """placa crema de bordes rectos y puntas redondas, color parejo, sin motas; entra como pintura líquida
    (frente redondo que avanza de izquierda a derecha) y luego queda quieta."""
    S = 3; im = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=h * S // 2, fill=255)
    if avance < 1:
        r = h * S / 2; fx = avance * (w * S + r) - r; m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
        d.rectangle((0, 0, max(0, fx), h * S), fill=255); d.ellipse((fx - r, 0, fx + r, h * S), fill=255)
        im = Image.fromarray(np.minimum(np.asarray(im), np.asarray(m)))
    alfa = im.resize((w, h), Image.LANCZOS)
    pl = Image.new("RGBA", (w, h), (color or CREMA) + (255,)); pl.putalpha(alfa); return pl
def pastilla(w, h, alfa=1.0):
    S = 3; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=12 * S, fill=(255, 255, 255, int(245 * alfa)))
    return im.resize((w, h), Image.LANCZOS)

# ---- eventos del .ass ---------------------------------------------------------------------------------------------
def seg(x): h, m, s = x.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
ev = []
for l in open(a.ass, encoding="utf-8"):
    if not l.startswith("Dialogue:"): continue
    c = l.rstrip("\n").split(",", 9); est, txt = c[3], c[9]; mr = int(c[6] or 0)
    ev.append([seg(c[1]), seg(c[2]), est, txt, mr])
fr = [e for e in ev if e[2] == "S"]; bloques = []
for e in fr:                                                    # el .ass repite la frase por palabra: se une en un bloque
    if bloques and bloques[-1][3] == e[3] and abs(bloques[-1][1] - e[0]) < 0.05: bloques[-1][1] = e[1]
    else: bloques.append(list(e))
otros = [e for e in ev if e[2] in ("N", "L")]
def partes_de(txt):
    out = []
    for m in re.finditer(r"(\{\\c[^}]*\})([^{]+)\{\\r\}|([^{]+)", txt):
        if m.group(2): out += [(w, ROJO) for w in m.group(2).split()]
        else: out += [(w, NEGRO) for w in m.group(3).split()]
    return out

CACHE = {}
PASOS_ENTRADA, PASOS_GOTEO = 4, 14                                   # a 12 fps: entra en 1/3 s, gotea durante ~1,2 s
def estado(e, t):
    return min(PASOS_ENTRADA + 3, int((t - e[0]) * 12))       # solo la entrada se anima; luego quieto
def dibujo(e, i, paso):
    k = (e[2], e[3], i, paso)
    if k in CACHE: return CACHE[k]
    av = min(1.0, (paso + 1) / PASOS_ENTRADA); gt = 1 - (1 - min(1.0, (paso + 1) / PASOS_GOTEO)) ** 2   # gota con ease-out
    if e[2] == "S" and a.sobrio:                                     # pastilla blanca: aparece en 0,15 s y queda quieta
        tx = texto_limpio([(t_, AZUL_NOCHE if c_ == NEGRO else ROJO) for t_, c_ in partes_de(e[3])], 44, 680)
        w, h = tx.width + 56, 70; fa = min(1.0, (paso + 1) / 2)
        pl = pastilla(w, h); pl.alpha_composite(tx, (28, (h - tx.height) // 2 + 1))
        if fa < 1: pl.putalpha(Image.fromarray((np.asarray(pl.getchannel("A")) * fa).astype(np.uint8)))
        CACHE[k] = pl; return pl
    if e[2] == "S":                                                  # inicio en frío (Santi 18 dic): placa crema LISA y pareja, letra nítida
        tx = texto_limpio(partes_de(limpia(e[3])), a.tam, 760); w, h = tx.width + 64, int(a.tam * 1.62)
        pl = placa_lisa(w, h, av); tpos = (32, (h - tx.height) // 2 + 1)
    elif e[2] == "N":                                               # presentación (18 dic): NOMBRE en placa amarilla lisa + papel en placa roja lisa
        nom, _, papel = e[3].partition("·"); nom, papel = nom.strip(), papel.strip()
        papel = {"HOST": "HOST DE B FUN", "INVITADO": "INVITADO"}.get(papel, papel)
        t1 = texto_limpio([(nom, NEGRO)], 60, 800); t2 = texto_limpio([(papel, CREMA)], 24, 700)
        p1 = placa_lisa(t1.width + 64, 88, av, COLOR["amarillo"])
        av2 = min(1.0, max(0.0, (paso - 2) / PASOS_ENTRADA))          # el papel entra 2 pasos después
        p2 = placa_lisa(t2.width + 40, 40, max(av2, 0.01), ROJO)
        pl = Image.new("RGBA", (max(p1.width, p2.width + 30), 88 + 40 + 20), (0, 0, 0, 0))
        for p_, t_, ox in ((p1, t1, 32), (p2, t2, 20)):
            c = Image.new("RGBA", p_.size, (0, 0, 0, 0)); c.alpha_composite(t_, (ox, (p_.height - t_.height) // 2 + 1))
            c.putalpha(Image.fromarray(np.minimum(np.asarray(c.getchannel("A")), np.asarray(p_.getchannel("A"))))); p_.alpha_composite(c)
        pl.alpha_composite(p1, (0, 0))
        if av2 > 0: pl.alpha_composite(p2, (30, 96))
        CACHE[k] = pl; return pl
    else:
        tit, _, cuerpo = e[3].partition("\\N"); cuerpo = cuerpo.replace("\\N", " ")
        t1 = texto_pintado([(tit, CREMA)], 42, 800); t2 = texto_pintado([(w_, CREMA) for w_ in cuerpo.split()], 28, 560)
        tx = Image.new("RGBA", (max(t1.width, t2.width), t1.height + t2.height + 4), (0, 0, 0, 0))
        tx.alpha_composite(t1, (0, 0)); tx.alpha_composite(t2, (0, t1.height + 4))
        w, h = tx.width + 90, tx.height + 40; sem = i * 11 + 1
        pl = placa(w, h, "rojo", sem, av, 0.0); tpos = (45, 20)
    capa = Image.new("RGBA", pl.size, (0, 0, 0, 0)); capa.alpha_composite(tx, tpos)
    if av < 1:                                                        # la letra solo existe donde ya llegó la pintura
        al = np.minimum(np.asarray(capa.getchannel("A")), np.asarray(pl.getchannel("A"))); capa.putalpha(Image.fromarray(al))
    pl.alpha_composite(capa); CACHE[k] = pl
    if len(CACHE) > 400: CACHE.pop(next(iter(CACHE)))
    return pl

def cuadro(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for lista in (bloques, otros):
        for i, e in enumerate(lista):
            if not (e[0] <= t < e[1]): continue
            pl = dibujo(e, i, estado(e, t))
            if e[2] == "S":
                cx = (W - 1020) // 2 if e[4] >= 1000 else W // 2; x, y = cx - pl.width // 2, H - 190
            elif e[2] == "N": x, y = 96, H - 190 - 210
            else: x, y = 64, 56
            sh = Image.new("RGBA", pl.size, (0, 0, 0, 0)); sa = np.asarray(pl.getchannel("A")).astype(float) * (0.22 if (a.sobrio and e[2] == "S") else 0.32)
            sh.putalpha(Image.fromarray(sa.astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)))
            im.alpha_composite(sh, (int(x) + 2, int(y) + 6)); im.alpha_composite(pl, (int(x), int(y)))
    return im

dur = a.hasta if a.hasta else (a.dur or max(e[1] for e in ev) + 0.5)
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if a.fondo:
    cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-r", str(FPS), "-i", a.fondo, "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-filter_complex", "[0:v]scale=1920:1080[b];[b][1:v]overlay=shortest=1,format=yuv420p", "-c:v", "libx264", "-crf", "16", a.salida]
else:
    cmd += ["-vf", "mpdecimate=hi=1:lo=1:frac=0", "-fps_mode", "vfr", "-c:v", "qtrle", "-pix_fmt", "argb", a.salida]
pr = subprocess.Popen(cmd, stdin=subprocess.PIPE); prev_k = None; prev = None
for n in range(int(a.desde * FPS), int(dur * FPS)):
    t = n / FPS
    k = tuple((e[2], e[3], e[0], estado(e, t)) for e in bloques + otros if e[0] <= t < e[1])
    if k != prev_k: prev = cuadro(t).tobytes(); prev_k = k
    pr.stdin.write(prev)
pr.stdin.close(); pr.wait(); print(a.salida, len(bloques), "frases", len(otros), "nombres/rótulos")
