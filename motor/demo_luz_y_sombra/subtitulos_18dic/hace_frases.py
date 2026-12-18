import json, re
w = json.load(open("/home/user/work/chk/cap_words.json")); O = 36.267
fix = {151: "meditadora", 150: None, 170: "tu", 171: None, 195: "y", 196: "escuchaba el",
       383: "al bufo Alvarius", 436: "voy", 438: None, 439: None, 533: "trascendí", 534: None, 568: "porque"}
W = []
for i, (s, e, t) in enumerate(w):
    if s < O - 0.3: continue
    t = t.strip()
    if i in fix:
        if fix[i] is None: continue
        t = fix[i] + (t[-1] if t[-1] in ",.?" else "")
    W.append([s - O, e - O, t])
FUNC = set("de la el los las que a un una y en con del al por para se me te lo no mi tu su sin o pues como es".split())
CLAVE = set("sombra luz oscuridad pecado muerte medicina bufo liberación amor".split())
fr = []; cur = []
def corta(c, sig):
    txt = " ".join(x[2] for x in c)
    if re.search(r"[.?!]$", c[-1][2]): return True
    if sig is None: return True
    if sig[0] - c[-1][1] > 0.45: return True
    if len(txt) >= 26 and c[-1][2].rstrip(",").lower() not in FUNC: return True
    if len(txt) >= 34: return True
    if c[-1][2].endswith(",") and len(txt) >= 14: return True
    return False
for k, x in enumerate(W):
    cur.append(x); sig = W[k + 1] if k + 1 < len(W) else None
    if corta(cur, sig): fr.append(cur); cur = []
if cur: fr.append(cur)
# una palabra suelta de función al final de una frase pasa a la siguiente
out = []
for f in fr:
    out.append([f[0][0], f[-1][1], " ".join(x[2] for x in f)])
for i in range(len(out)):
    nxt = out[i + 1][0] if i + 1 < len(out) else 1e9
    out[i][0] = max(0, out[i][0] - 0.05)
    out[i][1] = nxt - 0.05 if nxt - out[i][1] < 1.2 else out[i][1] + 0.4
out[-1][1] = 275.43
json.dump(out, open("frases.json", "w"), ensure_ascii=False, indent=0)
for a, b, t in out: print(f"{a:7.2f} {b:7.2f} {t}")
