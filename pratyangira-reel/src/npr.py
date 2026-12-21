"""Paint pass: turns physically lit render passes into an anime background-painting look. No ML anywhere, denoise is classic a-trous."""
import numpy as np,OpenEXR,numba as nb,cv2
def load(path):
    f=OpenEXR.File(path,separate_channels=True); C=f.parts[0].channels if len(f.parts)==1 else {k:v for p in f.parts for k,v in p.channels.items()}
    d={}
    for k,c in C.items():
        a=k.split('.'); d.setdefault('.'.join(a[:-1]).replace('ViewLayer.','').replace('View Layer.',''),{})[a[-1]]=c.pixels.astype(np.float32)
    return {k:(np.stack([x[c] for c in 'RGBA' if c in x],-1) if 'R' in x else np.stack([x[c] for c in 'XYZ' if c in x],-1) if 'X' in x and 'Y' in x else list(x.values())[0]) for k,x in d.items()}
@nb.njit(parallel=True,fastmath=True,cache=True)
def atrous(I,Nn,Z,A,step,sl,sn,sz):
    H,W,_=I.shape; O=np.empty_like(I); k=np.array([1/16,1/4,3/8,1/4,1/16],np.float32)
    for y in nb.prange(H):
        for x in range(W):
            a=A[y,x]
            if a<=0.003: O[y,x]=I[y,x]; continue
            l0=0.3*I[y,x,0]+.6*I[y,x,1]+.1*I[y,x,2]; w=0.0; r=g=b=0.0; z0=Z[y,x]
            for j in range(-2,3):
                yy=y+j*step
                if yy<0 or yy>=H: continue
                for i in range(-2,3):
                    xx=x+i*step
                    if xx<0 or xx>=W or A[yy,xx]<=.003: continue
                    dn=Nn[y,x,0]*Nn[yy,xx,0]+Nn[y,x,1]*Nn[yy,xx,1]+Nn[y,x,2]*Nn[yy,xx,2]
                    if dn<=0: continue
                    l=0.3*I[yy,xx,0]+.6*I[yy,xx,1]+.1*I[yy,xx,2]
                    q=k[j+2]*k[i+2]*dn**sn*np.exp(-abs(Z[yy,xx]-z0)/(sz*z0*step+1e-6)-abs(l-l0)/(sl*(l0+.05)))*A[yy,xx]
                    w+=q; r+=q*I[yy,xx,0]; g+=q*I[yy,xx,1]; b+=q*I[yy,xx,2]
            if w>1e-8: O[y,x,0]=r/w; O[y,x,1]=g/w; O[y,x,2]=b/w
            else: O[y,x]=I[y,x]
    return O
@nb.njit(parallel=True,fastmath=True,cache=True)
def kuwahara(I,R,q,ang,ani):
    """anisotropic 8-sector Kuwahara = brush strokes that follow the form"""
    H,W,_=I.shape; O=np.empty_like(I)
    for y in nb.prange(H):
        m=np.zeros((8,3),np.float32); s=np.zeros((8,3),np.float32); w=np.zeros(8,np.float32)
        for x in range(W):
            if I[y,x,3]<=.002: O[y,x]=I[y,x]; continue
            m[:]=0; s[:]=0; w[:]=0
            ca=np.cos(ang[y,x]); sa=np.sin(ang[y,x]); e=ani[y,x]; ra=R*(1+e); rb=R/(1+e); L=int(ra+.5)
            for j in range(-L,L+1):
                yy=min(max(y+j,0),H-1)
                for i in range(-L,L+1):
                    u=(ca*i+sa*j)/ra; vv=(-sa*i+ca*j)/rb; d=u*u+vv*vv
                    if d>1: continue
                    xx=min(max(x+i,0),W-1); a=I[yy,xx,3]
                    if a<=.002: continue
                    g=np.exp(-2.5*d)*a
                    if d<.02:
                        for k in range(8):
                            w[k]+=g*.125
                            for c in range(3): t=I[yy,xx,c]; m[k,c]+=g*.125*t; s[k,c]+=g*.125*t*t
                        continue
                    t0=(np.arctan2(vv,u)/(2*np.pi)*8)%8; k=int(t0)%8; f=t0-int(t0); k2=(k+1)%8
                    for kk,ff in ((k,1-f),(k2,f)):
                        w[kk]+=g*ff
                        for c in range(3): t=I[yy,xx,c]; m[kk,c]+=g*ff*t; s[kk,c]+=g*ff*t*t
            tw=0.0; o0=o1=o2=0.0
            for k in range(8):
                if w[k]<1e-6: continue
                var=0.0
                for c in range(3): m[k,c]/=w[k]; var+=abs(s[k,c]/w[k]-m[k,c]*m[k,c])
                ww=1/(1+(255*np.sqrt(var))**q)*min(1.0,w[k]*50); tw+=ww; o0+=ww*m[k,0]; o1+=ww*m[k,1]; o2+=ww*m[k,2]
            if tw>0: O[y,x,0]=o0/tw; O[y,x,1]=o1/tw; O[y,x,2]=o2/tw
            else: O[y,x]=I[y,x]
            O[y,x,3]=I[y,x,3]
    return O
def orient(L,s=3.0):
    gx=cv2.Sobel(L,cv2.CV_32F,1,0); gy=cv2.Sobel(L,cv2.CV_32F,0,1); G=lambda a:cv2.GaussianBlur(a,(0,0),s)
    E,Fx,Gg=G(gx*gx),G(gx*gy),G(gy*gy); d=np.sqrt((E-Gg)**2+4*Fx*Fx); l1=.5*(E+Gg+d); l2=.5*(E+Gg-d)
    return (.5*np.arctan2(2*Fx,E-Gg)+np.pi/2).astype(np.float32),((l1-l2)/(l1+l2+1e-7)).astype(np.float32)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def toon(y,amt=.55,n=3.2,soft=.28):
    """soft cel bands in log space: keeps real light falloff but groups it into painted tones"""
    l=np.log2(np.maximum(y,1e-4))*n/3.0; fl=np.floor(l); f=l-fl; b=fl+smooth(.5-soft,.5+soft,f); q=2**(b*3.0/n)
    return y*(1-amt)+q*amt
