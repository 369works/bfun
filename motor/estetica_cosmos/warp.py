# warp.py salida fuente n_cuadros "t0:0,t1:s1,..." [filtro extra] : retiempo por tramos (t fuente : segundo de salida) a 30 fps y 1080p
import sys,subprocess
o,s,n,pts=sys.argv[1:5]; ex=sys.argv[5] if len(sys.argv)>5 else 'scale=1920:1080:flags=lanczos'
P=[tuple(map(float,p.split(':'))) for p in pts.split(',')]
e=None
for (a,x),(b,y) in reversed(list(zip(P,P[1:]))):
    f=f'({x}+(T-{a})*{(y-x)/(b-a):.6f})'
    e=f if e is None else f'if(lt(T,{b}),{f},{e})'
vf=f"trim=start={max(0,P[0][0]-0.001)},setpts='({e})/TB',tpad=stop_mode=clone:stop_duration=1,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,{ex},format=yuv420p"
subprocess.run(['ffmpeg','-v','error','-y','-i',f'gen/{s}.mp4','-vf',vf,'-frames:v',n,'-an','-c:v','libx264','-preset','veryfast','-crf','8',f'b/{o}.mp4'],check=True)
