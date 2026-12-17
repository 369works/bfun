# Alinea un clip Seedance/Muse con el cuadro real: busca escala y desplazamiento.
# Uso: python3 alinea_pintura.py real.png generado.png  ->  err, escala, dx, dy (en px de 1920x1080)
import sys, numpy as np
from PIL import Image
def g(p,s=1): return np.asarray(Image.open(p).convert('L').resize((480,270)),dtype=np.float32)
real, gen = sys.argv[1], sys.argv[2]
R=g(real); G0=Image.open(gen).convert('L')
best=None
for s in np.arange(1.0,1.051,0.005):
    W,H=int(round(1920*s/2)*2),int(round(1080*s/2)*2)
    Gs=np.asarray(G0.resize((W//4,H//4)),dtype=np.float32)
    for dx in range(-8,9,1):
        for dy in range(-8,9,1):
            cx=(W//4-480)//2-dx; cy=(H//4-270)//2-dy
            if cx<0 or cy<0 or cx+480>Gs.shape[1] or cy+270>Gs.shape[0]: continue
            e=np.abs(Gs[cy:cy+270,cx:cx+480]-R)[20:-20,20:-20].mean()
            if best is None or e<best[0]: best=(e,s,dx*4,dy*4)
print(real, gen, "err %.1f s %.3f dx %d dy %d"%best)
