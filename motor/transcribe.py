#!/usr/bin/env python3
"""transcribe.py — transcripción local gratis, palabra por palabra (faster-whisper).

Uso: python3 transcribe.py AUDIO_O_VIDEO --out transcripcion.json [--modelo medium] [--idioma es]

Sale: {"segmentos":[{"ini","fin","texto","palabras":[{"ini","fin","p"}]}]}
Quién habla: lo pone voces.py (volumen por micrófono) o Scribe de ElevenLabs si se aprueba.
En CPU de 4 núcleos: modelo small ≈ 0,15x tiempo real; medium ≈ 0,5x (1 h de podcast ≈ 30 min).
"""
import argparse, json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("audio"); ap.add_argument("--out", required=True)
ap.add_argument("--modelo", default="medium"); ap.add_argument("--idioma", default="es")
a = ap.parse_args()
import os
m = WhisperModel(a.modelo, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.audio, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True).stdout
segs, info = m.transcribe(np.frombuffer(pcm, np.float32), language=a.idioma, word_timestamps=True, vad_filter=True,
                          condition_on_previous_text=False)
out = []
for s in segs:
    out.append({"ini": round(s.start, 2), "fin": round(s.end, 2), "texto": s.text.strip(),
                "palabras": [{"ini": round(w.start, 2), "fin": round(w.end, 2), "p": w.word.strip()} for w in (s.words or [])]})
    print(f"[{s.start:7.1f}] {s.text.strip()[:90]}", file=sys.stderr)
json.dump({"audio": a.audio, "modelo": a.modelo, "duracion": info.duration, "segmentos": out}, open(a.out, "w"), ensure_ascii=False)