def lines(N3,Z,ID,A,width=1.4,nth=.35,zth=.02):
    """ink: silhouettes from depth/id, creases from normals"""
    def edge(a): return np.hypot(cv2.Scharr(a,cv2.CV_32F,1,0),cv2.Scharr(a,cv2.CV_32F,0,1))/32
    n=sum(edge(N3[...,i]) for i in range(3)); z=np.where(A>.01,Z,Z[A>.01].max() if (A>.01).any() else 1); lz=np.log(np.maximum(z,1e-3))
    # laplacian of log depth kills slanted planes
    zl=np.abs(cv2.Laplacian(lz,cv2.CV_32F,ksize=3)); 
    idv=(cv2.dilate(ID,np.ones((3,3)))-cv2.erode(ID,np.ones((3,3)))>0.5).astype(np.float32)
    e=np.maximum(np.maximum(smooth(nth*.6,nth*1.6,n)*.75,smooth(zth,zth*4,zl)),idv*.8)
    e=cv2.GaussianBlur(e,(0,0),width*.55)*1.35
    return np.clip(e,0,1)
def paint(path,groups=None,kuw=4.0,toon_amt=.55,line=.8,line_col=(.10,.055,.07),lw=1.4,nth=.35,zth=.02,sl=2.0,iters=4,tooth=.035,sat=1.04,keep_spec=1.0,seed=0,raw=False):
    """returns dict(groups={name:HxWx3 premult radiance}, alpha, Z, N)"""
    d=load(path); C=d['Combined']; A=np.clip(C[...,3],0,1); Z=d.get('Depth',d.get('Z')); Z=Z if Z.ndim==2 else Z[...,0]; Z=np.where(np.isfinite(Z)&(Z<1e5),Z,0).astype(np.float32); Z=np.where(Z<=0,Z.max(),Z)
    N3=d['Normal'].astype(np.float32); ID=d.get('Object Index',d.get('IndexOB',np.zeros_like(A))); ID=ID if ID.ndim==2 else ID[...,0]
    alb=d['Diffuse Color'][...,:3]+d['Glossy Color'][...,:3]*.6 if 'Diffuse Color' in d else d['DiffCol'][...,:3]+d['GlossCol'][...,:3]*.6
    am=alb.max(-1,keepdims=True); alb=np.where(am<.02,.02+alb,alb); ea=d.get('Emission',d.get('Emit'))[...,:3]
    ink=lines(N3,Z,ID,A,lw,nth,zth)*line if line else np.zeros_like(A); H,W=A.shape
    rs=np.random.RandomState(seed); t=sum(cv2.resize(rs.randn(H//k+2,W//k+2).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for k,w in((2,.4),(5,.6),(23,.8),(90,1.0)))*tooth
    out={}; gs={k.replace('Combined_',''):v for k,v in d.items() if k.startswith('Combined_')} or {'all':C}
    for g,L in gs.items():
        if groups and g not in groups: continue
        L=np.nan_to_num(L[...,:3]); I=(L/alb).astype(np.float32); m=I.max(-1); hi=np.percentile(m[A>.5],99.95) if (A>.5).any() else 1; I=np.minimum(I,max(hi*1.3,1e-3))
        for i in range(iters): I=atrous(I,N3,Z,A.astype(np.float32),2**i,sl/(1+i*.5),24.0,.02)
        y=I@np.array([.3,.6,.1],np.float32); ty=toon(y,toon_amt); I=I*(ty/np.maximum(y,1e-5))[...,None]
        P=I*alb
        l=P@np.array([.3,.6,.1],np.float32); P=np.maximum(l[...,None]+(P-l[...,None])*sat,0)
        P=P*np.exp(t)[...,None]
        P=P*(1-ink[...,None]*(1-np.array(line_col,np.float32)*(.6+alb/np.maximum(alb.max(-1,keepdims=True),1e-3)*1.8)))
        s=max(np.percentile(P[A>.5],99) if (A>.5).any() else 1,1e-4)*1.0
        if kuw>0:
            T=np.dstack([np.sqrt(np.clip(P/s,0,40)),A]).astype(np.float32); an,ai=orient(T[...,:3].mean(-1)); T2=kuwahara(T,kuw,6.0,an,ai*.7)[...,:3]
            P=(T2*.8+T[...,:3]*.2)**2*s
        out[g]=P.astype(np.float32)
    return dict(groups=out,alpha=A.astype(np.float32),Z=Z,N=N3,emit=ea,ink=ink)
def tonemap(x,exp=1.0):
    x=np.maximum(x*exp,0); a=2.51;b=.03;c=2.43;d=.59;e=.14; y=np.clip((x*(a*x+b))/(x*(c*x+d)+e),0,1)
    return np.where(y<=.0031308,12.92*y,1.055*y**(1/2.4)-.055)
def save(path,img): cv2.imwrite(path,(np.clip(img[...,::-1],0,1)*255+.5).astype(np.uint8))
def preview(r,path,w=None,exp=1.0,bg=(.02,.02,.03),scale=None):
    x=sum(r['groups'][g]*(1 if w is None else w.get(g,0)) for g in r['groups']); a=r['alpha'][...,None]
    y=tonemap(x+np.array(bg)*(1-a),exp); 
    if scale: y=cv2.resize(y.astype(np.float32),None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    save(path,y)
