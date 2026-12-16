#!/usr/bin/env python3
"""marca.py — identidad B FUN para nuggets 9:16, sacada del manual creativo (Dirección creativa + Nuggets, dic 2026).

Del manual (colores medidos en los PDF): fondo azul noche #10232C, verde agua del símbolo #9BD5C5, crema del ojo #E3BC86,
gris verdoso #A8BDB9. Símbolo «Todo está conectado»: tres anillos concéntricos atravesados por una línea. Textos del
manual en Helvetica (aquí Liberation Sans, misma métrica) y rótulos en mayúsculas con serifa (Times → Liberation Serif).
Regla de nuggets (manual, punto 13): sin intro institucional al inicio; firma final breve o llamada al episodio completo.

  python3 marca.py sello  DURACION salida.mov   → capa transparente: el símbolo se dibuja arriba (1 s) y vuela a la
                                                  esquina superior derecha, donde queda girando la línea (1 vuelta/10 s)
  python3 marca.py cierre salida.mp4 --titulo "Luz y Sombra" --invitado "con Ítalo" [--donde "Enlace en el perfil"]
                                                → tarjeta final de 4,5 s: ventana con las espirales naturales de la guía (galaxia→…→iris),
                                                  «Mira el episodio completo», botón «Ver episodio completo», B FUN y tagline
Dibujo con supermuestreo ×3 y posiciones en coma flotante: el movimiento es subpíxel (sin temblor)."""
import argparse, math, os, subprocess, tempfile
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter
NOCHE, AGUA, CREMA, GRIS, BLANCO = (16, 35, 44), (155, 213, 197), (227, 188, 134), (168, 189, 185), (255, 255, 255)
W, H, FPS, SS = 1080, 1920, 30, 3
CX = W / 2
F = "/usr/share/fonts/truetype/liberation/"
def fuente(n, t): return ImageFont.truetype(F + n, t * SS)
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def simbolo(d, cx, cy, r, ang, prog=1.0, alfa=255, grosor=None):
    """Tres anillos + línea. prog 0→1 dibuja los anillos como arcos crecientes y la línea desde el centro."""
    g = grosor or max(r * 0.085, 2.6) ; g *= SS; cx, cy, r = cx * SS, cy * SS, r * SS
    for k, f in enumerate((1.0, 0.64, 0.30)):
        p = ease((prog - k * 0.12) / 0.7)
        if p <= 0: continue
        rr = r * f; caja = [cx - rr, cy - rr, cx + rr, cy + rr]
        d.arc(caja, -90, -90 + 360 * p, fill=AGUA + (alfa,), width=int(round(g)))
    p = ease((prog - 0.3) / 0.7)
    if p > 0:
        L = r * 1.06 * p; dx, dy = math.cos(ang) * L, math.sin(ang) * L
        d.line([cx - dx, cy - dy, cx + dx, cy + dy], fill=BLANCO + (alfa,), width=int(round(g * 0.8)))
def lienzo(): return Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
def bajar(im): return im.resize((W, H), Image.LANCZOS)
def video(frames_dir, n, out, alfa=True, audio_dur=None):
    if alfa:
        cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{frames_dir}/%05d.png", "-c:v", "qtrle", "-pix_fmt", "argb", out]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{frames_dir}/%05d.png", "-f", "lavfi", "-i",
               f"anullsrc=r=48000:cl=stereo", "-t", f"{n / FPS:.3f}", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
