#!/usr/bin/env python3
"""pintura.py — primitivas de "pintura líquida" para gráficas B FUN (estilo del intro de metamorfosis, sin créditos).

Santi 16 dic: las infografías del capítulo con el mismo estilo de pintura del intro (pintura gruesa de cartel, colores
planos, bordes irregulares, goteos, todo "hierve" cuadro a cuadro como stop-motion en dos). Todo se dibuja con PIL+numpy:
  mancha()   — forma de pintura con borde orgánico que se VIERTE (crece desde un punto, con sobrepaso) y gotea.
  inunda()   — un campo de pintura que entra como líquido desde un borde (frente ondulado + goteos) y se derrite al salir.
  trazo()    — pincelada gruesa de ancho variable que se pinta de punta a punta (tachar, subrayar, flechas).
  piramide() — poliedro 3D de papel pintado a dos tonos que gira (el gesto del referente).
  textura()  — la textura real del papel/pintura sacada de los cuadros del intro (o ruido si no están).
La animación va "en dos": el ruido del borde cambia cada 1/12 s (hervor) y el resto se mueve suave.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROJO, AMARILLO, AZUL, CREMA, NEGRO = (206, 42, 28), (247, 178, 12), (28, 44, 158), (238, 222, 192), (22, 19, 18)
REF_TEX = "/mnt/project-files/b-fun/intro_pintura/v2/cuadro_2.png"

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ease_rebote(x):
    """Vertido: llega, se pasa un poco y se asienta (como pintura que cae)."""
    x = max(0.0, min(1.0, x))
    return 1 - math.exp(-6 * x) * math.cos(5 * x) if x < 1 else 1.0
def hervor(t, fps_anim=12): return int(t * fps_anim)          # semilla que cambia cada 1/12 s

def _ruido1d(n, seed, octavas=4):
    r = np.random.default_rng(seed); out = np.zeros(n)
    for o in range(octavas):
        k = 3 * 2 ** o; pts = r.normal(0, 1, k + 1); x = np.linspace(0, k, n, endpoint=False)
        i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
        out += (pts[i] * (1 - f) + pts[(i + 1) % (k + 1)] * f) / (2 ** o)
    return out / 1.9

_TEX = {}
_MOT = {}
def _motas(W, H, seed):
    if (W, H, seed) not in _MOT:
        r = np.random.default_rng(1000 + seed); m = np.ones((H, W))
        for y, x in zip(r.integers(1, H - 2, W * H // 9000), r.integers(1, W - 2, W * H // 9000)): m[y - 1:y + 2, x - 1:x + 2] = 0.55
        _MOT[(W, H, seed)] = m
    return _MOT[(W, H, seed)]
def textura(W, H):
    """Mapa de luminancia (≈1.0 ± 0.05) del papel pintado real, del tamaño del cuadro."""
    if (W, H) in _TEX: return _TEX[(W, H)]
    if os.path.exists(REF_TEX):
        g = Image.open(REF_TEX).convert("L").crop((40, 40, 340, 240))     # esquina del campo amarillo plano
        a = np.asarray(g).astype(float); b = np.asarray(g.filter(ImageFilter.GaussianBlur(6))).astype(float)
        a = 1 + (a - b) / max(b.mean(), 1)                                 # solo el grano (sin formas del cuadro)
        a = np.asarray(Image.fromarray(np.clip((a - 0.8) * 640, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(float) / 640 + 0.8
        t = np.tile(np.concatenate([a, a[:, ::-1]], 1), (math.ceil(H / a.shape[0]) + 1, math.ceil(W / (2 * a.shape[1])) + 1))
        t = t[:H, :W]
    else:
        t = 1 + 0.04 * np.random.default_rng(1).normal(0, 1, (H, W))
    t = np.clip(1 + (t - 1) * 1.3, 0.93, 1.07); _TEX[(W, H)] = t; return t

def _pinta(img, mask, color, alpha=1.0, motas=0, seed=0):
    """Rellena con color de pintura + textura + motas oscuras sobre la máscara (L)."""
    W, H = img.size; tex = textura(W, H)
    m = np.asarray(mask).astype(float) / 255 * alpha
    if m.max() <= 0: return
    rgb = np.empty((H, W, 3))
    for c in range(3): rgb[..., c] = np.clip(color[c] * tex, 0, 255)
    if motas:   # motas oscuras fijas en el papel (no cambian entre cuadros: así la capa comprime y no "nieva")
        rgb *= _motas(W, H, seed)[..., None]
    capa = np.dstack([rgb, m * 255]).astype(np.uint8)
    img.alpha_composite(Image.fromarray(capa, "RGBA"))

def _poligono_organico(cx, cy, rx, ry, seed, rugosidad=0.06, n=180):
    ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
    rr = 1 + rugosidad * _ruido1d(n, seed)
    return [(cx + rx * rr[i] * math.cos(a), cy + ry * rr[i] * math.sin(a)) for i, a in enumerate(ang)]

def _rect_organico(x0, y0, x1, y1, seed, rug=10, n=60):
    pts = []
    for k, (a, b) in enumerate([((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]):
        ruido = _ruido1d(n, seed + k * 17) * rug
        for i in range(n):
            f = i / n; x = a[0] + (b[0] - a[0]) * f; y = a[1] + (b[1] - a[1]) * f
            nx, ny = (b[1] - a[1]), -(b[0] - a[0]); L = math.hypot(nx, ny) or 1
            pts.append((x + nx / L * ruido[i], y + ny / L * ruido[i]))
    return pts

def mancha(img, box, color, p, t, seed=0, origen=None, goteos=3, salida=0.0, forma="rect", gota=(30, 90)):
    """Mancha de pintura en box=(x0,y0,x1,y1) que se vierte desde «origen» (por defecto el centro) con progreso p (0-1),
    hierve con t y se derrite hacia abajo con salida (0-1)."""
    if p <= 0 or salida >= 1: return
    W, H = img.size; x0, y0, x1, y1 = box; cx, cy = origen or ((x0 + x1) / 2, (y0 + y1) / 2)
    e = ease_rebote(p); s = seed * 100 + hervor(t)
    mask = Image.new("L", (W, H), 0); d = ImageDraw.Draw(mask)
    caida = ease(salida) * (H - y0 + 80)
    if forma == "oval":
        rx, ry = (x1 - x0) / 2 * e, (y1 - y0) / 2 * e
        d.polygon(_poligono_organico(cx, cy + caida, rx, ry, s), fill=255)
    else:
        bx0, by0 = cx - (cx - x0) * e, cy - (cy - y0) * e; bx1, by1 = cx + (x1 - cx) * e, cy + (y1 - cy) * e
        d.polygon(_rect_organico(bx0, by0 + caida, bx1, by1 + caida * 1.2, s, rug=8 + 6 * (1 - min(p, 1))), fill=255)
    # goteos: chorros que bajan desde el borde inferior cuando la pintura ya se asentó
    r = np.random.default_rng(seed)
    gp = ease((p - 0.55) / 0.45) + salida * 2
    for g in range(goteos):
        gx = x0 + (x1 - x0) * (0.15 + 0.7 * r.random()); largo = (gota[0] + gota[1] * r.random()) * gp; w = 5 + 7 * r.random()
        gy = y1 + caida * 1.2 - 4
        d.rounded_rectangle((gx - w / 2, gy, gx + w / 2, gy + largo), w / 2, fill=255)
        d.ellipse((gx - w * 0.8, gy + largo - w, gx + w * 0.8, gy + largo + w * 0.6), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))
    _pinta(img, mask, color, 1.0, motas=int(abs(x1 - x0) * abs(y1 - y0) / 9000), seed=seed)

def inunda(img, box, color, p, t, seed=0, desde="arriba", salida=0.0):
    """Campo de pintura que entra como líquido desde un borde (frente ondulado con chorros) y se derrite al salir."""
    if p <= 0 or salida >= 1: return
    W, H = img.size; x0, y0, x1, y1 = box; e = ease(p); s = seed * 100 + hervor(t)
    n = 240; xs = np.linspace(x0, x1, n); onda = _ruido1d(n, s) * 26 + _ruido1d(n, seed + 5, 2) * 40
    chorros = np.zeros(n); r = np.random.default_rng(seed)
    for _ in range(7):
        c = r.integers(0, n); w = r.integers(4, 10); chorros[max(0, c - w):c + w] += (60 + 120 * r.random()) * math.sin(math.pi * min(1, p * 1.3))
    alto = (y1 - y0) * e
    frente = y0 + alto + onda * (1 - e * 0.6) + chorros * (1 - e) if desde == "arriba" else None
    caida = ease(salida) * (y1 - y0 + 200)
    pts = [(x0, y0 + caida)] + [(xs[i], frente[i] + caida * 1.3) for i in range(n)] + [(x1, y0 + caida)]
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
    if salida > 0:   # lo que queda arriba se va corriendo hacia abajo
        ImageDraw.Draw(mask).rectangle((x0, 0, x1, y0 + caida), fill=0)
    _pinta(img, mask.filter(ImageFilter.GaussianBlur(1.5)), color, 1.0, motas=int((x1 - x0) * (y1 - y0) / 7000), seed=seed)

def trazo(img, a, b, color, p, t, ancho=16, seed=0):
    """Pincelada gruesa de a→b, de ancho irregular, pintada hasta la fracción p."""
    if p <= 0: return
    W, H = img.size; e = ease(p); n = 60; s = seed * 100 + hervor(t)
    w = ancho * (0.75 + 0.35 * _ruido1d(n, s, 3)); yj = _ruido1d(n, seed + 3, 2) * ancho * 0.35
    mask = Image.new("L", (W, H), 0); d = ImageDraw.Draw(mask)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); nx, ny = -math.sin(ang), math.cos(ang)
    for i in range(int(n * e)):
        f = i / n; x = a[0] + (b[0] - a[0]) * f + nx * yj[i]; y = a[1] + (b[1] - a[1]) * f + ny * yj[i]
        r = w[i] / 2; d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    _pinta(img, mask.filter(ImageFilter.GaussianBlur(0.8)), color, 1.0)

def piramide(img, cx, cy, tam, t, colores=(AZUL, ROJO), a=1.0, vel=1.2):
    """Tetraedro de papel pintado a dos tonos que gira en 3D, con sombra suave debajo."""
    if a <= 0: return
    ang = t * vel; tilt = 0.45 + 0.15 * math.sin(t * 0.8)
    V = [(0, -1.0, 0), (-0.95, 0.55, -0.55), (0.95, 0.55, -0.55), (0, 0.55, 1.1)]
    def proy(v):
        x, y, z = v; x, z = x * math.cos(ang) - z * math.sin(ang), x * math.sin(ang) + z * math.cos(ang)
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
        return (cx + x * tam, cy + y * tam, z)
    P = [proy(v) for v in V]
    caras = [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)]
    sombra = Image.new("L", img.size, 0)
    ImageDraw.Draw(sombra).ellipse((cx - tam * 0.9, cy + tam * 1.15, cx + tam * 0.9, cy + tam * 1.45), fill=int(110 * a))
    _pinta(img, sombra.filter(ImageFilter.GaussianBlur(tam * 0.18)), NEGRO, 0.6)
    d = ImageDraw.Draw(img)
    for k, c in sorted(enumerate(caras), key=lambda kc: -sum(P[i][2] for i in kc[1])):
        p0, p1, p2 = (np.array(P[i][:2]) for i in c)
        nz = (p1 - p0)[0] * (p2 - p0)[1] - (p1 - p0)[1] * (p2 - p0)[0]
        if nz <= 0: continue
        col = colores[k % 2]; luz = 0.78 + 0.22 * (k % 2)
        d.polygon([tuple(P[i][:2]) for i in c], fill=tuple(int(v * luz) for v in col) + (int(255 * a),))

def derrite(img, sal):
    """Salida de una capa: se estira hacia abajo y cae como pintura que escurre (0 = quieta, 1 = fuera de cuadro)."""
    if sal <= 0: return img
    W, H = img.size; e = ease(sal); h2 = int(H * (1 + 0.4 * e)); cae = int(e * H)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if cae < H: out.alpha_composite(img.resize((W, h2)).crop((0, 0, W, H - cae)), (0, cae))
    return out
