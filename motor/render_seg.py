#!/usr/bin/env python3
"""render.py — arma el corte limpio desde la lista de planos (edl.json) con ffmpeg.

Uso: python3 render.py edl.json --audio master.wav --formato 9:16|16:9 --out corte.mp4
                       [--encuadre encuadre.json] [--fps 30]
- El audio sale SIEMPRE del master (reloj común), nunca del de cada cámara: no hay saltos.
- 9:16: recorte vertical centrado en la cara (encuadre.json: {"A": 0.42, ...} = centro x 0..1 por cámara;
  si no existe, usa el centro). 16:9: cuadro completo.
- "zoom": "push-in" = acercamiento lento del 100 % al 108 % en el plano; "punch" = zoom de golpe al 115 %; "cara" = primer plano de expresión al 140 % (16:9)
  (recorte más chico, centrado en la cara; con fuente 4K no se agranda la imagen).
- "archivo" puede ser una URL de Drive: el plano se baja solo en su tramo (seek HTTP). Si hay proxy con CA
  propia, ponla en la variable BFUN_CA (ruta del certificado).
- Salida: 1080x1920 o 1920x1080, 30 fps, H.264 crf 17, AAC 320k. Subtítulos y gráficos los pone el motor
  después (este es el corte limpio de la versión «sin texto» que pide el cliente).
"""
import argparse, json, os, subprocess, tempfile
ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("--audio", required=True)
ap.add_argument("--formato", default="9:16"); ap.add_argument("--out", required=True)
ap.add_argument("--encuadre"); ap.add_argument("--convertir-hdr", action="store_true", help="LUT HLG→SDR (apagada: el look aprobado por Santi es el de la v3, píxeles tal cual + etiqueta bt709)"); ap.add_argument("--fps", type=int, default=30); a = ap.parse_args()
# COLOR (regla firme, 15 dic): los iPhone graban en HDR (HLG, BT.2020, 10 bits). Sin convertir, el video normal sale con la piel
# rosada y quemada. Cada fuente HDR pasa por luts/hlg2020_a_sdr709.cube (HLG → lineal a 203 nits → BT.709 → tonemap mobius,
# hecho con zscale y verificado contra él: diferencia media 2,5/255) y la salida se marca BT.709. El LUT funciona en
# cualquier ffmpeg, también sin zscale (el del Mac).
LUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "luts", "hlg2020_a_sdr709.cube")
_hdr = {}
def es_hdr(f):
    if f not in _hdr:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                            "-of", "csv=p=0", f], capture_output=True, text=True)
        _hdr[f] = r.stdout.strip().split(",")[0] in ("arib-std-b67", "smpte2084")
    return _hdr[f]