ESQ = (W - 96, 300, 54)          # esquina: centro x, y y radio (zona segura de Reels/TikTok: bajo la barra superior)
ARR = (W - 190, 360, 120)        # dónde nace: arriba a la derecha, lejos de las caras (centradas en x≈540)
def sello(dur, out):
    """Intro de 1,1 s (nace y vuela a la esquina) + 10 s de giro en bucle, montados con ffmpeg."""
    tmp = tempfile.mkdtemp(); a, b = f"{tmp}/a", f"{tmp}/b"; os.makedirs(a); os.makedirs(b)
    n_in = int(1.1 * FPS)
    for i in range(n_in):
        t = i / FPS; im = lienzo(); d = ImageDraw.Draw(im)
        prog = ease(t / 0.55); m = ease((t - 0.55) / 0.55)
        cx = ARR[0] + (ESQ[0] - ARR[0]) * m; cy = ARR[1] + (ESQ[1] - ARR[1]) * m; r = ARR[2] + (ESQ[2] - ARR[2]) * m
        sombra = Image.new("RGBA", im.size, (0, 0, 0, 0)); simbolo(ImageDraw.Draw(sombra), cx, cy, r, 2 * math.pi * t / 10, prog, 120, r * 0.16)
        sombra = sombra.filter(ImageFilter.GaussianBlur(4 * SS)); px = sombra.split()[3]; sombra = Image.new("RGBA", im.size, NOCHE + (0,)); sombra.putalpha(px)
        im = Image.alpha_composite(sombra, im); simbolo(ImageDraw.Draw(im), cx, cy, r, 2 * math.pi * t / 10, prog)
        bajar(im).save(f"{a}/{i:05d}.png")
    # giro: cuadro pequeño en la esquina, 10 s = una vuelta (la línea es simétrica: 5 s ya cierran el bucle)
    S2 = 140; n_g = 5 * FPS
    for i in range(n_g):
        t = 1.1 + i / FPS; im = Image.new("RGBA", (S2 * SS, S2 * SS), (0, 0, 0, 0))
        sombra = Image.new("RGBA", im.size, (0, 0, 0, 0)); simbolo(ImageDraw.Draw(sombra), S2 / 2, S2 / 2, ESQ[2], 2 * math.pi * t / 10, 1, 120, ESQ[2] * 0.16)
        px = sombra.filter(ImageFilter.GaussianBlur(4 * SS)).split()[3]; sm = Image.new("RGBA", im.size, NOCHE + (0,)); sm.putalpha(px)
        im = Image.alpha_composite(sm, im); simbolo(ImageDraw.Draw(im), S2 / 2, S2 / 2, ESQ[2], 2 * math.pi * t / 10, 1)
        im.resize((S2, S2), Image.LANCZOS).save(f"{b}/{i:05d}.png")
    video(a, n_in, f"{tmp}/intro.mov"); video(b, n_g, f"{tmp}/giro.mov")
    x, y = int(ESQ[0] - S2 / 2), int(ESQ[1] - S2 / 2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black@0.0:s={W}x{H}:r={FPS}:d={dur:.3f},format=rgba",
                    "-i", f"{tmp}/intro.mov", "-stream_loop", "-1", "-i", f"{tmp}/giro.mov", "-filter_complex",
                    f"[2:v]setpts=PTS+1.1/TB[g];[0:v][1:v]overlay=eof_action=pass:format=auto[x];[x][g]overlay={x}:{y}:enable='gte(t,1.1)':format=auto:shortest=1,"
                    f"trim=duration={dur:.3f}", "-c:v", "qtrle", "-pix_fmt", "argb", out], check=True)
def texto(d, y, s, f, color, alfa, esp=0, hasta=None):
    capa = Image.new("RGBA", d.im.size if False else d._image.size, (0, 0, 0, 0)); d0 = d; d = ImageDraw.Draw(capa)
    if esp:   # mayúsculas espaciadas (rótulos del manual)
        anchos = [d.textlength(c, font=f) for c in s]; tot = sum(anchos) + esp * SS * (len(s) - 1); x = CX * SS - tot / 2
        for j, (c, w) in enumerate(zip(s, anchos)):
            if hasta is None or j < hasta: d.text((x, y * SS), c, font=f, fill=color + (alfa,))
            x += w + esp * SS
    else:
        w = d.textlength(s, font=f); d.text((CX * SS - w / 2, y * SS), s, font=f, fill=color + (alfa,))
    d0._image.alpha_composite(capa)   # mezcla real: el texto que aparece se funde, no se oscurece
