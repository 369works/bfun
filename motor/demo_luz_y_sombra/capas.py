#!/usr/bin/env python3
"""Genera capas transparentes (subtítulos caja + rótulos) para superponer en el Mac con overlay."""
import json, subprocess, os, re
S = os.path.dirname(os.path.abspath(__file__)); OUT = f"{S}/capas"; P = "/home/user/bfun/motor/demo_luz_y_sombra"
SUB = "/home/user/bfun/motor/subtitulos.py"; TR = [f"{S}/demo/tr_MEL_IMG_0007_voces.json", f"{S}/demo/tr_MEL_IMG_0009_voces.json:891"]
W = json.load(open(f"{S}/demo/palabras_master.json"))
def sh(*c): subprocess.run(c, check=True)
def dur(edl): return sum(p["fin"] - p["ini"] for s in json.load(open(edl)) for p in s["planos"])
CL = "muerte,liberación,medicina,bufo,pecado,condena,oscuridad,dios,guerra,sexual,renuncio,psicótico,amor,sombra"
trab = [("misa", "9:16", [TR[0]], "pecado,miedo,condena,oscuridad,apocalipsis,fuego", 3), ("ceremonias", "9:16", [TR[0]], "lucrarse,multitudinarias,cuidado,vulnerabilidad", 3),
        ("cold", "16:9", TR, CL, 4), ("resto", "16:9", TR, CL, 4)]
RT = [("bufo", "BUFO ALVARIUS (INCILIUS ALVARIUS)", "Sapo del desierto de Sonora. Su secreción contiene 5-MeO-DMT,\\Nun psicodélico de la familia de las triptaminas."),
      ("subjetivo", "TESTIMONIO PERSONAL", "Es la experiencia de Italo, no una recomendación\\Nni un resultado garantizado."),
      ("cardiovascular", "CONTRAINDICACIONES", "Las menciona el facilitador en la entrevista.\\NAnte cualquier duda, consulta a un profesional de salud.")]
def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
import sys
SOLO = sys.argv[1:]
for nom, fmt, tr, cl, mx in trab:
    if SOLO and nom not in SOLO: continue
    edl = f"{P}/edl_{nom}.json"; ass = f"{OUT}/{nom}.ass"
    sh("python3", SUB, edl, *tr, "--out", ass, "--formato", fmt, "--max", str(mx), "--estilo", "bfun", "--clave", cl, "--color", "E9C48C",
       "--voces", f"{S}/demo/palabras_master.json", "--nombres", "Italo=ÍTALO · INVITADO;Mel=MEL · HOST")
    if nom == "resto":
        t = 0; marcas = {}
        for s in json.load(open(edl)):
            for pl in s["planos"]:
                txt = " ".join(w[3] for w in W if w[0] >= pl["ini"] - 0.05 and w[1] <= pl["fin"] + 0.1).lower()
                for k, *_ in RT:
                    if k in txt and k not in marcas: marcas[k] = t
                t += pl["fin"] - pl["ini"]
        a = open(ass).read()
        a = re.sub(r"(Style: S,[^\n]*\n)", lambda m: m.group(1) + "Style: L,Inter Bold,34,&H00F0F5F5,&H00FFFFFF,&H64000000,&H8C2B2313,0,0,0,0,100,100,0,0,3,14,0,7,70,70,60,1\n", a, count=1)
        GR = json.load(open(f"{P}/capas/graficos_resto.json")) if os.path.exists(f"{P}/capas/graficos_resto.json") else []
        quita = {k for g in GR for k in g["quita_rotulos"]}
        def seg(x): h, m, sec = x.split(":"); return int(h) * 3600 + int(m) * 60 + float(sec)
        lin = a.split("\n")   # pantalla partida: los subtítulos van centrados en la mitad de quien habla (izquierda)
        for i, l in enumerate(lin):
            if l.startswith("Dialogue:"):
                c = l.split(",", 9); t0 = seg(c[1])
                if any(g["formato"] == "split" and g["ini"] - 0.05 <= t0 < g["fin"] for g in GR): c[6] = "1020"; lin[i] = ",".join(c)
        a = "\n".join(lin)
        for k, tit, cuerpo in RT:
            if k not in marcas or k in quita: continue   # rótulo de un tema que no está en este corte o que ya dice una gráfica
            a += f"Dialogue: 1,{ts(marcas[k]+1.0)},{ts(marcas[k]+7.5)},L,,0,0,0,,{tit}\\N{cuerpo}\n"
        open(ass, "w").write(a); print("rótulos", {k: round(v, 1) for k, v in marcas.items()})
    w, h = (1080, 1920) if fmt == "9:16" else (1920, 1080); d = dur(edl)
    sh("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black@0.0:s={w}x{h}:r=30:d={d:.3f},format=rgba",
       "-vf", f"ass={ass}:alpha=1,mpdecimate=hi=1:lo=1:frac=0", "-fps_mode", "vfr", "-c:v", "qtrle", "-pix_fmt", "argb", f"{P}/capas/{nom}_v.mov")
    print(nom, f"{d:.2f}s", os.path.getsize(f"{P}/capas/{nom}_v.mov") // 1024, "KB")
