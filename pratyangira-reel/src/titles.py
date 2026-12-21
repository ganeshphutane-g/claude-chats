"""titles, tags, burned captions, end card. Cinzel + Poppins, premultiplied RGBA"""
import os,math,numpy as np,cv2,timeline as TL
from PIL import Image,ImageDraw,ImageFont
from comp import ease,out,ramp
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../fonts/')
def cz(s,w=700): f=ImageFont.truetype(FD+'Cinzel.ttf',s); f.set_variation_by_axes([w]); return f
def pp(s,w='SemiBold'): return ImageFont.truetype(FD+f'Poppins-{w}.ttf',s)
def track(txt,font,tr=0):
    """glyph x positions with tracking"""
    x=0; P=[]
    for i,ch in enumerate(txt): P.append(x); x+=font.getlength(txt[i:i+2])-(font.getlength(txt[i+1]) if i+1<len(txt) else 0)+tr
    return P,x-tr
def mask(txt,font,tr=0,pad=60):
    P,w=track(txt,font,tr); a,de=font.getmetrics(); W,H=int(w)+2*pad,a+de+2*pad; im=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(im); f2=font.font_variant(size=font.size*2)
    try: f2.set_variation_by_axes(font.get_variation_axes() and [font._w])
    except Exception: pass
    for p,ch in zip(P,txt): d.text(((p+pad)*2,pad*2),ch,font=f2,fill=255)
    return np.asarray(im.resize((W,H),Image.LANCZOS),np.float32)/255
def mk(font,w): font._w=w; return font
def paintt(m,grad,sh=.75,r=14,glow=None,off=5):
    """colour a mask with vertical gradient + soft shadow. returns premult rgba float"""
    H,W=m.shape; y=np.linspace(0,1,H)[:,None,None]; g=np.array(grad[0])*(1-y)+np.array(grad[1])*y; s=cv2.GaussianBlur(np.roll(m,off,0),(0,0),r); s=np.clip(s*1.7,0,1)*sh; s2=cv2.GaussianBlur(np.roll(m,3,0),(0,0),3)*.55; s=np.maximum(s,s2); a=m+(1-m)*s; rgb=g*m[...,None]
    if glow is not None: gl=cv2.GaussianBlur(m,(0,0),22)*.55; rgb=rgb+(1-m[...,None])*gl[...,None]*np.array(glow)
    return np.dstack([rgb,a]).astype(np.float32)
