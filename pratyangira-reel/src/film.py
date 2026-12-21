"""film.py preview <shot|time>[@u,..] out.png  |  film.py range t0 t1 out.mp4"""
import sys,os,time,subprocess,numpy as np,cv2,comp,shots,timeline as TL,titles
from shots import X
FPS=60; SH=TL.SHOTS; XF=TL.XF
class Film:
    def __init__(s,w=1080,h=1920): s.c=comp.Comp(w,h); s.x=X(s.c); s.tx=titles.Text(w,h); s.used={}
    def draw(s,i,tg,H):
        n,a,b=SH[i]; d=b-a; t=tg-a; s.c.begin(H); return getattr(shots,n)(s.x,t,min(max(t/d,0),1.15),d)
    def frame(s,tg,text=True):
        i=next((k for k,(n,a,b) in enumerate(SH) if a<=tg<b),len(SH)-1); n,a,b=SH[i]; xf=XF.get(n,0)
        if xf and tg<a+xf and i>0: s.draw(i-1,tg,0); k=s.draw(i,tg,1); s.c.mix(comp.ease((tg-a)/xf))
        else: k=s.draw(i,tg,0)
        s.c.cur=s.c.H[0]; return s.c.post(tg,s.tx.render(tg) if text else None,**k)
    def gc(s,tg):
        """drop plates of shots that are finished"""
        i=next((k for k,(n,a,b) in enumerate(SH) if a<=tg<b),len(SH)-1)
        if i!=getattr(s,'li',i) and tg>SH[i][1]+XF.get(SH[i][0],0)+.02: 
            before=set(s.c.plates); s.li=i; s.c.unload()
        elif not hasattr(s,'li'): s.li=i
if __name__=='__main__':
    f=Film()
    if sys.argv[1]=='preview':
        R=[]
        for a in sys.argv[3:]:
            n,*us=a.split('@'); us=[float(z) for z in us[0].split(',')] if us else [.5]
            for u in us:
                try: q=float(n); t=q
                except ValueError: i=[k for k,z in enumerate(SH) if z[0]==n][0]; t=SH[i][1]+u*(SH[i][2]-SH[i][1]-.001)
                R.append(cv2.resize(f.frame(t),(405,720),interpolation=cv2.INTER_AREA))
            f.c.unload()
        while len(R)%4 and len(R)>4: R.append(np.zeros_like(R[0]))
        W=min(len(R),4); cv2.imwrite(sys.argv[2],np.concatenate([np.hstack(R[i:i+W]) for i in range(0,len(R),W)])[...,::-1])
    else:
        t0,t1,o=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; a,b=round(t0*FPS),round(t1*FPS); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',o],stdin=subprocess.PIPE); s=time.time()
        for k in range(a,b):
            f.gc(k/FPS); p.stdin.write(f.frame(k/FPS).tobytes())
            if (k-a)%60==59: print(f'{k/FPS:.1f}s {(time.time()-s)/(k-a+1):.2f}s/f',flush=True)
        p.stdin.close(); p.wait()
