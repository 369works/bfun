#!/usr/bin/env python3
"""hilo.py — guion de montaje (paper edit) y compuerta del hilo narrativo, ANTES de renderizar.

Regla de Santi (16 dic): «estamos narrando una entrevista». El capítulo se lee primero como texto y solo se renderiza
si pasa esta compuerta:
  H1 frase completa al entrar: cada pieza empieza donde empieza una frase (la palabra anterior en el episodio cierra con . ? !
     o es otro hablante). Nada de «de eso», «esa medicina» sin antecedente.
  H2 frase completa al salir: cada pieza termina en . ? ! (o en la última palabra del turno de ese hablante).
  H3 puente: cuando el capítulo salta más de --salto s en el episodio y cambia de tema, la pieza nueva abre con una pregunta
     o un puente de la host (entrevista: pregunta → respuesta). Si abre el invitado, se marca.
  H4 tema claro: en los primeros --intro s después de la firma la host presenta el espacio, al invitado y el tema
     (deben aparecer las palabras de --tema y el nombre del invitado).
  H5 referencia colgada: una pieza que abre con «eso / esa / ese / esto / ahí / entonces / y / pero / también» se marca si la
     pieza anterior no es del mismo momento del episodio (< 2 s antes).
Uso: python3 hilo.py edl_cold.json edl_resto.json --palabras palabras_master.json --tema "muerte,bufo" --invitado Ítalo
Imprime el guion con los tiempos del capítulo y los avisos; termina con código 1 si hay avisos (compuerta)."""
import argparse, json, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("edls", nargs="+"); ap.add_argument("--palabras", required=True)
ap.add_argument("--tema", default=""); ap.add_argument("--invitado", default="Ítalo"); ap.add_argument("--host", default="Mel")
ap.add_argument("--salto", type=float, default=45); ap.add_argument("--intro", type=float, default=45); ap.add_argument("--firma", type=float, default=5)
a = ap.parse_args()
W = json.load(open(a.palabras)); FIN = re.compile(r"[.?!…]$"); REF = re.compile(r"^(eso|esa|ese|esto|esta|ahí|entonces|y|pero|también|pues|de)$", re.I)
def quien(w): return w[2] or a.host
def idx(t): return min(range(len(W)), key=lambda i: abs(W[i][0] - t))
piezas = []; t = 0.0
for k, f in enumerate(a.edls):
    for s in json.load(open(f)):
        i0, i1 = s["planos"][0]["ini"], s["planos"][-1]["fin"]
        ws = [i for i, w in enumerate(W) if w[0] >= i0 - 0.02 and w[0] < i1 - 0.05]
        if ws: piezas.append(dict(t=t, ini=i0, fin=i1, ws=ws, edl=k, ok=s.get("hilo_ok", [])))
        t += i1 - i0
    if k == 0 and len(a.edls) > 1: t += a.firma
avisos = []
for n, p in enumerate(piezas):
    w0, w1 = W[p["ws"][0]], W[p["ws"][-1]]; prev = W[p["ws"][0] - 1] if p["ws"][0] > 0 else None
    nxt = W[p["ws"][-1] + 1] if p["ws"][-1] + 1 < len(W) else None
    if prev and quien(prev) == quien(w0) and not FIN.search(prev[3]) and w0[0] - prev[1] < 0.8:
        avisos.append((p["t"], "H1", f"entra a mitad de frase: «…{prev[3]} | {w0[3]}…»", p["ok"]))
    if nxt and quien(nxt) == quien(w1) and not FIN.search(w1[3].rstrip("»\"")) and nxt[0] - w1[1] < 0.8:
        avisos.append((p["t"] + p["fin"] - p["ini"], "H2", f"sale a mitad de frase: «…{w1[3]} | {nxt[3]}…»", p["ok"]))
    if n > 0:
        q = piezas[n - 1]; salto = p["ini"] - q["fin"]
        if REF.match(w0[3].strip("¿¡,.")) and not (0 <= salto < 2):
            avisos.append((p["t"], "H5", f"abre con «{w0[3]}» sin la frase de antes", p["ok"]))
        if abs(salto) > a.salto and quien(w0) != a.host and q["edl"] == p["edl"]:
            avisos.append((p["t"], "H3", f"salto de {salto:+.0f} s en el episodio sin pregunta ni puente de {a.host}", p["ok"]))
if len(a.edls) > 1:
    t0 = min(p["t"] for p in piezas if p["edl"] == 1)
    txt = " ".join(W[i][3] for p in piezas if p["edl"] == 1 and p["t"] < t0 + a.intro for i in p["ws"]).lower()
    falta = [x for x in [a.invitado.lower(), *[x.strip().lower() for x in a.tema.split(",") if x.strip()]] if x and x not in txt]
    if falta: avisos.append((t0, "H4", f"la introducción no nombra: {', '.join(falta)}", []))
for p in piezas:   # guion
    cur = None; linea = []
    for i in p["ws"]:
        if quien(W[i]) != cur: cur = quien(W[i]); linea.append(f"\n        {cur.upper()}: ")
        linea.append(W[i][3] + " ")
    print(f"{int(p['t'] // 60)}:{p['t'] % 60:04.1f}  [episodio {p['ini']:.1f}–{p['fin']:.1f}]" + "".join(linea))
acept = [x for x in avisos if x[1] in x[3]]; avisos = [x for x in avisos if x[1] not in x[3]]
print(f"\n{len(avisos)} avisos ({len(acept)} aceptados a mano en el guion)")
for t, c, m, _ in sorted(avisos): print(f"  {int(t // 60)}:{t % 60:04.1f}  {c}  {m}")
sys.exit(1 if avisos else 0)
