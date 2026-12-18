import json, re, subprocess
exec(open("hace_frases.py").read().split("FUNC =")[0])   # carga W corregido
toks = [x for x in W]; k = 0; out = []
for line in open("manual.txt", encoding="utf-8"):
    line = line.strip()
    if not line: continue
    n = len(line.split()); ws = []
    # empareja por número de palabras (las correcciones con varias palabras cuentan como varias)
    acc = 0; st = k
    while acc < n:
        acc += len(toks[k][2].split()); k += 1
    seg = toks[st:k]
    a = " ".join(x[2] for x in seg)
    if re.sub(r"\W", "", a.lower()) != re.sub(r"\W", "", line.lower()): print("DIFF:", line, "|", a)
    out.append([seg[0][0], seg[-1][1], line])
assert k == len(toks), (k, len(toks))
for i in range(len(out)):
    nxt = out[i + 1][0] if i + 1 < len(out) else 1e9
    out[i][0] = max(0, out[i][0] - 0.05)
    out[i][1] = nxt - 0.05 if nxt - out[i][1] < 1.2 else out[i][1] + 0.4
out[-1][1] = 275.43
json.dump(out, open("frases.json", "w"), ensure_ascii=False, indent=0)
print(len(out), "frases; más larga:", max(len(t) for _, _, t in out))
for a_, b_, t in out:
    if b_ - a_ < 0.6: print("corta", round(a_,2), round(b_,2), t)