GOLD=((1.0,.95,.80),(.98,.70,.28)); WHITE=((1,1,1),(.97,.95,.92))
class Text:
    def __init__(s,w=1080,h=1920): s.w,s.h=w,h; s.cap=TL.captions(); s.C={}; s.buf=np.zeros((h,w,4),np.float32); s.key=None; s.out=None
    def get(s,k,fn):
        if k not in s.C: s.C[k]=fn()
        return s.C[k]
    def blit(s,im,x,y,a=1.0):
        H,W=im.shape[:2]; x,y=int(round(x)),int(round(y)); x0,y0=max(x,0),max(y,0); x1,y1=min(x+W,s.w),min(y+H,s.h)
        if x1<=x0 or y1<=y0 or a<=.003: return
        q=im[y0-y:y1-y,x0-x:x1-x]*a; b=s.buf[y0:y1,x0:x1]; b*=1-q[...,3:]; b+=q; s.dirty.append((x0,y0,x1,y1))
    def title(s,t,t0,t1,lines,size,y):
        o=1-ramp(t,t1-.28,t1); 
        for i,l in enumerate(lines):
            ta=t-t0-.13*i; k=out(ta/.62)
            if ta<=0: continue
            sz=size if len(lines)<3 or i!=(2 if lines[-1] in('IN TURAHALLI','TURAHALLI') else -1) else int(size*.60); fnt=mk(cz(sz,800),800); m=s.get(('t',l,sz),lambda:paintt(mask(l,fnt,sz*.035),GOLD,.80,16,(.55,.24,.05))); H,W=m.shape[:2]; yy=y+sum((size if len(lines)<3 or j!=2 or lines[-1] not in('IN TURAHALLI','TURAHALLI') else size*.75)*1.12 for j in range(i))-60
            # light sweeps in from left to right
            e=np.clip((k*1.35-np.linspace(0,1,W))/.35,0,1).astype(np.float32); q=m*(e*e*(3-2*e))[None,:,None]; sw=np.exp(-((np.linspace(0,1,W)-k*1.35+.12)/.07)**2)*max(0,1-k)*1.4; q=q.copy(); q[...,:3]+=(m[...,3:4]*(m[...,:3].max(-1,keepdims=True)>.35))*sw[None,:,None]*np.array([1,.8,.5]); s.blit(q.astype(np.float32),(s.w-W)/2,yy+14*(1-k),o)
        u=ramp(t,t0+.35,t0+1.0)*o; yb=y+sum((size if j!=2 else size*.75)*1.12 for j in range(len(lines)))+18
        if u>.01:
            r=s.get('rule',lambda:s.rule()); H,W=r.shape[:2]; w=int(W*u)//2*2
            if w>4: s.blit(r[:,W//2-w//2:W//2+w//2],s.w/2-w/2,yb,u)
    def rule(s):
        im=np.zeros((60,520,4),np.float32); x=np.linspace(-1,1,520); a=np.clip(1-np.abs(x),0,1)**.6; im[28:31,:,:3]=np.array([1,.76,.38]); im[28:31,:,3]=1; im*=a[None,:,None]; Y,X=np.mgrid[:60,:520]; d=np.abs(X-260)+np.abs(Y-29.5); m=np.clip(11-d,0,1)[...,None]; im=im*(1-np.clip(20-d,0,1)[...,None]); im=im*(1-m)+np.array([1,.80,.42,1])*m; sh=cv2.GaussianBlur(im[...,3],(0,0),5)*.6; im[...,3]=np.maximum(im[...,3],sh); return im
    def tag(s,t,t0,t1,txt):
        k=out((t-t0)/.5)*(1-ramp(t,t1-.3,t1))
        if k<=0: return
        def f():
            fn=pp(27); P,w=track(txt,fn,4.2); m=mask(txt,fn,4.2,40); H,W=m.shape; y=np.zeros((H,W),np.float32); hh=54; Y,X=np.mgrid[:H,:W].astype(np.float32); cy=40+fn.getmetrics()[0]*.64; q=np.hypot(np.maximum(np.abs(X-W/2)-(w/2+26-hh/2),0),np.maximum(np.abs(Y-cy),0))-hh/2; fill=np.clip(.5-q,0,1); ed=np.clip(1.6-np.abs(q+1),0,1); im=np.dstack([np.zeros((H,W,3)),fill*.52]); im[...,:3]+=np.array([1,.74,.36])*ed[...,None]*.75; im[...,3]=np.maximum(im[...,3],ed*.75); return (im*(1-m[...,None])+np.dstack([np.full((H,W,3),(1,.93,.80)),np.ones((H,W))])*m[...,None]).astype(np.float32)
        im=s.get(('g',txt),f); s.blit(im,(s.w-im.shape[1])/2,176,k)
    def caption(s,t):
        for a,b,W in s.cap:
            if a<=t<b:
                f=pp(58); sp=f.getlength(' '); L=[f.getlength(w) for w,_ in W]; tot=sum(L)+sp*(len(W)-1); sc=min(1,930/tot); f=pp(int(58*sc)) if sc<1 else f; L=[f.getlength(w) for w,_ in W]; sp=f.getlength(' '); x=(s.w-sum(L)-sp*(len(W)-1))/2; act=max([i for i,(w,p) in enumerate(W) if t>=p-.03] or [-1]); k=ease((t-a)/.12)*ease((b-t)/.07)
                for i,(w,p) in enumerate(W):
                    g=i==act; im=s.get(('c',w,g,f.size),lambda:paintt(mask(w,f,0,40),((1,.86,.42),(1,.72,.22)) if g else WHITE,.85,11,None,4)); s.blit(im,x-40,1392-40-(3 if g else 0)+8*(1-ease((t-a)/.16)),k*(1 if i<=act or True else .5)); x+=L[i]+sp
                return
    def endcard(s,t):
        k=ramp(t,115.15,115.8)*(1-ramp(t,117.45,117.9)); 
        if k<=0: return
        R=[('HANDMADE WITH AI',mk(cz(76,800),800),2.6,300,GOLD,0),('Bengaluru sacred stories',pp(47,'Medium'),1.0,408,WHITE,.18),('Follow for the next temple',pp(47),1.0,1430,GOLD,.5),('@handmadewith.ai',pp(40,'Medium'),1.0,1506,WHITE,.62)]
        for l,f,tr,y,g,dl in R: im=s.get(('e',l),lambda:paintt(mask(l,f,tr),g,.8,16,(.4,.18,.04) if g is GOLD else None)); a=ramp(t,115.15+dl,115.75+dl)*(1-ramp(t,117.45,117.9)); s.blit(im,(s.w-im.shape[1])/2,y-60+12*(1-a),a)
        r=s.get('rule',s.rule); s.blit(r,(s.w-520)/2,488,ramp(t,115.5,116.1)*(1-ramp(t,117.45,117.9)))
    def render(s,t):
        s.buf[:]=0; s.dirty=[]
        for a,b,x in TL.TAGS:
            if a<=t<b: s.tag(t,a,b,x)
        for q in TL.TITLES:
            if q[0]<=t<q[1]: s.title(t,*q)
        s.caption(t); s.endcard(t)
        if not s.dirty: return None
        return (np.clip(s.buf,0,1)*255+.5).astype(np.uint8)
