---
uid: "20261215-0222"
type: component
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [componente, transcripcion, whisper]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
decided_in: "[[ADR-0001-solo-audio-desde-drive]]"
---

# CMP-whisper-local — Transcripción local con faster-whisper

- **Qué es:** faster-whisper (`WhisperModel`, CPU, `int8`), español, `word_timestamps=True`, filtro de voz (VAD) y `condition_on_previous_text=False` para que no arrastre errores.
- **Modelo:** `medium` por defecto (≈ 0,5x tiempo real en 4 núcleos: 1 h ≈ 30 min); `small` ≈ 0,15x para pruebas rápidas.
- **Costo:** 0. Alternativa paga con quién habla y marcas de risa: ElevenLabs Scribe, **solo con cotización y OK de Santi**.
- **Instalar:** `pip install faster-whisper`.
- **Script:** `motor/transcribe.py`. Salida: `{"segmentos":[{"ini","fin","texto","palabras":[{"ini","fin","p"}]}]}`.

## 🔗 Relacionado
- [[_index]]
- [[MOD-1-motor-transcripcion]]
