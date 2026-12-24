import subprocess,numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
def fr(v,last):
    a=['ffmpeg','-v','error']+(['-sseof','-0.05'] if last else [])+['-i',v,'-frames:v','1','-f','image2pipe','-c:v','png','-']
    import io; return Image.open(io.BytesIO(subprocess.run(a,capture_output=True).stdout)).convert('L')
def run(c):
    n,v,last,ref=c; W,H=960,540
    A=fr(v,last); R=np.asarray(Image.open(ref).convert('L').resize((W,H),3),float); R=R[40:-40,40:-40]
    best=None
    for sc in np.arange(0.99,1.051,0.0025):
        w,h=round(W*sc),round(H*sc); I=np.asarray(A.resize((w,h),1),float)
        for dx in range(-8,28,1):
            for dy in range(-8,22,1):
                y0,x0=dy+40,dx+40
                if y0<0 or x0<0: continue
                P=I[y0:y0+R.shape[0]:4,x0:x0+R.shape[1]:4]
                if P.shape!=R[::4,::4].shape: continue
                e=np.abs(P-R[::4,::4]).mean()
                if best is None or e<best[0]: best=(round(e,2),round(sc,4),dx*2,dy*2)
    return n,best
C=[('tA ini','gen/tA.mp4',0,'tr/A2.png'),('tA fin','gen/tA.mp4',1,'fr/gA.png'),('tBi2 ini','gen/tBi2.mp4',0,'tr/Bl.png'),('tBi2 fin','gen/tBi2.mp4',1,'fr/gB_in.png'),('tBo ini','gen/tBo.mp4',0,'fr/gB_out.png'),('tBo fin','gen/tBo.mp4',1,'tr/El.png'),('tC ini','gen/tC.mp4',0,'tr/Cl.png'),('tC fin','gen/tC.mp4',1,'fr/gC.png'),('tO ini','gen/tO.mp4',0,'fr/gOjo.png'),('tO fin','gen/tO.mp4',1,'tr/D.png'),('tF ini','gen/tF.mp4',0,'fr/gLuz.png'),('tF fin','gen/tF.mp4',1,'tr/Fl.png')]
