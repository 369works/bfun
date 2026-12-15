#!/usr/bin/env python3
"""marca.py — identidad B FUN para nuggets 9:16, sacada del manual creativo (Dirección creativa + Nuggets, dic 2026).

Del manual (colores medidos en los PDF): fondo azul noche #10232C, verde agua del símbolo #9BD5C5, crema del ojo #E3BC86,
gris verdoso #A8BDB9. Símbolo «Todo está conectado»: tres anillos concéntricos atravesados por una línea. Textos del
manual en Helvetica (aquí Liberation Sans, misma métrica) y rótulos en mayúsculas con serifa (Times → Liberation Serif).
Regla de nuggets (manual, punto 13): sin intro institucional al inicio; firma final breve o llamada al episodio completo.

  python3 marca.py sello  DURACION salida.mov   → capa transparente: el símbolo se dibuja arriba (1 s) y vuela a la
                                                  esquina superior derecha, donde queda girando la línea (1 vuelta/10 s)
  python3 marca.py cierre salida.mp4 --titulo "Luz y Sombra" --invitado "con Ítalo" [--donde "Enlace en el perfil"]
                                                → tarjeta final de 3,5 s: «Mira el episodio completo», símbolo, B FUN y tagline
Dibujo con supermuestreo ×3 y posiciones en coma flotante: el movimiento es subpíxel (sin temblor)."""
import argparse, math, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
NOCHE, AGUA, CREMA, GRIS, BLANCO = (16, 35, 44), (155, 213, 197), (227, 188, 134), (168, 189, 185), (255, 255, 255)
W, H, FPS, SS = 1080, 1920, 30, 3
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
def texto(d, y, s, f, color, alfa, esp=0):
    capa = Image.new("RGBA", d.im.size if False else d._image.size, (0, 0, 0, 0)); d0 = d; d = ImageDraw.Draw(capa)
    if esp:   # mayúsculas espaciadas (rótulos del manual)
        anchos = [d.textlength(c, font=f) for c in s]; tot = sum(anchos) + esp * SS * (len(s) - 1); x = (W * SS - tot) / 2
        for c, w in zip(s, anchos): d.text((x, y * SS), c, font=f, fill=color + (alfa,)); x += w + esp * SS
    else:
        w = d.textlength(s, font=f); d.text(((W * SS - w) / 2, y * SS), s, font=f, fill=color + (alfa,))
    d0._image.alpha_composite(capa)   # mezcla real: el texto que aparece se funde, no se oscurece
def cierre(out, titulo, invitado, donde, dur=3.5):
    tmp = tempfile.mkdtemp(); n = int(dur * FPS)
    f1, f2, f3, f4, f5 = fuente("LiberationSerif-Regular.ttf", 38), fuente("LiberationSans-Bold.ttf", 96), fuente("LiberationSans-Regular.ttf", 46), \
        fuente("LiberationSans-Bold.ttf", 42), fuente("LiberationSerif-Italic.ttf", 40)
    for i in range(n):
        t = i / FPS; im = Image.new("RGBA", (W * SS, H * SS), NOCHE + (255,)); d = ImageDraw.Draw(im)
        simbolo(d, W / 2, 640, 170, 2 * math.pi * t / 10, ease(t / 0.8))
        def bloque(t0, y, s, f, c, esp=0):
            p = ease((t - t0) / 0.45); texto(d, y + 24 * (1 - p), s, f, c, int(255 * p), esp)
        bloque(0.45, 905, "MIRA EL EPISODIO COMPLETO", f1, CREMA, 9)
        bloque(0.60, 975, titulo, f2, BLANCO)
        bloque(0.75, 1100, invitado, f3, GRIS)
        bloque(1.00, 1230, donde, f4, AGUA)
        bloque(1.30, 1560, "B FUN", fuente("LiberationSans-Bold.ttf", 54), BLANCO, 14)
        bloque(1.45, 1640, "Wake up. Have fun.", f5, CREMA)
        fin = ease((t - (dur - 0.35)) / 0.35)                      # fundido a negro al final
        if fin > 0: im = Image.alpha_composite(im, Image.new("RGBA", im.size, (0, 0, 0, int(255 * fin))))
        bajar(im).convert("RGB").save(f"{tmp}/{i:05d}.png")
    video(tmp, n, out, alfa=False)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("modo", choices=["sello", "cierre"]); ap.add_argument("args", nargs="+")
    ap.add_argument("--titulo", default="Luz y Sombra"); ap.add_argument("--invitado", default="con Ítalo")
    ap.add_argument("--donde", default="Enlace en el perfil"); a = ap.parse_args()
    if a.modo == "sello": sello(float(a.args[0]), a.args[1])
    else: cierre(a.args[0], a.titulo, a.invitado, a.donde)