def pastilla(d, cx, cy, w, h, prog_borde, prog_relleno, alfa, pulso=0.0):
    """Botón: borde verde agua que se dibuja, relleno que avanza como una barra de carga, triángulo de play."""
    x0, y0, x1, y1 = (cx - w / 2) * SS, (cy - h / 2) * SS, (cx + w / 2) * SS, (cy + h / 2) * SS; rad = h / 2 * SS
    if pulso > 0:   # onda que sale del botón y se desvanece
        e = 26 * pulso * SS; d.rounded_rectangle([x0 - e, y0 - e, x1 + e, y1 + e], radius=rad + e, outline=AGUA + (int(150 * (1 - pulso) * alfa / 255),), width=2 * SS)
    if prog_relleno > 0:
        capa = Image.new("RGBA", d._image.size, (0, 0, 0, 0)); dc = ImageDraw.Draw(capa)
        dc.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=AGUA + (int(255 * alfa / 255),))
        m = Image.new("L", capa.size, 0); ImageDraw.Draw(m).rectangle([x0, y0, x0 + (x1 - x0) * prog_relleno, y1], fill=255)
        capa.putalpha(Image.composite(capa.split()[3], m, m)); d._image.alpha_composite(capa)
    if prog_borde > 0: d.rounded_rectangle([x0, y0, x1, y1], radius=rad, outline=AGUA + (int(255 * min(prog_borde * 2, 1) * alfa / 255),), width=3 * SS)
REFS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "marca_refs")
def ventana_refs(dur_img=0.42, wv=864, hv=486):
    """Imágenes de la guía creativa («Correspondencias visuales»): espirales naturales en corte por coincidencia
    (galaxia → remolino → nautilus → anillos del árbol → huella → iris). Recorte central del 88 % (quita íconos de las capturas)."""
    ims = []
    for f in sorted(os.listdir(REFS)):
        im = Image.open(os.path.join(REFS, f)).convert("RGB"); w, h = im.size
        cw, ch = w * 0.88, w * 0.88 * hv / wv
        if ch > h * 0.88: ch = h * 0.88; cw = ch * wv / hv
        x0, y0 = (w - cw) / 2, (h - ch) / 2
        ims.append(im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((wv * SS, hv * SS), Image.LANCZOS).convert("RGBA"))
    mask = Image.new("L", (wv * SS, hv * SS), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, wv * SS - 1, hv * SS - 1], radius=30 * SS, fill=255)
    return ims, mask, wv, hv
