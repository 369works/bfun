# Ítalo real -> pintura Muse -> real. Muse = recorte central x1,29 del real y va 0,233 s atrasado.
# Primero acercamiento del real hasta el encuadre de Muse; la pintura entra y sale como mancha líquida (sin imagen doble).
import subprocess, numpy as np
from PIL import Image, ImageFilter
W,H=1920,1080; FPS=30; Z=1.29; LAG=0.233
def frames(src, vf):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
real=list(frames('../edit/cold_ult4.mp4','scale=1920:1080'))
muse=list(frames('muse.mp4','fps=30,scale=1920:1080:flags=lanczos'))
def ss(x): x=min(max(x,0),1); return x*x*(3-2*x)
T0=0.5; Z1,Z2=(0.6,1.0); R1,R2=(1.0,1.4); U1,U2=(3.4,3.7); O1,O2=(3.7,4.0)
def zoom(t):
    if t<Z1: return 1
    if t<Z2: return 1+(Z-1)*ss((t-Z1)/(Z2-Z1))
    if t<O1: return Z
    return 1+(Z-1)*(1-ss((t-O1)/(O2-O1)))
def rad(t):
    if t<R1: return 0
    if t<R2: return ss((t-R1)/(R2-R1))
    if t<U1: return 1
    if t<U2: return 1-ss((t-U1)/(U2-U1))
    return 0
rng=np.random.default_rng(7)
nz=np.asarray(Image.fromarray((rng.random((27,48))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(40)),np.float32)/255
nz=(nz-nz.mean())/nz.std()
yy,xx=np.mgrid[0:H,0:W]; d=np.hypot((xx-W*0.55)/W,(yy-H*0.42)/H)/0.75 + 0.12*nz
out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-',
  '-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','pintura_italo_cold_169.mp4'],stdin=subprocess.PIPE)
for i in range(int(round(T0*FPS)),120):
    t=i/FPS; f=(zoom(t)-1)/(Z-1); a=rad(t)
    zt,cxt,cyt=(1.29,0,0) if t<1.767 else (1.235,92,-52)   # encuadre de Muse en cada plano (medido)
    z=1+(zt-1)*f; cx=cxt*f; cy=cyt*f
    r=real[i]
    if f>0.0001:
        w,h=W/z,H/z; x0,y0=(W-w)/2+cx,(H-h)/2+cy
        r=np.asarray(Image.fromarray(r).transform((W,H),Image.EXTENT,(x0,y0,x0+w,y0+h),Image.BICUBIC))
    if a>0:
        j=min(int(round((t+LAG)*FPS)),len(muse)-1)
        if t<U1:   # entra: la pintura crece desde la cara
            m=np.clip(((-0.15+1.6*a)-d)/0.05,0,1)[...,None]
        else:      # sale: lo real vuelve primero en la cara y la pintura se retira hacia los bordes
            m=np.clip((d-(-0.15+1.6*(1-a)))/0.05,0,1)[...,None]
        r=np.clip(r.astype(np.float32)*(1-m)+muse[j].astype(np.float32)*m,0,255).astype(np.uint8)
    out.stdin.write(r.tobytes())
out.stdin.close(); out.wait()
