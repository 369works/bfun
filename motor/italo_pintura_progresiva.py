#!/usr/bin/env python3
# Uso: python3 italo_pintura_progresiva.py cold_ult4.mp4 muse.mp4 selfie_multiclass.tflite salida.mp4  (modelo: storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256)
# Ítalo real -> pintura Muse progresiva (Santi 18 dic): primero Ítalo, después el entorno, despacio; no vuelve a lo real.
# Muse = recorte del real (1,29 plano abierto; 1,235 +92 -52 primer plano) y va 0,233 s atrasado.
import subprocess, numpy as np, cv2, sys
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
from PIL import Image, ImageFilter
REAL, MUSE, MODELO, SAL = sys.argv[1:5]
W,H=1920,1080; FPS=30; LAG=0.233
def frames(src, vf):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
real=list(frames(REAL,'scale=1920:1080')); muse=list(frames(MUSE,'fps=30,scale=1920:1080:flags=lanczos'))
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=mpt.BaseOptions(model_asset_path=MODELO),output_confidence_masks=True))
def ss(x): x=min(max(x,0),1); return x*x*(3-2*x)
T0=0.5; TF=4.0; CORTE=1.767
Z1,Z2=0.5,1.4          # acercamiento lento al encuadre de Muse
I1,I2=0.9,2.0          # Ítalo se vuelve pintura (desde la cara hacia abajo)
B1,B2=2.0,3.5          # después el entorno, creciendo desde Ítalo hacia los bordes
rng=np.random.default_rng(7)
nz=np.asarray(Image.fromarray((rng.random((27,48))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(40)),np.float32)/255
nz=(nz-nz.mean())/nz.std()
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def muse_idx(t):
    tm=t+LAG; ult=len(muse)-1
    if tm*FPS>ult-1 or t>3.2:   # los últimos 0,8 s se estiran un poco para no quedarse sin cuadros de Muse
        tm=3.2+LAG+(t-3.2)*((ult/FPS-3.2-LAG)/(TF-3.2))
    return min(int(round(tm*FPS)),ult)
out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-',
  '-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',SAL],stdin=subprocess.PIPE)
prev=None
for i in range(int(round(T0*FPS)),int(round(TF*FPS))):
    t=i/FPS; f=ss((t-Z1)/(Z2-Z1))
    zt,cxt,cyt=(1.29,0,0) if t<CORTE else (1.235,92,-52)
    z=1+(zt-1)*f; cx=cxt*f; cy=cyt*f; r=real[min(i,len(real)-1)]
    if f>0.0001:
        w,h=W/z,H/z; x0,y0=(W-w)/2+cx,(H-h)/2+cy
        r=np.asarray(Image.fromarray(r).transform((W,H),Image.EXTENT,(x0,y0,x0+w,y0+h),Image.BICUBIC))
    if t<I1: out.stdin.write(r.tobytes()); continue
    p=np.squeeze(1-seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(r))).confidence_masks[0].numpy_view())
    p=cv2.resize(p.astype(np.float32),(W,H))
    if t<CORTE: p*=np.clip((xx/W-0.30)/0.08,0,1)     # plano abierto: solo Ítalo (Mel queda a la izquierda)
    if prev is not None and abs(t-CORTE)>0.04: p=0.55*p+0.45*prev    # sin temblor en el borde
    prev=p; bi=(p>0.5).astype(np.uint8)
    bi=cv2.morphologyEx(bi,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))   # el micrófono delante de Ítalo va con él
    ff=bi.copy(); msk=np.zeros((H+2,W+2),np.uint8); cv2.floodFill(ff,msk,(0,0),1); bi=bi|(1-ff)          # rellena huecos
    bi=cv2.erode(bi,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))                            # sin aureola del fondo de Muse
    per=cv2.GaussianBlur(bi.astype(np.float32),(0,0),4)
    ys,xs=np.nonzero(p>0.5); cy_=ys.min() if len(ys) else H*0.3; cxp=np.median(xs) if len(xs) else W*0.6
    # Ítalo: la pintura baja desde la cabeza por su cuerpo
    a=ss((t-I1)/(I2-I1)); frente=cy_-20+a*(H-cy_+60)+25*nz
    m_it=per*np.clip((frente-yy)/40,0,1)
    # entorno: crece desde la silueta de Ítalo hacia afuera
    b=ss((t-B1)/(B2-B1))
    if b>0:
        d=cv2.distanceTransform((p<=0.5).astype(np.uint8),cv2.DIST_L2,5)/np.hypot(W,H)
        m_bg=np.clip(((b*1.05)-(d/0.75+0.10*nz+0.02))/0.04,0,1)
    else: m_bg=0
    m=np.maximum(m_it,m_bg)[...,None] if b>0 else m_it[...,None]
    if t>=B2: m=np.ones_like(m)
    r=np.clip(r.astype(np.float32)*(1-m)+muse[muse_idx(t)].astype(np.float32)*m,0,255).astype(np.uint8)
    out.stdin.write(r.tobytes())
out.stdin.close(); out.wait(); print(SAL)
