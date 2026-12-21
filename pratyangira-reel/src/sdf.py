"""Signed-distance-field sculpting toolkit. Every organic form in the film is built here from math, no assets."""
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from skimage.measure import marching_cubes
F=np.float32
def v(*a): return np.array(a,dtype=F)
def length(p): return np.sqrt((p*p).sum(-1))
# ---------- operators
def smin(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k
    return np.minimum(a,b)-h*h*k*0.25
def smax(a,b,k): return -smin(-a,-b,k)
def U(*d):
    r=d[0]
    for x in d[1:]: r=np.minimum(r,x)
    return r
def SU(k,*d):
    r=d[0]
    for x in d[1:]: r=smin(r,x,k)
    return r
def SS(k,a,b): return smax(a,-b,k)      # a minus b
# ---------- transforms (move point into local frame)
def rotm(rx=0,ry=0,rz=0):
    rx,ry,rz=np.radians([rx,ry,rz])
    cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    X=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Z=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return (Z@Y@X).astype(F)
def loc(p,t=(0,0,0),r=None):
    q=p-v(*t)
    return q if r is None else q@r      # R^T p
def mx(p):                               # mirror in x
    q=p.copy(); q[...,0]=np.abs(q[...,0]); return q
# ---------- primitives
def sph(p,c,r): return length(p-v(*c))-r
def ell(p,c,r,R=None):
    q=loc(p,c,R); r=v(*r)
    k0=length(q/r); k1=length(q/(r*r))
    return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(p,a,b,ra,rb=None):
    """tapered capsule"""
    a=v(*a);b=v(*b); rb=ra if rb is None else rb
    pa=p-a; ba=b-a; h=np.clip((pa@ba)/max(float(ba@ba),1e-9),0,1)
    return length(pa-h[...,None]*ba)-(ra+(rb-ra)*h)
def chain(p,pts,rs,k=0.0):
    d=None
    for i in range(len(pts)-1):
        c=cap(p,pts[i],pts[i+1],rs[i],rs[i+1]); d=c if d is None else (smin(d,c,k) if k>0 else np.minimum(d,c))
    return d
def box(p,c,h,r=0.0,R=None):
    q=np.abs(loc(p,c,R))-(v(*h)-r)
    return length(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def torus(p,c,R0,r,R=None,sx=1,sy=1):
    q=loc(p,c,R)
    a=np.sqrt((q[...,0]/sx)**2+(q[...,1]/sy)**2)-R0
    return np.sqrt(a*a+q[...,2]**2)-r
def cyl(p,c,r,h,rr=0.0,R=None,r2=None):
    q=loc(p,c,R); r2=r if r2 is None else r2
    t=np.clip((q[...,2]/h+1)/2,0,1)
    dx=np.sqrt(q[...,0]**2+q[...,1]**2)-(r+(r2-r)*t)+rr; dz=np.abs(q[...,2])-h+rr
    return np.minimum(np.maximum(dx,dz),0)+np.sqrt(np.maximum(dx,0)**2+np.maximum(dz,0)**2)-rr
def lathe(p,prof,c=(0,0,0),R=None):
    """surface of revolution about z. prof: [(z,r)...] ascending z, exact-ish"""
    q=loc(p,c,R); r=np.sqrt(q[...,0]**2+q[...,1]**2); z=q[...,2]
    zs=np.array([a for a,_ in prof],F); rs=np.array([b for _,b in prof],F)
    rr=np.interp(z,zs,rs).astype(F)
    d=(r-rr)*0.7
    return np.maximum(d,np.maximum(zs[0]-z,z-zs[-1]))
# ---------- noise
_perm=np.random.RandomState(7).permutation(4096).astype(np.int32)
_g=np.random.RandomState(8).normal(size=(4096,3)).astype(F); _g/=np.linalg.norm(_g,axis=1,keepdims=True)
def noise(p):
    i=np.floor(p).astype(np.int32); f=p-i; u=f*f*f*(f*(f*6-15)+10); r=np.zeros(p.shape[:-1],F)
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1):
                h=_perm[(_perm[(_perm[(i[...,0]+dx)&4095]+i[...,1]+dy)&4095]+i[...,2]+dz)&4095]
                g=_g[h]; w=(u[...,0] if dx else 1-u[...,0])*(u[...,1] if dy else 1-u[...,1])*(u[...,2] if dz else 1-u[...,2])
                r+=w*(g[...,0]*(f[...,0]-dx)+g[...,1]*(f[...,1]-dy)+g[...,2]*(f[...,2]-dz))
    return r
def fbm(p,o=4):
    s=0;a=.5
    for _ in range(o): s=s+a*noise(p); p=p*2.03+11.3; a*=.5
    return s
# ---------- meshing
def mesh(f,lo,hi,h,B=16,pad=2.0):
    lo=np.array(lo,F);hi=np.array(hi,F); n=np.ceil((hi-lo)/h/B).astype(int); N=n*B+1
    g=np.full(N,1.0,F)
    bi=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3)
    cen=lo+(bi+.5)*B*h; dc=np.concatenate([f(c.astype(F)) for c in np.array_split(cen,max(1,len(cen)//60000))])
    rad=B*h*0.87
    sel=np.abs(dc)<rad*pad
    for b,d in zip(bi[~sel],dc[~sel]):
        if d<0: g[b[0]*B:(b[0]+1)*B+1,b[1]*B:(b[1]+1)*B+1,b[2]*B:(b[2]+1)*B+1]=-1
    o=np.stack(np.meshgrid(*[np.arange(B+1)]*3,indexing='ij'),-1).astype(F).reshape(-1,3)*h
    S=bi[sel]
    def work(ch):
        P=(lo+ch[:,None,:]*(B*h)+o[None]).astype(F); return ch,f(P.reshape(-1,3)).reshape(len(ch),B+1,B+1,B+1)
    with ThreadPoolExecutor(4) as ex:
        for ch,d in ex.map(work,np.array_split(S,max(1,len(S)//24))):
            for b,x in zip(ch,d): g[b[0]*B:(b[0]+1)*B+1,b[1]*B:(b[1]+1)*B+1,b[2]*B:(b[2]+1)*B+1]=x
    V,Fc,_,_=marching_cubes(g,0.0,spacing=(h,h,h))
    return (V+lo).astype(F),Fc[:,::-1].astype(np.int32)