def cierre(out, titulo, invitado, donde, dur=4.5):
    """Tarjeta final animada (entra con transición circular desde el video). 9:16: ventana arriba y texto abajo; 16:9: ventana a la izquierda y texto a la derecha."""
    global CX
    tmp = tempfile.mkdtemp(); n = int(dur * FPS)
    f1, f2, f3, f4, f5 = fuente("LiberationSerif-Regular.ttf", 36), fuente("LiberationSans-Bold.ttf", 100), fuente("LiberationSans-Regular.ttf", 46), \
        fuente("LiberationSans-Bold.ttf", 40), fuente("LiberationSerif-Italic.ttf", 40)
    kicker = "MIRA EL EPISODIO COMPLETO"
    ims, mask, wv, hv = ventana_refs()
    if W > H: VX, VY, CX, Y = W * 0.255, H / 2, W * 0.735, dict(k=300, ti=355, inv=485, b=640, bf=830, wk=905)
    else: VX, VY, CX, Y = W / 2, 560, W / 2, dict(k=880, ti=935, inv=1065, b=1245, bf=1470, wk=1548)
    BY = Y["b"]
    for i in range(n):
        t = i / FPS; im = Image.new("RGBA", (W * SS, H * SS), NOCHE + (255,)); d = ImageDraw.Draw(im)
        # ventana: se abre como el círculo del manual y pasa por las espirales naturales; termina en el ojo (el símbolo B FUN)
        ab = ease((t - 0.05) / 0.5)
        if ab > 0:
            k = min(int(max(t - 0.05, 0) / 0.42), len(ims) - 1); x0, y0 = int((VX - wv / 2) * SS), int((VY - hv / 2) * SS)
            m = mask.copy()
            if ab < 1:
                c = Image.new("L", m.size, 0); rr = ab * math.hypot(wv, hv) / 2 * SS
                ImageDraw.Draw(c).ellipse([wv * SS / 2 - rr, hv * SS / 2 - rr, wv * SS / 2 + rr, hv * SS / 2 + rr], fill=255)
                m = ImageChops.darker(m, c)
            im.paste(ims[k], (x0, y0), m)
            d.rounded_rectangle([x0, y0, x0 + wv * SS - 1, y0 + hv * SS - 1], radius=30 * SS, outline=AGUA + (int(200 * ab),), width=2 * SS)
        def bloque(t0, y, s, f, c, esp=0):
            p = ease((t - t0) / 0.45); texto(d, y + 28 * (1 - p), s, f, c, int(255 * p), esp)
        k = int(len(kicker) * ease((t - 0.45) / 0.6))                       # el rótulo se escribe letra por letra
        if k: texto(d, Y["k"], kicker, f1, CREMA, 255, 9, hasta=k)   # posiciones del rótulo completo: no se corre al escribirse
        bloque(0.70, Y["ti"], titulo, f2, BLANCO)
        bloque(0.85, Y["inv"], invitado, f3, GRIS)
        pb = ease((t - 1.05) / 0.4); pr = ease((t - 1.35) / 0.8); al = int(255 * pb)
        pul = ((t - 2.2) % 0.9) / 0.9 if t > 2.2 else 0
        pastilla(d, CX, BY, 740, 112, pb, pr, al, pul)
        if pb > 0:                                                              # play + texto del botón (cambia a oscuro al llenarse)
            col = NOCHE if pr > 0.55 else AGUA
            anchob = 36 + 24 + d.textlength("VER EPISODIO COMPLETO", font=f4) / SS; tx = CX - anchob / 2 + 18   # play + texto centrados en el botón
            d.polygon([((tx - 18) * SS, (BY - 22) * SS), ((tx - 18) * SS, (BY + 22) * SS), ((tx + 18) * SS, BY * SS)], fill=col + (al,))
            capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); dc = ImageDraw.Draw(capa)
            dc.text(((tx + 42) * SS, BY * SS), "VER EPISODIO COMPLETO", font=f4, fill=col + (al,), anchor="lm"); im.alpha_composite(capa)
        bloque(1.55, BY + 88, donde, fuente("LiberationSans-Regular.ttf", 38), GRIS)
        bloque(1.70, Y["bf"], "B FUN", fuente("LiberationSans-Bold.ttf", 54), BLANCO, 14)
        bloque(1.85, Y["wk"], "Wake up. Have fun.", f5, CREMA)
        fin = ease((t - (dur - 0.35)) / 0.35)
        if fin > 0: im = Image.alpha_composite(im, Image.new("RGBA", im.size, (0, 0, 0, int(255 * fin))))
        bajar(im).convert("RGB").save(f"{tmp}/{i:05d}.png")
    # sonido de firma: un acorde suave que despierta (sin clichés), −22 dB
    son = f"{tmp}/s.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    f"aevalsrc='0.07*(sin(2*PI*220*t)+0.7*sin(2*PI*330*t)+0.4*sin(2*PI*440*t))*min(t/0.6,1)*exp(-max(t-1.2,0)*1.1)':s=48000:d={dur}",
                    "-af", "aformat=channel_layouts=stereo,afade=t=out:st=" + f"{dur - 0.4}:d=0.4", son], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%05d.png", "-i", son, "-c:v", "libx264", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("modo", choices=["sello", "cierre"]); ap.add_argument("args", nargs="+")
    ap.add_argument("--titulo", default="Luz y Sombra"); ap.add_argument("--invitado", default="con Ítalo")
    ap.add_argument("--donde", default="Enlace en el perfil"); ap.add_argument("--formato", default="9:16"); a = ap.parse_args()
    if a.formato == "16:9": W, H = 1920, 1080
    if a.modo == "sello": sello(float(a.args[0]), a.args[1])
    else: cierre(a.args[0], a.titulo, a.invitado, a.donde)
