import numpy as np, cv2
R=np.load('R.npy'); M=np.load('M.npy')   # 640x360
W,H=640,360
def edge(g):
    g=cv2.GaussianBlur(g,(0,0),1.0)
    m=cv2.magnitude(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1))
    m=np.log1p(m); m=cv2.GaussianBlur(m,(0,0),1.5); return ((m-m.mean())/(m.std()+1e-6)).astype(np.float32)
def score(er,em,sx,sy,tx,ty):
    A=np.float32([[sx,0,tx],[0,sy,ty]])
    w=cv2.warpAffine(em,A,(W,H),flags=cv2.INTER_LINEAR,borderValue=np.nan)
    ok=~np.isnan(w); ok[:20]=ok[-20:]=False; ok[:,:20]=ok[:,-20:]=False
    a=er[ok];b=w[ok]; a=a-a.mean(); b=b-b.mean(); return (a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum())
for t in (0.5,3.5,6.5):
    er=edge(R[int(t*30)]); em=edge(M[min(int(t*24),len(M)-1)])
    best=(-1,)
    for s in np.arange(0.90,1.101,0.01):
        for tx in np.arange(-30,31,2):
            for ty in np.arange(-30,31,2):
                c=score(er,em,s,s,W/2*(1-s)+tx,H/2*(1-s)+ty)
                if c>best[0]: best=(c,s,tx,ty)
    c,s,tx,ty=best; b2=best
    for sx in np.arange(s-0.02,s+0.021,0.004):
      for sy in np.arange(s-0.06,s+0.061,0.004):
        for dx in np.arange(tx-3,tx+3.1,0.5):
          for dy in np.arange(ty-3,ty+3.1,0.5):
            c=score(er,em,sx,sy,W/2*(1-sx)+dx,H/2*(1-sy)+dy)
            if c>b2[0]: b2=(c,sx,sy,dx,dy)
    print(t,np.round(best,4),np.round(b2,4))
