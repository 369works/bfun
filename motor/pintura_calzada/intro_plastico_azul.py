import numpy as np, subprocess, cv2, os
W,H=1920,1080
def ld(f): n=os.path.getsize(f)//(W*H*3); return np.memmap(f,np.uint8,'r',shape=(n,H,W,3))
E=ld('entrada.rgb'); S=ld('salida.rgb'); B=ld('azulreal.rgb')
G=cv2.cvtColor(cv2.imread('gota.png'),cv2.COLOR_BGR2RGB).astype(np.float32)
R0=cv2.cvtColor(cv2.imread('resto0.png'),cv2.COLOR_BGR2RGB).astype(np.float32)
def ss(x): x=min(max(x,0),1); return x*x*(3-2*x)
def at(V,t,fps=24):
    x=t*fps; j=int(np.floor(x)); f=x-j; j=min(max(j,0),len(V)-1); j2=min(j+1,len(V)-1)
    return V[j].astype(np.float32)*(1-f)+V[j2].astype(np.float32)*f
rng=np.random.default_rng(5)
nz=cv2.GaussianBlur(cv2.resize(rng.random((12,21)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),25)
nz=(nz-nz.min())/(nz.max()-nz.min())
yy=np.mgrid[0:H,0:W][0].astype(np.float32)/H
dmask=0.75*yy+0.25*nz
dec=subprocess.Popen(['ffmpeg','-v','error','-i','../intro_v4.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-i','../intro_v4.mp4','-map','0:v','-map','1:a','-c:a','copy',
 '-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','intro_v5.mp4'],stdin=subprocess.PIPE)
i=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    if i<98:   # entrada: Ítalo -> plástico azul -> gota (Seedance 43eaf1c5)
        o=E[i+19].astype(np.float32); g=ss((i-82)/15); o=o*(1-g)+G*g
        f=np.clip(o,0,255).astype(np.uint8)
    elif i>=600:   # salida: ojo cubierto de azul -> cuarto de plástico azul -> real (Seedance b36a960f 0-1,35 s + be78e76d al revés)
        k=i-600
        A=at(S,min(k,47)/47*1.35) if k<=47 else None
        Bf=at(B,2.4*(85-k)/49) if k>=36 else None
        if Bf is not None and k>=81: Bf=Bf*(1-ss((k-80)/5))+R0*ss((k-80)/5)
        if A is None: o=Bf
        elif Bf is None: o=A
        else:
            p=ss((k-36)/11); m=np.clip(((p*1.3-0.15)-dmask)/0.08,0,1)[...,None]; o=A*(1-m)+Bf*m
        f=np.clip(o,0,255).astype(np.uint8)
    enc.stdin.write(f.tobytes()); i+=1
enc.stdin.close(); enc.wait(); print('frames',i)
