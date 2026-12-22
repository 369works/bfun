# ventanas.py : une las piezas de cada ventana (cuadros del capítulo, 30 fps) con fundidos cortos entre cuadros casi iguales; título B FUN en luz
import subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1920,1080
class V:
    def __init__(s,f,ini):
        s.p=subprocess.Popen(['ffmpeg','-v','error','-i',f'b/{f}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); s.ini=ini; s.u=None
    def g(s):
        b=s.p.stdout.read(W*H*3)
        if len(b)==W*H*3: s.u=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
        else: s.agot=getattr(s,'agot',0)+1
        return s.u
R=lambda f:np.asarray(Image.open(f).convert('RGB').resize((W,H)),np.float32)
# (pieza, cuadro inicial, fundido de entrada); fin; cuadro real de entrada y de salida (fundido de 3/8 cuadros)
VEN={'intro':([('tA',653,0),('iA',737,6),('iB',1061,8),('tO',1271,6)],1357,'tr/A2.png','tr/D.png'),
 'morir':([('tBi',5644,0),('B',5692,8),('tBo',5818,6)],5869,'tr/Bl.png','tr/El.png'),
 'mente':([('tC',7015,0),('mA',7069,8),('P2',7174,8),('P3',7390,8),('P4',7513,6),('tF',7831,6)],7904,'tr/Cl.png','tr/Fl.png')}
def titulo():
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); im2=Image.new('L',(W,H),0); d2=ImageDraw.Draw(im2)
    a=ImageFont.truetype('BricolageGrotesque.ttf',74); a.set_variation_by_axes([14,700,100]); b=ImageFont.truetype('BricolageGrotesque.ttf',50); b.set_variation_by_axes([14,500,100])
    w1=d.textlength('B FUN',a); w2=d.textlength('Wake up. Have fun.',b); x=(W-w1-w2-34)/2; y=1000
    d.text((x,y),'B FUN',255,font=a,anchor='ls'); d2.text((x+w1+34,y),'Wake up. Have fun.',255,font=b,anchor='ls')
    f=lambda i,r:np.asarray(i.filter(ImageFilter.GaussianBlur(r)),np.float32)[...,None]/255
    luz=f(im,0.4)*[255,246,226]+f(im2,0.4)*[255,196,140]
    halo=0.75*f(im,16)*[130,90,255]+0.35*f(im,5)*[255,180,110]+0.6*f(im2,14)*[130,90,255]
    s=np.clip(f(im,26)+f(im2,26),0,1)*0+np.clip(3*(f(im,40)+f(im2,40)),0,.55)
    return luz.astype(np.float32),halo.astype(np.float32),s.astype(np.float32)
def AX(f,w):
    return [w if b'eight' in a['name'] else (96 if a['maximum']>200 else a['default']) if b'ptical' in a['name'] else a['default'] for a in f.get_variation_axes()]
_L={}
def limpia(g,q):
    # los cuadritos se deshacen en grumos negros: se levanta el fondo de estrellas ya limpio (cuadro 58 de P4) solo arriba a la derecha
    if not _L:
        b=subprocess.run(['ffmpeg','-v','error','-i','b/P4.mp4','-vf',"select='eq(n,56)'",'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        _L['f']=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
        X,Y=np.meshgrid(np.arange(W),np.arange(H)); m=((X>740)&(Y<760)).astype(np.uint8)*255
        _L['m']=np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(50)),np.float32)[...,None]/255
    w=_L['m']*min(1,(q-3)/6)*min(1,(61-q)/8)
    mx=g.max(2,keepdims=True); mn=g.min(2,keepdims=True)
    gris=np.clip(1.15-2.2*(mx-mn)/(mx+6),0,1)*np.clip((mx-6)/14,0,1)*np.clip((125-mx)/40,0,1)      # humo gris -> nebulosa violeta
    g=g*(1-gris*w)+(mx*np.array([.95,.5,1.7],np.float32)+np.array([6,0,16],np.float32))*gris*w
    return g+(np.maximum(g,_L['f'])-g)*w
sm=lambda x:(lambda c:c*c*(3-2*c))(min(1,max(0,x)))
def main(n):
    ps,fin,ra,rs=VEN[n]; A=R(ra); S=R(rs)
    o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','8','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'b/V_{n}.mp4'],stdin=subprocess.PIPE)
    vs=[V(f,i) for f,i,_ in ps]; t=titulo() if n=='intro' else None
    for k in range(ps[0][1],fin):
        im=None
        for j,(f,i,x) in enumerate(ps):
            nxt=ps[j+1] if j+1<len(ps) else None
            if k<i or (nxt and k>=nxt[1]+nxt[2]): continue
            g=vs[j].g()
            if f=='P4' and 4<=k-i<=60: g=limpia(g,k-i)
            im=g if im is None else im+(g-im)*sm((k-i+1)/(x+1))
        e=k-ps[0][1]
        if e<4: im=A+(im-A)*((e+1)/5)
        r=fin-k
        if r<=6: im=S+(im-S)*(r/7)
        if t:
            al=sm((k-1191)/22)*(1-sm((k-1262)/12)); 
            if al>0:
                ex=1+1.3*(1-sm((k-1191)/36)); im=im*(1-t[2]*al)+t[1]*al*ex+t[0]*al*0.96
                im=np.where(t[0]*al>im,t[0]*al,im)
        o.stdin.write(np.clip(im+.5,0,255).astype(np.uint8).tobytes())
    o.stdin.close(); o.wait(); print(n,[(p[0],getattr(v,'agot',0)) for p,v in zip(ps,vs)])
if __name__=='__main__': main(sys.argv[1])
