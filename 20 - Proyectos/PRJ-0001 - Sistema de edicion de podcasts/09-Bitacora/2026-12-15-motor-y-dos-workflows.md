---
uid: "20261215-0234"
type: journal
status: active
created: "2026-12-15"
updated: "2026-12-15"
tags: [bitacora, motor, workflows, boveda]
client: "B-Fun (Babel)"
confidentiality: client
pid: "PRJ-0001"
---

# 2026-12-15 — Motor de transcripción, dos workflows y bóveda

*(Horas en hora de Colombia.)*

**19:18 (14 dic) – 19:23.** Santi sube el episodio completo a Drive («PODCAST ITALO»). Solo había 4 clips cortos de ITALO; el resto, archivos «._» de 4 KB ([[CTX-aprendizajes]] A2). Con esos clips se probó el motor con material real: bajada, audio, proxy, reloj común y transcripción. Paso a paso en el doc «B-Fun: motor para detectar momentos polémicos» (https://claude.ai/artifact/MbVzvMcZYPaikAxSUzzvNK).

**23:59 – 00:10.** Santi decide un video por cámara para el demo y fija las reglas del día ([[CTX-reglas-firmes]] 3 a 10):
- Transcripción tremendamente eficiente, solo audio desde Drive, relacionando textos → [[ADR-0001-solo-audio-desde-drive]]. Resultado: 8 clips en 2 min.
- Dos workflows, NARRATIVO y POLÉMICO, con clasificación por tipo de polémica → [[ADR-0004-dos-workflows]].
- Predecir desde el texto y el ritmo del audio; caras solo en los candidatos → [[ADR-0002-caras-solo-en-candidatos]].
- Demo sin overkill, render propio → [[ADR-0003-demo-render-propio]].
- Cobertura medida: 3 cámaras solo 10 min; 36,7 min solo MEL → [[BLK-0001-cobertura-camaras]].

**00:26.** Santi crea el repo `369works/bfun` para el proyecto.

**00:27.** Santi pide la bóveda «bien hecha»: es el entregable del día y el aprendizaje del proyecto; «lo aprendido es el valor de 369works en el tiempo», todo replicable y cada funcionalidad reutilizable documentada → [[CTX-capacidades-reutilizables]], [[CTX-aprendizajes]], [[RUN-procesar-episodio]].

**00:36. Resultados de los dos workflows** → [[CTX-resultados-piloto]] (doc: https://claude.ai/artifact/QuuJVHzaFF3T5vgzmX1ESm).
- Audio de 8 tomas (~7 GB) sacado desde Drive en 2 min 12 s; faster-whisper medium más rápido que tiempo real; sincronía por audio con confianza 3,9 a 4,6.
- Hilo narrativo de 14 bloques; guion del capítulo de 4:40 en 17 piezas; 12 polémicas en 6 tipos; top 5 virales de 34 a 41 s.
- Decisión que propone el hilo narrativo: subir GENERAL e ITALO de 11:08 a 11:46, porque el clímax y 4 de las 5 virales están ahí y la cámara MEL no muestra a Italo ([[BLK-0001-cobertura-camaras]]). La viral 5 se puede montar ya con 3 cámaras.
- Aprendizajes A12 a A18 en [[CTX-aprendizajes]].

**00:40.** Scripts mudados a `motor/` (PR #2 de este repo); nuevo `subtitulos.py` y zoom «punch» en `render.py`. Drive bloqueó por cuota las 3 tomas largas (A19).

**10:10.** Drive sigue bloqueado por cuota en IMG_8554, IMG_5640 e IMG_0007. Se le entregó a Santi la guía de cortes segundo a segundo, 4 cuadros de muestra y la lista exacta de lo que hay que subir: copias de esas 3 tomas, más GENERAL e ITALO de 11:08 a 11:46, en una carpeta pública con nombre `IMG_xxxx_CAMARA_X`. El render arranca cuando lleguen.

**Sigue.** Montaje del capítulo y de la viral con las cámaras disponibles; mudanza de los scripts a `motor/` en este repo.

## 🔗 Relacionado
- [[_index]]
- [[PRJ-0001]]
