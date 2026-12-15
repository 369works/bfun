#!/usr/bin/env python3
"""ingesta.py — trae los RAW desde una carpeta de Google Drive compartida por enlace, sin guardar los 4K.

Uso:
  python3 ingesta.py --camara GENERAL=<id_carpeta> --camara ITALO=<id_carpeta> --camara MEL=<id_carpeta> \
                     --out trabajo/ [--proxy 960] [--solo-audio]

Por cada archivo de video (se saltan los «._» de macOS):
  1. Lo baja por el enlace público (medido 14 dic: ~20 MB/s; un iPhone 4K HEVC 1 h ≈ 10,5 GB ≈ 9 min).
  2. Saca audio WAV 16 kHz mono (para transcribir y sincronizar) y un proxy H.264 de PROXY px de ancho,
     30 fps (para caras.py y para revisar). El original se borra al terminar: no se llena el disco.
  3. Anota en manifiesto.json: cámara, nombre, id de Drive, duración, creation_time (reloj del iPhone, 1 s).
Si un archivo ya está en el manifiesto con sus salidas, se salta (se puede relanzar cuando suban más).
El montaje final vuelve a bajar SOLO los archivos que tienen planos elegidos (render a 1080 desde el 4K).
"""
import argparse, json, os, re, subprocess, sys, urllib.request

def listar(carpeta):
    html = urllib.request.urlopen(f"https://drive.google.com/embeddedfolderview?id={carpeta}").read().decode("utf-8", "ignore")
    pares = re.findall(r'file/d/([A-Za-z0-9_-]+).*?flip-entry-title">([^<]+)<', html, re.S)
    return [(i, n.strip()) for i, n in pares if not n.startswith("._") and re.search(r"\.(mov|mp4|m4v|mxf)$", n, re.I)]

def probe(path):
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags=creation_time",
                                   "-of", "json", path], capture_output=True, text=True).stdout)
    return float(d["format"]["duration"]), d["format"].get("tags", {}).get("creation_time")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--camara", action="append", required=True, help="NOMBRE=id_carpeta_drive")
    ap.add_argument("--out", required=True); ap.add_argument("--proxy", type=int, default=960)
    ap.add_argument("--solo-audio", action="store_true")
    ap.add_argument("--conservar", action="store_true", help="guarda el original (para el render final sin volver a bajar)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    man_p = os.path.join(a.out, "manifiesto.json")
    man = json.load(open(man_p)) if os.path.exists(man_p) else {"archivos": []}
    hechos = {f["id"] for f in man["archivos"]}
    for cam, carpeta in (c.split("=", 1) for c in a.camara):
        d = os.path.join(a.out, cam); os.makedirs(d, exist_ok=True)
        for fid, nombre in listar(carpeta):
            if fid in hechos: continue
            base = os.path.join(d, os.path.splitext(nombre)[0])
            tmp = base + ".orig"
            print(f"{cam}/{nombre}: bajando…", file=sys.stderr)
            r = subprocess.run(["curl", "-sSfL", "-o", tmp, "-w", "%{size_download} %{speed_download}",
                                f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"],
                               capture_output=True, text=True)
            if r.returncode: print("  falló la descarga:", r.stderr.strip(), file=sys.stderr); continue
            dur, ct = probe(tmp)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-vn", "-ac", "1", "-ar", "16000", base + ".wav"], check=True)
            if not a.solo_audio:
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-an", "-vf", f"scale={a.proxy}:-2,fps=30",
                                "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", base + "_proxy.mp4"], check=True)
            if a.conservar: os.rename(tmp, base + os.path.splitext(nombre)[1].lower())
            else: os.remove(tmp)
            man["archivos"].append({"camara": cam, "nombre": nombre, "id": fid, "duracion": round(dur, 3), "creation_time": ct,
                                    "wav": base + ".wav", "original": base + os.path.splitext(nombre)[1].lower() if a.conservar else None, "proxy": None if a.solo_audio else base + "_proxy.mp4",
                                    "bytes": int(float(r.stdout.split()[0]))})
            json.dump(man, open(man_p, "w"), indent=1, ensure_ascii=False)
            print(f"  {dur/60:.1f} min, {int(float(r.stdout.split()[0]))/1e9:.2f} GB a {float(r.stdout.split()[1])/1e6:.0f} MB/s", file=sys.stderr)
    print(len(man["archivos"]), "archivos en", man_p)

if __name__ == "__main__":
    main()
