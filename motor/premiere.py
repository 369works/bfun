#!/usr/bin/env python3
"""premiere.py — exporta la lista de planos (edl.json de camaras.py) como secuencia XML para Premiere.

Uso: python3 premiere.py edl.json --nombre "B-Fun capitulo v1" --audio-archivo IMG_0009_CAMARA_MEL.MOV \
                         [--audio-offset 0] [--fps 30] [--ancho 1920 --alto 1080] --out capitulo.xml

Formato Final Cut Pro 7 XML (xmeml v4), que Premiere importa con Archivo > Importar.
- V1: un clip por plano, apuntando al archivo ORIGINAL de cada cámara (4K). Premiere pide «vincular medios»
  la primera vez: se elige la carpeta con los MOV y vincula el resto solo por nombre.
- A1: el audio de una sola cámara (la de mejor sonido) en el reloj común, cortado en los mismos tramos,
  para que la voz no salte entre micrófonos. El editor puede cambiarlo por la pista de su grabadora.
- Los planos con "zoom": "push-in" llevan un marcador «ZOOM» (el editor aplica el keyframe de escala) y cada
  plano lleva en su comentario el porqué del corte (habla, reacción, arranque…).
"""
import argparse, json, os
from xml.sax.saxutils import escape

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("--nombre", default="B-Fun")
    ap.add_argument("--audio-archivo", required=True); ap.add_argument("--audio-offset", type=float, default=0.0)
    ap.add_argument("--fps", type=int, default=30); ap.add_argument("--ancho", type=int, default=1920)
    ap.add_argument("--alto", type=int, default=1080); ap.add_argument("--out", required=True)
    a = ap.parse_args(); F = a.fps
    planos = [p for e in json.load(open(a.edl)) for p in e["planos"]]
    files, vclips, aclips, t = {}, [], [], 0
    rate = f"<rate><timebase>{F}</timebase><ntsc>FALSE</ntsc></rate>"
    def fileref(path):
        nombre = os.path.basename(path)
        if nombre in files: return f'<file id="f{files[nombre]}"/>'
        files[nombre] = len(files) + 1
        return (f'<file id="f{files[nombre]}"><name>{escape(nombre)}</name><pathurl>file://localhost/{escape(nombre)}</pathurl>'
                f"{rate}<media><video><samplecharacteristics><width>3840</width><height>2160</height></samplecharacteristics></video>"
                f"<audio><channelcount>2</channelcount></audio></media></file>")
    for i, p in enumerate(planos):
        dur = int(round((p["fin"] - p["ini"]) * F))
        if dur < 1: continue
        vin = int(round(p["src_ini"] * F)); ain = int(round((p["ini"] - a.audio_offset) * F))
        nota = escape(p.get("por", ""))
        marc = f"<marker><name>ZOOM</name><comment>push-in lento 100→108 %</comment><in>{vin}</in><out>-1</out></marker>" if p.get("zoom") else ""
        vclips.append(f'<clipitem id="v{i}"><name>{escape(os.path.basename(p["archivo"]))}</name>{rate}<start>{t}</start><end>{t + dur}</end>'
                      f"<in>{vin}</in><out>{vin + dur}</out>{fileref(p['archivo'])}<comments><mastercomment1>{nota}</mastercomment1></comments>{marc}</clipitem>")
        aclips.append(f'<clipitem id="a{i}"><name>{escape(os.path.basename(a.audio_archivo))}</name>{rate}<start>{t}</start><end>{t + dur}</end>'
                      f"<in>{ain}</in><out>{ain + dur}</out>{fileref(a.audio_archivo)}<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack></clipitem>")
        t += dur
    xml = (f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><sequence id="seq1"><name>{escape(a.nombre)}</name>'
           f"<duration>{t}</duration>{rate}<media><video><format><samplecharacteristics>{rate}<width>{a.ancho}</width><height>{a.alto}</height>"
           f"<pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format><track>{''.join(vclips)}</track></video>"
           f"<audio><track>{''.join(aclips)}</track></audio></media></sequence></xmeml>\n")
    open(a.out, "w").write(xml)
    print(f"{len(vclips)} planos, {t / F:.1f} s -> {a.out}")

if __name__ == "__main__":
    main()
