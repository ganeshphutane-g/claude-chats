"""Parametric mesh builders: sweeps, displaced lathes, bead strings, leaves, cloth. Returns dict(V,F,uv?,col?)"""
import numpy as np
F=np.float32
def norm(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def grid_faces(nu,nv,wrap_u=False,off=0):
    U=nu if wrap_u else nu-1
    i,j=np.meshgrid(np.arange(U),np.arange(nv-1),indexing='ij'); i2=(i+1)%nu
    return np.stack([i*nv+j,i2*nv+j,i2*nv+j+1,i*nv+j+1],-1).reshape(-1,4).astype(np.int32)+off
def join(ms):
    ms=[m for m in ms if m is not None and len(m['V'])]
    V=[];Fs=[];UV=[];C=[];o=0; hc=any('col' in m for m in ms)
    for m in ms:
        f=m['F']; f=f if f.shape[1]==4 else np.concatenate([f,np.full((len(f),1),-1,np.int32)],1)
        V.append(m['V']); Fs.append(np.where(f>=0,f+o,-1)); UV.append(m.get('uv',np.zeros((len(m['V']),2),F)))
        if hc: C.append(m.get('col',np.ones((len(m['V']),3),F)))
        o+=len(m['V'])
    r=dict(V=np.concatenate(V).astype(F),F=np.concatenate(Fs).astype(np.int32),uv=np.concatenate(UV).astype(F))
    if hc: r['col']=np.concatenate(C).astype(F)
    return r
def xf(m,R=None,t=(0,0,0),s=1.0):
    m=dict(m); V=m['V']*np.array(s,F); V=V if R is None else V@np.asarray(R).T
    m['V']=(V+np.array(t,F)).astype(F); return m
def frames(P):
    T=norm(np.gradient(P,axis=0)); N=np.zeros_like(P)
    a=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0])
    n=norm(np.cross(np.cross(T[0],a),T[0])); N[0]=n
    for i in range(1,len(P)):
        n=n-T[i]*(n@T[i]); n=n/max(np.linalg.norm(n),1e-9); N[i]=n
    return T,N,np.cross(T,N)
def spline(pts,n):
    pts=np.asarray(pts,float); k=len(pts)
    if k==2: return pts[0]+(pts[1]-pts[0])*np.linspace(0,1,n)[:,None]
    P=np.vstack([2*pts[0]-pts[1],pts,2*pts[-1]-pts[-2]]); t=np.linspace(0,k-1-1e-6,n); i=t.astype(int); f=(t-i)[:,None]
    a,b,c,d=P[i],P[i+1],P[i+2],P[i+3]
    return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3)
def tube(P,r,nu=12,flat=1.0,up=None,groove=0,gd=0.0,caps=True):
    """sweep; r scalar or per-point; flat = thickness ratio along normal; groove = number of carved strands"""
    P=np.asarray(P,float); n=len(P); r=np.broadcast_to(np.asarray(r,float),(n,))
    T,N,B=frames(P)
    if up is not None:
        u=np.broadcast_to(np.asarray(up,float),P.shape); N=norm(u-T*(u*T).sum(-1,keepdims=True)); B=np.cross(T,N)
    a=np.linspace(0,2*np.pi,nu,endpoint=False)
    rr=1+(gd*np.cos(a*groove) if groove else 0*a)
    V=P[None]+(np.cos(a)*rr)[:,None,None]*(B*r[:,None])[None]+(np.sin(a)*rr)[:,None,None]*(N*r[:,None]*flat)[None]
    uv=np.stack(np.meshgrid(np.arange(nu)/nu,np.linspace(0,1,n),indexing='ij'),-1).reshape(-1,2)
    Fc=grid_faces(nu,n,True); V=V.reshape(-1,3)
    if caps:
        k=len(V); V=np.vstack([V,P[0],P[-1]]); uv=np.vstack([uv,[0,0],[0,1]])
        i=np.arange(nu); j=(i+1)%nu
        Fc=np.vstack([Fc,np.stack([j*n,i*n,np.full(nu,k),np.full(nu,-1)],1),np.stack([i*n+n-1,j*n+n-1,np.full(nu,k+1),np.full(nu,-1)],1)])
    return dict(V=V.astype(F),F=Fc.astype(np.int32),uv=uv.astype(F))
def lathe(prof,nu=96,disp=None,smooth=0):
    """prof [(r,z)...]; disp(theta,t,z)->delta r"""
    p=np.asarray(prof,float)
    if smooth: p=spline(p,smooth)
    a=np.linspace(0,2*np.pi,nu,endpoint=False); n=len(p); A,I=np.meshgrid(a,np.arange(n),indexing='ij')
    r=p[I,0]; z=p[I,1]
    if disp is not None: r=r+disp(A,I/(n-1),z)
    V=np.stack([r*np.sin(A),-r*np.cos(A),z],-1).reshape(-1,3)
    uv=np.stack([A/(2*np.pi),I/(n-1)],-1).reshape(-1,2)
    return dict(V=V.astype(F),F=grid_faces(nu,n,True)[:,::-1].copy(),uv=uv.astype(F))
def ico(sub=2):
    t=(1+5**.5)/2; v=[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]
    f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    V=norm(np.array(v,float)); Fc=np.array(f)
    for _ in range(sub):
        e={}; V=list(V); nf=[]
        def m(a,b):
            k=(min(a,b),max(a,b))
            if k not in e: e[k]=len(V); q=V[a]+V[b]; V.append(q/np.linalg.norm(q))
            return e[k]
        for a,b,c in Fc: x,y,z=m(a,b),m(b,c),m(c,a); nf+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        V=np.array(V); Fc=np.array(nf)
    return dict(V=V.astype(F),F=Fc.astype(np.int32),uv=np.zeros((len(V),2),F))
_ICO={k:ico(k) for k in (1,2,3,4)}
def balls(C,r,sub=2,sq=(1,1,1)):
    C=np.asarray(C,float); r=np.broadcast_to(np.asarray(r,float),(len(C),)); b=_ICO[sub]; n=len(b['V'])
    V=(b['V'][None]*np.array(sq)*r[:,None,None]+C[:,None]).reshape(-1,3)
    Fc=(b['F'][None]+np.arange(len(C))[:,None,None]*n).reshape(-1,3)
    return dict(V=V.astype(F),F=Fc.astype(np.int32),uv=np.zeros((len(V),2),F))
def resample(P,step):
    P=np.asarray(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(2,int(L[-1]/step)+1); t=np.linspace(0,L[-1],n)
    return np.stack([np.interp(t,L,P[:,i]) for i in range(3)],1)
def beads(P,r,gap=1.9,sub=2): return balls(resample(P,r*gap),r,sub)
def box(c,h,R=None,bev=0.0):
    s=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)*np.array(h)
    f=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],np.int32)
    V=s if R is None else s@np.asarray(R).T
    uv=np.zeros((8,2),F); return dict(V=(V+np.array(c)).astype(F),F=f,uv=uv)
def ring(R0,r,n=64,nu=12,z=0,arc=(0,2*np.pi),flat=1):
    a=np.linspace(arc[0],arc[1],n); P=np.stack([R0*np.sin(a),-R0*np.cos(a),np.full(n,z)],1); return tube(P,r,nu,flat,up=(0,0,1))
def sheet(P):
    """P (nu,nv,3) grid surface"""
    nu,nv=P.shape[:2]; uv=np.stack(np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'),-1).reshape(-1,2)
    return dict(V=P.reshape(-1,3).astype(F),F=grid_faces(nu,nv),uv=uv.astype(F))