COLOR709 = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
W, H = (1080, 1920) if a.formato == "9:16" else (1920, 1080)
enc = json.load(open(a.encuadre)) if a.encuadre else {}
tmp = os.environ.get("SEGDIR") or tempfile.mkdtemp(); os.makedirs(tmp, exist_ok=True); SOLO = os.environ.get("SOLO"); lista = []; t_audio = []
T_ACUM, F_ACUM = 0.0, 0   # reloj acumulado: los cuadros de cada plano salen de él, así el video no se atrasa frente al audio
for e in json.load(open(a.edl)):
    for i, p in enumerate(e["planos"]):
        d = p["src_fin"] - p["src_ini"]; T_ACUM += d; n = int(round(T_ACUM * a.fps)) - F_ACUM
        if n < 1: continue
        F_ACUM += n
        cx = enc.get(p["cam"], 0.5)
        r = "9/16" if a.formato == "9:16" else "16/9"
        # "cara": primer plano de expresión (1,4x en 16:9 desde 4K; en 9:16 se limita a 1,15x para no escalar hacia arriba)
        zoom = p.get("zoom"); suave = zoom in ("push-in", "cara-in", True); golpe = zoom == "golpe"
        zf = {"punch": 1.15, "cara": 1.4 if a.formato == "16:9" else 1.15}.get("cara" if zoom == "cara-in" else zoom, 1)
        cw, ch = f"min(iw\\,ih*{r})/{zf}", f"min(ih\\,iw/({r}))/{zf}"
        crop = f"crop={cw}:{ch}:max(0\\,min(iw-{cw}\\,iw*{cx}-{cw}/2)):(ih-{ch})*{0.3 if zf > 1 else 0.5}"
        # acercamiento suave SUBPÍXEL: perspective (interpolación cúbica) sobre el recorte en 4K, antes de reducir.
        # No usar zoompan: redondea la posición a píxeles enteros y la toma tiembla (medido: 1,3 px de temblor vs 0,02).
        Z = f"(1+{0.08 if a.formato == '16:9' else 0.05}*in/{max(n - 1, 1)})"
        z = (f",perspective=x0='W/2-W/2/{Z}':y0='H/2-H/2/{Z}':x1='W/2+W/2/{Z}':y1='H/2-H/2/{Z}':"
             f"x2='W/2-W/2/{Z}':y2='H/2+H/2/{Z}':x3='W/2+W/2/{Z}':y3='H/2+H/2/{Z}':interpolation=cubic:eval=frame") if suave else ""
        if golpe:  # zoom tipo editor: de plano medio a primer plano en 0,3 s con curva suave, luego quieto
            K = 1.4 if a.formato == "16:9" else 1.15; q = "min(in/9,1)"
            Z = f"(1+{K - 1}*{q}*{q}*(3-2*{q}))"
            # centro del zoom en la cara: x según el encuadre de la cámara dentro del recorte, y al 35 % de la altura
            fx = 0.5 if a.formato == "9:16" else cx; fy = 0.35
            X0, X1 = f"(W*{fx}-W*{fx}/{Z})", f"(W*{fx}+W*{1 - fx}/{Z})"; Y0, Y1 = f"(H*{fy}-H*{fy}/{Z})", f"(H*{fy}+H*{1 - fy}/{Z})"
            z = (f",perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y1}':x3='{X1}':y3='{Y1}':interpolation=cubic:eval=frame")
        f = os.path.join(tmp, f"{len(lista):04d}.mp4")
        if SOLO is not None and (SOLO == "fin" or int(SOLO) != len(lista)):
            lista.append(f); continue
        net = ["-ca_file", os.environ["BFUN_CA"]] if p["archivo"].startswith("http") and os.environ.get("BFUN_CA") else []
        for intento in range(4):  # por URL un tramo puede cortarse: se verifica que salgan todos los cuadros
            subprocess.run(["ffmpeg", "-v", "error", "-y", *net, "-ss", str(p["src_ini"]), "-i", p["archivo"],
                            "-frames:v", str(n), "-an", "-vf",
                            (f"fps={a.fps}," + (f"scale=in_color_matrix=bt2020:in_range=tv,format=gbrp16le,lut3d='{LUT}':interp=tetrahedral," if (a.convertir_hdr and es_hdr(p["archivo"])) else "")
                             + f"{crop}{z},scale={W}:{H}:flags=lanczos" + (":out_color_matrix=bt709:out_range=tv" if (a.convertir_hdr and es_hdr(p["archivo"])) else "") + ",format=yuv420p,setsar=1,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"),  # marca bt709 en cada cuadro (si no, hereda HLG del iPhone)
                            *COLOR709, "-c:v", "libx264", "-crf", "14",
                            "-preset", "fast", "-pix_fmt", "yuv420p", f], check=False)
            r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                                "stream=nb_read_frames", "-of", "csv=p=0", f], capture_output=True, text=True)
            k = r.stdout.strip().split(",")[0].strip()  # ffprobe puede añadir campos extra (p. ej. iPhone: «52,»)
            if k.isdigit() and int(k) >= n - 1: break
        else:
            raise SystemExit(f"plano incompleto: {p['cam']} {p['src_ini']}–{p['src_fin']} ({r.stdout.strip()} de {n} cuadros)")
        lista.append(f)
    for x, y in zip(e["planos"], e["planos"][1:]):   # el audio va por segmento: un hueco entre planos desfasa la imagen
        if abs(y["ini"] - x["fin"]) > 0.02: raise SystemExit(f"hueco entre planos {x['fin']}–{y['ini']}: ciérralo (pulir_edl.py)")
    t_audio.append((e["planos"][0]["ini"], e["planos"][-1]["fin"]))
if SOLO not in (None, "fin"): raise SystemExit(0)
open(os.path.join(tmp, "l.txt"), "w").write("".join(f"file '{x}'\n" for x in lista))
af = "".join(f"[0:a]atrim={s}:{f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={f - s - 0.02:.3f}:d=0.02[a{i}];"
             for i, (s, f) in enumerate(t_audio))
af += "".join(f"[a{i}]" for i in range(len(t_audio))) + f"concat=n={len(t_audio)}:v=0:a=1,loudnorm=I=-14:TP=-1:LRA=11[a]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.audio, "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"),
                "-filter_complex", af, "-map", "1:v", "-vf", "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv", "-map", "[a]", "-c:v", "libx264", "-crf", "17", "-preset", "slow",
                "-pix_fmt", "yuv420p", *COLOR709, "-r", str(a.fps), "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", a.out], check=True)
print("->", a.out)
