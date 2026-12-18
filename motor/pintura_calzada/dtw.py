import numpy as np
r=np.load('lm_r.npy'); m=np.load('lm_m.npy')
def geo(v):
    v=v.copy()
    for ix,iy in ((6,7),(8,9),(10,11)): v[:,ix]=0.98*v[:,ix]+7.4/640; v[:,iy]=0.93*v[:,iy]-0.9/360
    return v
m=geo(m)
cols=[6,7,8,9,10,11]
tr=np.arange(len(r))/30; tm=np.arange(len(m))/24
# interpolate muse to 120 Hz grid for finer path, real at its frames
tg=np.arange(0,tm[-1]+1e-9,1/120)
mg=np.stack([np.interp(tg,tm,m[:,c]) for c in cols],1)
rr=r[:,cols]
w=np.array([1,1,1,1,3,3])
C=(((rr[:,None,:]-mg[None,:,:])*w)**2).sum(-1)
n,k=C.shape
# DTW with slope constraint: per real frame (1/30 s) muse advance between 0 and 8 grid steps (0..2x speed)
D=np.full((n,k),np.inf); P=np.zeros((n,k),int); D[0]=C[0]+0.0
for i in range(1,n):
    for j in range(k):
        lo=max(0,j-8); hi=j-1 if j>=1 else 0
        seg=D[i-1,lo:j+1]; s=int(seg.argmin()); D[i,j]=C[i,j]+seg[s]+0.0005*abs((j-(lo+s))-4)**2; P[i,j]=lo+s
j=int(D[-1].argmin()); path=[j]
for i in range(n-1,0,-1): j=P[i,j]; path.append(j)
path=np.array(path[::-1])/120.0
np.save('tmap.npy',path)
for i in range(0,n,6): print(f"{tr[i]:.2f}->{path[i]:.2f}",end=' ')
print(); print('err',np.sqrt(C[np.arange(n),(path*120).round().astype(int)].mean()))
