#!/usr/bin/env python3
"""caras.py — mide la reacción de cada cara en una cámara del podcast (gratis, CPU).

Uso:
  python3 caras.py CAMARA.mp4 --out caras_cam1.json [--fps 4] [--modelo face_landmarker.task]
                  [--offset 0.0] [--desde S] [--hasta S]

Qué hace:
  - Saca FPS cuadros por segundo (ffmpeg, 640 px de ancho para que vaya rápido).
  - MediaPipe Face Landmarker: 52 medidas de la cara (cejas, ojos, boca, sonrisa,
    mandíbula) y la pose de la cabeza, por cada cara del cuadro.
  - La línea base de cada cara es su mediana en todo el tramo. La «reacción» de un
    cuadro es cuánto se aleja de su propia cara neutra (no compara personas entre sí).
  - Suaviza a ventanas de 0,5 s y marca picos (z >= 2 sobre su propia serie).

Sale un JSON con:
  serie: [{t, caras:[{x, reaccion, sonrisa, cejas, boca, giro}]}]   (t en el reloj común si se da --offset)
  picos: [{t, cara, reaccion, tipo}]  tipo = sonrisa | sorpresa | ceño | boca | giro
El modelo se baja de:
  https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
"""
import argparse, json, subprocess, sys
import numpy as np

def frames(path, fps, desde, hasta, w=640):
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True)
    W, H = map(int, probe.stdout.strip().split(",")[:2])
    h = int(round(H * w / W / 2) * 2)
    cmd = ["ffmpeg", "-v", "error"]
    if desde: cmd += ["-ss", str(desde)]
    cmd += ["-i", path]
    if hasta: cmd += ["-t", str(hasta - (desde or 0))]
    cmd += ["-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = w * h * 3
    i = 0
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n: break
        yield (desde or 0) + i / fps, np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        i += 1

GRUPOS = {
    "sonrisa": ["mouthSmileLeft", "mouthSmileRight", "cheekSquintLeft", "cheekSquintRight"],
    "cejas":   ["browInnerUp", "browOuterUpLeft", "browOuterUpRight"],
    "ceño":    ["browDownLeft", "browDownRight", "noseSneerLeft", "noseSneerRight"],
    "boca":    ["jawOpen", "mouthFunnel", "mouthPucker", "mouthPressLeft", "mouthPressRight"],
    "ojos":    ["eyeWideLeft", "eyeWideRight", "eyeSquintLeft", "eyeSquintRight"],
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=float, default=4); ap.add_argument("--modelo", default="face_landmarker.task")
    ap.add_argument("--offset", type=float, default=0.0, help="segundos a sumar para pasar al reloj común")
    ap.add_argument("--desde", type=float); ap.add_argument("--hasta", type=float)
    ap.add_argument("--max-caras", type=int, default=2)
    a = ap.parse_args()

    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=a.modelo), running_mode=vision.RunningMode.VIDEO,
        num_faces=a.max_caras, output_face_blendshapes=True, output_facial_transformation_matrixes=True))

    filas = []  # (t, slot, x, vector, yaw, pitch)
    for t, img in frames(a.video, a.fps, a.desde, a.hasta):
        r = det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(img)), int(t * 1000))
        for k, lm in enumerate(r.face_landmarks or []):
            x = float(np.mean([p.x for p in lm]))
            bs = {c.category_name: c.score for c in r.face_blendshapes[k]}
            m = np.array(r.facial_transformation_matrixes[k])
            yaw = float(np.degrees(np.arctan2(m[0, 2], m[2, 2]))); pitch = float(np.degrees(np.arcsin(-m[1, 2])))
            filas.append((t, x, bs, yaw, pitch))
        if len(filas) and int(t * a.fps) % (60 * a.fps) == 0:
            print(f"{t:7.0f} s", file=sys.stderr)

    det.close()
    if not filas:
        json.dump({"video": a.video, "serie": [], "picos": [], "aviso": "sin caras"}, open(a.out, "w")); return
    # Asignar cara por posición horizontal (en un podcast cada persona tiene su lugar en el cuadro).
    xs = np.array([f[1] for f in filas])
    centros = sorted(np.percentile(xs, [25, 75])) if a.max_caras > 1 and xs.std() > 0.12 else [float(np.median(xs))]
    nombres = sorted({n for f in filas for n in f[2]})
    por_cara = {}
    for t, x, bs, yaw, pitch in filas:
        slot = int(np.argmin([abs(x - c) for c in centros]))
        por_cara.setdefault(slot, []).append((t, x, bs, yaw, pitch))

    serie, picos = {}, []
    for slot, fs in por_cara.items():
        V = np.array([[f[2].get(n, 0) for n in nombres] for f in fs])
        pose = np.array([[f[3], f[4]] for f in fs])
        base, base_pose = np.median(V, 0), np.median(pose, 0)
        dev = np.abs(V - base).sum(1)
        giro = np.abs(pose - base_pose).sum(1) / 30.0
        reac = dev + 0.5 * giro
        win = max(1, int(round(a.fps / 2)))
        reac_s = np.convolve(reac, np.ones(win) / win, mode="same")
        mu, sd = reac_s.mean(), reac_s.std() + 1e-6
        z = (reac_s - mu) / sd
        g = {k: np.array([[f[2].get(n, 0) for n in v] for f in fs]).mean(1) - np.median(np.array([[f[2].get(n, 0) for n in v] for f in fs]).mean(1)) for k, v in GRUPOS.items()}
        for i, f in enumerate(fs):
            t = round(f[0] + a.offset, 2)
            serie.setdefault(t, []).append({"cara": slot, "x": round(f[1], 3), "reaccion": round(float(z[i]), 2),
                                            "sonrisa": round(float(g["sonrisa"][i]), 3), "cejas": round(float(g["cejas"][i]), 3),
                                            "ceño": round(float(g["ceño"][i]), 3), "boca": round(float(g["boca"][i]), 3),
                                            "giro": round(float(giro[i]), 3)})
        # picos: máximos locales con z>=2, separados >=1,5 s
        orden = np.argsort(-z); usados = []
        for i in orden:
            if z[i] < 2: break
            t = fs[i][0]
            if any(abs(t - u) < 1.5 for u in usados): continue
            usados.append(t)
            tipo = max(["sonrisa", "cejas", "ceño", "boca"], key=lambda k: g[k][i])
            if giro[i] > dev[i]: tipo = "giro"
            picos.append({"t": round(t + a.offset, 2), "cara": slot, "reaccion": round(float(z[i]), 2),
                          "tipo": {"cejas": "sorpresa"}.get(tipo, tipo)})
    out = {"video": a.video, "fps": a.fps, "offset": a.offset, "caras": len(por_cara),
           "serie": [{"t": t, "caras": c} for t, c in sorted(serie.items())],
           "picos": sorted(picos, key=lambda p: p["t"])}
    json.dump(out, open(a.out, "w"), ensure_ascii=False)
    print(f"{len(out['serie'])} cuadros, {len(por_cara)} caras, {len(picos)} picos -> {a.out}", file=sys.stderr)

if __name__ == "__main__":
    main()
