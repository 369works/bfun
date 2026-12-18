import numpy as np, cv2, subprocess
W,H=1920,1080; F0=563; N=204
tm=np.load('tmap.npy'); pm=np.load('pmask.npy')[...,0]
raw=subprocess.run(['ffmpeg','-v','error','-i','muse.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
M=np.frombuffer(raw,np.uint8).reshape(-1,720,1280,3)
A=np.float32([[0.98*1.5,0,22.2],[0,0.93*1.5,-2.7]])
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
rng=np.random.default_rng(11)
def noise(sc,bl):
    n=cv2.resize(rng.random((sc,int(sc*16/9))).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    n=cv2.GaussianBlur(n,(0,0),bl); return (n-n.mean())/n.std()
nz=0.7*noise(14,30)+0.3*noise(40,8)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
FACE=(1245,300); BODY=(1245,620)
d1=np.hypot((xx-FACE[0])/W,(yy-FACE[1])/H*0.8)/0.55 + 0.06*nz        # dentro de Ítalo: de la cara hacia abajo
d2=np.hypot((xx-BODY[0])/W,(yy-BODY[1])/H*0.9)/1.05 + 0.10*nz        # entorno: desde Ítalo hacia afuera
def front(d,p,soft=0.07): return ss((p*(1+2*soft)-soft-d)/soft*0.5+0.5)
ZM=1.09; Y0=4.0
def zoom(c): return 1+(ZM-1)*ss((c-0.3)/2.6)
dec=subprocess.Popen(['ffmpeg','-v','error','-i','cold_v3.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-i','cold_v3.mp4','-map','0:v','-map','1:a','-c:a','copy',
  '-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','cold_v3_pintado.mp4'],stdin=subprocess.PIPE)
i=0; ultimo=None
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    k=i-F0
    if k>=0:
        c=k/30.0
        j=min(int(round(tm[min(k,N-1)]*24)),len(M)-1)
        P=cv2.warpAffine(M[j],A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        m=cv2.resize(pm[min(k,N-1)],(W,H)).astype(np.float32)/255
        m=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9),np.uint8)),(0,0),4)
        p1=ss((c-2.9)/1.7); p2=ss((c-4.3)/1.8)
        a=np.maximum(m*front(d1,p1), front(d2,p2))
        a=np.where(p2>=0.999,1.0,a)[...,None]
        o=f.astype(np.float32)*(1-a)+P*a
        z=zoom(c)
        if z>1.0001:
            x0=960-960/z; y0=Y0*(z-1)/(ZM-1)
            Z=np.float32([[z,0,-z*x0],[0,z,-z*y0]])
            o=cv2.warpAffine(o,Z,(W,H),flags=cv2.INTER_CUBIC)
        f=np.clip(o,0,255).astype(np.uint8)
        ultimo=f
    enc.stdin.write(f.tobytes()); i+=1
enc.stdin.close(); enc.wait()
cv2.imwrite('ultimo_pintado.png',cv2.cvtColor(ultimo,cv2.COLOR_RGB2BGR)); print('frames',i)
