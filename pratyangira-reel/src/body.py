"""Hands, arms, weapons, seated goddess idol, cosmic form."""
import numpy as np, geo, lion, gold
from sdf import *
FL=[(.165,.50,.40),(.055,.535,.455),(-.06,.52,.42),(-.165,.47,.33)]
POSE=dict(open=[(4,6,4)]*4,relax=[(18,24,14),(22,28,18),(26,32,20),(30,36,22)],fist=[(78,92,55),(82,92,55),(82,92,55),(80,90,55)],cup=[(30,34,20),(30,34,20),(32,34,20),(36,34,22)],pinch=[(48,52,24),(50,52,24),(30,34,20),(22,26,16)],namaste=[(1,3,2)]*4,hold=[(55,62,35),(58,64,35),(58,64,35),(56,62,35)])
THUMB=dict(open=(.62,-.10,.62,10),relax=(.52,-.34,.70,18),fist=(.18,-.78,.55,60),cup=(.55,-.42,.62,20),pinch=(.16,-.62,.78,10),namaste=(.12,-.12,.95,2),hold=(.30,-.75,.55,35))
def hand_sdf(q,pose='relax',s=1.0,thin=1.0):
    """local frame: wrist at 0, fingers +Z, palm faces -Y, thumb +X"""
    p=q/s; d=box(p,(0,0,.29),(.205,.075,.215),.07); d=smin(d,box(p,(0,.0,.07),(.13,.075,.12),.07),.10)
    d=smin(d,ell(p,(.12,-.055,.20),(.10,.075,.17)),.06); d=smin(d,ell(p,(-.13,-.05,.18),(.07,.06,.16)),.05)
    for (x,z,L),c in zip(FL,POSE[pose]):
        b=np.array([x,0,z-.02]); a=0; pts=[b]; sp=x*.35*(1 if pose in('open','relax','cup') else .1)
        for l,an in zip((.46,.30,.24),c):
            a+=np.radians(an); dr=np.array([sp*np.cos(a),-np.sin(a),np.cos(a)]); dr/=np.linalg.norm(dr); pts.append(pts[-1]+dr*L*l)
        r=np.array([.062,.056,.050,.040])*thin*(.92 if x<-.1 else 1); f=chain(p,pts,r,.02); 
        for j in(1,2): f=smin(f,sph(p,pts[j],r[j]*1.06),.02)
        d=smin(d,f,.035)
    tx,ty,tz,b=THUMB[pose]; D=np.array([tx,ty,tz]);D/=np.linalg.norm(D); a=np.array([.13,-.03,.10]); m=a+D*.24; bd=np.radians(b); D2=D*np.cos(bd)+np.array([-.6,-.5,.5])*np.sin(bd); D2/=np.linalg.norm(D2); e=m+D2*.17; t=e+D2*.12
    d=smin(d,chain(p,[a,m,e,t],[.082,.066,.058,.044],.02),.05)
    return d*s
def frameR(z,y):
    """rotation whose local Z=z (fingers) and local -Y=palm dir y"""
    z=geo.norm(np.array(z,float)); y=-np.array(y,float); y=geo.norm(y-z*(y@z)); x=np.cross(y,z); return np.stack([x,y,z],1).astype(F)
def arm(sh,el,wr,zf,palm,pose='fist',left=False,r=(.30,.235,.215,.13),hs=1.0,h=.02,thin=1.0):
    """returns mesh + hand frame. left mirrors thumb"""
    sh,el,wr=[np.array(a,float) for a in(sh,el,wr)]; R=frameR(zf,palm); mir=np.array([-1 if left else 1,1,1],F)
    md=sh+(el-sh)*.45; fm=el+(wr-el)*.28
    def f(p):
        d=chain(p,[sh,md,el],[r[0],r[0]*.95,r[1]],.05); d=smin(d,chain(p,[el,fm,wr],[r[1],r[2]*1.05,r[3]],.05),.06)
        q=((p-v(*wr))@R)*mir; return smin(d,hand_sdf(q,pose,hs,thin),.07)
    P=np.stack([sh,el,wr,wr+R[:,2]*hs*1.05]); lo=P.min(0)-.42; hi=P.max(0)+.42
    a,b=mesh(f,lo,hi,h); return dict(V=a,F=b),dict(R=R*mir[None],t=wr,s=hs)
def place(m,H,off=(0,0,0),R=None,s=1):
    """put object (axis +Z = shaft) into a gripping hand: shaft along local X"""
    B=np.stack([np.array([0,1,0]),np.array([0,0,1]),np.array([1,0,0])],1).astype(float) # obj z->x
    if R is not None: B=B@R
    c=np.array([0,-.20,.48])*H['s']; W=H['R']@B; t=H['t']+H['R']@c+W@np.array(off,float); return geo.xf(m,W,t,s)
# ---------------- weapons, shaft along +Z, grip at 0
def blade(P,w,th,nv=None):
    """flat double edged blade along polyline P, width w(t) in local x, thickness th"""
    P=np.asarray(P,float); n=len(P); w=np.asarray(w); T=geo.norm(np.gradient(P,axis=0)); S=np.stack([T[:,2],0*T[:,0],-T[:,0]],1)
    c=[P-S*w[:,None],P+np.array([0,-th,0])*np.minimum(1,w/w.max()*2)[:,None],P+S*w[:,None],P+np.array([0,th,0])*np.minimum(1,w/w.max()*2)[:,None]]
    V=np.stack(c,0).reshape(-1,3); return dict(V=V.astype(F),F=geo.grid_faces(4,n,True),uv=np.zeros((4*n,2),F))
def trishula(L0=-1.7,L1=2.3,s=1.0):
    G=[geo.tube(np.array([[0,0,L0],[0,0,L1]]),.050*s,14)]
    for z in(L0,L1-.12,L1-.25): G.append(geo.balls([(0,0,z)],.10*s,2,(1,1,.7)))
    t=np.linspace(0,1,40); I=[]
    I.append(blade(np.stack([0*t,0*t,L1+t*1.25*s],1),s*(.045+.105*np.sin(np.pi*np.clip(t*1.5,0,1))*(t<.67)+.105*np.clip((1-t)/.33,0,1)*(t>=.67))*np.clip((1-t)*8,0,1)+.002,.035*s))
    for k in(-1,1):
        P=np.stack([k*s*(.52*np.sin(np.pi*t**.8*.62)),0*t,L1+s*(t**1.4*1.02-.10*np.sin(np.pi*t))],1); I.append(blade(P,s*(.05+.075*np.sin(np.pi*np.clip(t*1.15,0,1)))*np.clip((1-t)*6,0,1)+.002,.035*s))
    G.append(geo.lathe([(.02,L1-.1),(.13*s,L1-.02),(.09*s,L1+.08),(.14*s,L1+.12),(.02,L1+.2)],24)); return dict(gold=geo.join(G),iron=geo.join(I))
def sword(s=1.0,curve=.35,L=2.4):
    t=np.linspace(0,1,50); P=np.stack([curve*t**2*s,0*t,(.38+L*t)*s],1); w=s*(.10+.09*np.sin(np.pi*np.clip(t*.9+.1,0,1))+.05*t)*np.clip((1-t)*7,0,1)+.002
    G=[geo.tube([(0,0,-.32*s),(0,0,.32*s)],.055*s,12),geo.balls([(0,0,-.38*s)],.10*s,2),geo.lathe([(.01,.28*s),(.26*s,.30*s),(.28*s,.35*s),(.08*s,.42*s)],32)]
    return dict(gold=geo.join(G),iron=blade(P,w,.04*s))
def damaru(s=1.0):
    p=[(.30,-.36),(.33,-.36),(.33,-.31),(.09,0),(.33,.31),(.33,.36),(.30,.36)]; w=geo.lathe([(a*s,b*s) for a,b in p],40); G=[]
    for z in(-.335,.335): G.append(geo.beads(np.stack([.335*s*np.sin(np.linspace(0,6.28,50)),.335*s*np.cos(np.linspace(0,6.28,50)),np.full(50,z*s)],1),.022*s))
    a=np.linspace(0,2*np.pi,16,endpoint=False); G+=[geo.tube([(.33*s*np.sin(x),.33*s*np.cos(x),-.31*s),(.10*s*np.sin(x+.2),.10*s*np.cos(x+.2),0),(.33*s*np.sin(x+.4),.33*s*np.cos(x+.4),.31*s)],.010*s,6) for x in a]
    dr=geo.join([geo.lathe([(.001,z*s),(.31*s,z*s)],40) for z in(-.362,.362)]); G.append(geo.tube([(0,0,0),(.32*s,0,.12*s),(.42*s,0,.30*s)],.012*s,6)); G.append(geo.balls([(.42*s,0,.31*s)],.04*s,2))
    return dict(wood=w,gold=geo.join(G),ivory=dr)
def pasha(s=1.0):
    """serpent noose"""
    t=np.linspace(0,1,120); a=-2*np.pi*.92*t-np.pi*.96; P=np.stack([.62*s*np.sin(a),.05*np.sin(a*3),(.95+.72*np.cos(a))*s],1); P=np.vstack([geo.spline([(.05*s,0,-.7*s),(-.06*s,0,-.35*s),(.05*s,0,0),P[0]],30)[:-1],P]); n=len(P); r=s*.065*np.clip(np.linspace(.25,3,n),0,1); r[-12:]=s*.065*(1+.9*np.sin(np.linspace(0,np.pi,12)))
    b=geo.tube(P,r,16,.8); hd=P[-1]; hood=geo.balls([hd+[0,0,.05*s]],.19*s,3,(1,.35,1.1)); ey=geo.balls([hd+[.06*s,-.07*s,.10*s],hd+[-.06*s,-.07*s,.10*s]],.02*s,2); return dict(snake=geo.join([b,hood]),ruby=ey)
def kapala(s=1.0):
    a=geo.lathe([(.02,-.20*s),(.18*s,-.17*s),(.30*s,-.02*s),(.33*s,.14*s),(.30*s,.15*s),(.26*s,.0),(.02,-.1*s)],48); g=[geo.beads(np.stack([.335*s*np.sin(np.linspace(0,6.28,60)),.335*s*np.cos(np.linspace(0,6.28,60)),np.full(60,.13*s)],1),.025*s)]; f=geo.lathe([(.001,.11*s),(.28*s,.11*s)],40); return dict(ivory=a,gold=geo.join(g),kum=f)
def chakra(s=1.0):
    n=16; a=np.linspace(0,2*np.pi,120); r=.62*s; G=[geo.tube(np.stack([r*np.sin(a),0*a,.55*s+r*np.cos(a)],1),.05*s,10),geo.balls([(0,0,.55*s)],.14*s,3,(1,.5,1))]; I=[]
    for i in range(n):
        x=i/n*2*np.pi; d=np.array([np.sin(x),0,np.cos(x)]); G.append(geo.tube([np.array([0,0,.55*s])+d*.1*s,np.array([0,0,.55*s])+d*r],.022*s,6)) if i%2==0 else None; t=np.linspace(0,1,8); I.append(blade(np.array([0,0,.55*s])+d*(r+t*.24*s)[:,None],.09*s*(1-t)+.002,.03*s))
    G.append(geo.tube([(0,0,-.3*s),(0,0,0)],.04*s,8)); return dict(gold=geo.join(G),iron=geo.join(I))
def gada(s=1.0): 
    return dict(gold=geo.join([geo.tube([(0,0,-.8*s),(0,0,1.1*s)],.055*s,12),geo.lathe([(a*s,(1.0+b)*s) for a,b in((.03,0),(.16,.04),(.12,.10),(.34,.28),(.40,.50),(.34,.72),(.12,.88),(.16,.93),(.05,1.05),(.004,1.2))],96,lambda A,t,z:.035*s*np.cos(A*8)*np.sin(np.pi*np.clip(t*1.2-.1,0,1)))]+[geo.balls([(0,0,-.85*s)],.11*s,2)]))
def spear(s=1.0):
    t=np.linspace(0,1,30); return dict(wood=geo.tube([(0,0,-1.8*s),(0,0,2.2*s)],.045*s,10),iron=blade(np.stack([0*t,0*t,(2.2+t*.9)*s],1),s*.17*np.sin(np.pi*np.clip(t*.93+.07,0,1))**.8+.002,.04*s),gold=geo.join([geo.balls([(0,0,2.2*s),(0,0,-1.8*s)],.09*s,2)]))
def shield(s=1.0):
    r=.80*s; m=geo.lathe([(.001,-.22*s),(.3*s,-.19*s),(.6*s,-.08*s),(r,.03*s),(r*.97,.06*s),(.6*s,-.03*s),(.001,-.15*s)],72); a=np.linspace(0,2*np.pi,90); G=[geo.beads(np.stack([k*np.sin(a),k*np.cos(a),np.full(90,z)],1),.035*s) for k,z in((r*.97,.03*s),(.45*s,-.15*s))]; G.append(geo.balls([(0,0,-.2*s)],.13*s,3)); X=rotm(rx=90); return dict(crimson=geo.xf(m,X),gold=geo.xf(geo.join(G),X))
def bell(s=1.0): return dict(gold=geo.join([geo.tube([(0,0,-.3*s),(0,0,.35*s)],.05*s,10),geo.lathe([(a*s,-b*s) for a,b in((.02,.3),(.10,.34),(.16,.45),(.19,.62),(.27,.80),(.25,.82),(.02,.7))],40),geo.balls([(0,0,.4*s)],.09*s,2)]))
def lotus(s=1.0,rows=((8,.30,75),(10,.42,50),(12,.5,25)),r0=.08):
    G=[]
    for k,(n,L,el) in enumerate(rows):
        for i in range(n):
            a=(i+.5*(k%2))/n*2*np.pi; e=np.radians(el); u,w=np.meshgrid(np.linspace(-1,1,9),np.linspace(0,1,14),indexing='ij'); wd=.20*L*2.2*np.sin(np.pi*np.clip(w*.86+.08,0,1))**.8*(1-.15*w); x=u*wd; out=r0+w*L*np.cos(e)+.10*L*(1-w)*w; up=w*L*np.sin(e)+.35*np.abs(u)**2*wd-.12*L*np.cos(e)*w**2*-1
            X=np.stack([x*np.cos(a)+out*np.sin(a),x*np.sin(a)-out*np.cos(a),up],-1)*np.array([s,s,s]); G.append(geo.sheet(X))
    return dict(petal=geo.join(G),gold=geo.balls([(0,0,.05*s)],.09*s,2))
WEAP=dict(trishula=trishula,sword=sword,damaru=damaru,pasha=pasha,kapala=kapala,chakra=chakra,gada=gada,spear=spear,shield=shield,bell=bell)
# ---------------- goddess
def torso_sdf(p):
    q=mx(p)
    d=cap(q,(0,.12,-.7),(0,.06,-1.45),.44,.42); d=smin(d,ell(q,(0,.05,-2.15),(1.02,.60,.80)),.25); d=smin(d,cap(q,(.35,.05,-1.62),(1.18,.08,-1.80),.26,.33),.22)
    d=smin(d,ell(q,(.46,-.36,-2.30),(.44,.36,.42)),.20); d=smin(d,ell(q,(0,.02,-3.25),(.66,.46,.75)),.35); d=smin(d,ell(q,(0,.05,-4.35),(1.12,.78,.72)),.40)
    d=smax(d,-sph(q,(0,-.47,-3.72),.05),.05); return d
def blouse_sdf(p):
    d=torso_sdf(p)-.045; b=np.maximum(p[...,2]+1.72-.10*np.abs(p[...,0])**2*1.2,-(p[...,2]+2.98)); return smax(d,b,.05)
def pallu_sdf(p):
    x,z=p[...,0],p[...,2]; d=torso_sdf(p)-.085; u=(x*.80+(z+2.75)*-.62); w=(x*.62+(z+2.75)*.80)
    f=.022*np.sin(u*34+1.5*noise(p*1.5)+w*1.5); band=np.maximum(np.maximum(u-.40,-.62-u),-(z+4.05)); band=np.maximum(band,z+1.42); return smax(d-f,band,.05)
def surfY(x,z,off=.03):
    ys=np.linspace(-1.6,.3,240); P=np.stack(np.broadcast_arrays(np.asarray(x)[:,None],ys[None],np.asarray(z)[:,None]),-1).astype(F).reshape(-1,3)
    d=np.minimum(np.minimum(torso_sdf(P),blouse_sdf(P)),pallu_sdf(P)).reshape(len(x),-1)-off; k=np.argmax(d<0,1); k=np.where((d<0).any(1),k,200); return ys[k]
def legs_sdf(p,folds=1.0):
    q=mx(p); hip=v(.50,.0,-4.75);kn=v(2.45,-1.05,-5.12);an=v(.35,-1.95,-5.30)
    a=chain(q,[hip,(hip+kn)/2+v(0,-.05,.12),kn],[.74,.66,.47],.2); b=chain(q,[kn,(kn+an)/2,an],[.46,.36,.26],.1); d=smin(a,b,.28); d=smin(d,ell(q,(0,-.4,-5.0),(1.3,1.0,.45)),.4); d=smax(d,-(q[...,2]+5.62),.08)
    ba=kn-hip; t=((q-hip)@ba)/float(ba@ba); w=np.clip(1-np.abs(t-.5)*1.4,0,1); ph=t*34+2.2*noise(q*1.3)+np.arctan2(q[...,2]+4.9,q[...,1])*1.6; return d-folds*(.030*np.sin(ph)*w+.012*np.sin(ph*2.3+1)*w)
def zari_legs(V):
    q=np.abs(V[:,0]); hip=np.array([.5,0,-4.75]);kn=np.array([2.45,-1.05,-5.12]);an=np.array([.35,-1.95,-5.3]); Q=np.c_[q,V[:,1:]]
    ba=kn-hip; t=((Q-hip)@ba)/(ba@ba); bb=an-kn; s=np.clip(((Q-kn)@bb)/(bb@bb),0,1); ds=np.linalg.norm(Q-(kn+s[:,None]*bb),axis=1)
    f=(ds<.46)&(V[:,1]<-1.0); m=((s>.70)&(s<.94)&f).astype(float); m=np.maximum(m,((s>.60)&(s<.64)&f).astype(float))
    ang=np.arctan2(V[:,2]+4.95,V[:,1]+.9); bt=((np.abs(((t*9)%1)-.5)*2)**2+(np.abs(((ang*3.2+.5*np.floor(t*9))%1)-.5)*2)**2<.16)&~f; return np.maximum(m,bt.astype(float))
def fan(n=11):
    """front pleats of the saree falling over the pedestal lip, with gold border"""
    U,W=np.meshgrid(np.linspace(-1,1,n*24),np.linspace(0,1,60),indexing='ij'); L=1.75
    wd=.34+.62*W**.8; ph=U*n*np.pi/2; amp=.035+.075*W; tri=np.arcsin(.96*np.sin(ph))/(np.pi/2)
    hang=np.clip((W-.36)/.64,0,1); y0=-1.75-1.02*np.sin(np.clip(W/.36,0,1)*np.pi/2)-.10*np.sin(hang*np.pi*.6); z0=-4.86-.42*(1-np.cos(np.clip(W/.36,0,1)*np.pi/2))-1.12*hang
    X=np.stack([U*wd+.03*np.sin(W*5+ph),y0-amp*tri*(.6+.4*W)+.20*U**2,z0+.10*np.abs(U)**2-.05*np.cos(ph*2)*hang*0],-1)
    m=geo.sheet(X); z=((W>.86)&(W<.985))|((W>.78)&(W<.81))|(np.abs(U)>.965); m['col']=np.stack([z.ravel().astype(F)]*3,1); return m
def pedestal(r=2.95,z=-5.62,petals=22):
    G=[]; P=[]
    for k,(dz,sg) in enumerate(((-.02,1),(-.05,-1))):
        for i in range(petals):
            a=(i+.5*k)/petals*2*np.pi; u,w=np.meshgrid(np.linspace(-1,1,13),np.linspace(0,1,18),indexing='ij'); L=.62; wd=.47*np.sin(np.pi*np.clip(w*.80+.20,0,1))**.7*(r/2.95); x=u*wd; bul=.22*np.sin(np.pi*w*.9)*(1-u**2*.6); out=r-.30+bul+.30*w**2; zz=z-.62+sg*(w*L)
            X=np.stack([x*np.cos(a)+out*np.sin(a),x*np.sin(a)-out*np.cos(a)*.82,zz],-1); P.append(geo.sheet(X)); e=np.stack([X[0],X[-1]]); G.append(geo.tube(np.vstack([X[0][2:],X[-1][::-1][:-2]]),.022,6))
    el=lambda m:dict(m,V=m['V']*np.array([1,.82,1],F))
    G.append(el(geo.beads(np.stack([(r-.08)*np.sin(np.linspace(0,6.2832,200)),(r-.08)*np.cos(np.linspace(0,6.2832,200)),np.full(200,z-.62)],1),.065)))
    b=el(geo.lathe([(.01,z-1.75),(r*1.12,z-1.75),(r*1.14,z-1.55),(r*1.02,z-1.45),(r*.98,z-1.28),(r*.90,z-1.25),(r*.85,z-.9),(r*.85,z-.3),(r*.92,z+.02),(r*.88,z+.06),(.01,z+.06)],120)); G.append(el(geo.beads(np.stack([(r*1.03)*np.sin(np.linspace(0,6.2832,200)),(r*1.03)*np.cos(np.linspace(0,6.2832,200)),np.full(200,z-1.40)],1),.05)))
    return dict(petalg=geo.join(P),gold=geo.join(G),base=b)
def jewels(y0=0):
    """torso ornaments"""
    G=[];g=[]
    def loop(w,drop,z0,yb,n=70,bust=0):
        a=np.linspace(-1,1,n); x=w*np.sin(a*np.pi/2); z=z0-drop*np.cos(a*np.pi/2)**.9+.12*np.abs(a)**4; y=surfY(x,z,.045); y=np.convolve(np.pad(y,4,'edge'),np.ones(9)/9,'valid')-.03; return np.stack([x,y,z],1)
    for w,dr,z0,yb,r,pn,ps in((.44,.12,-1.22,-.02,.05,0,0),(.62,.32,-1.32,-.02,.034,1,.15),(.86,.72,-1.44,.06,.034,0,0),(.92,.98,-1.46,.10,.036,1,.17),(.98,1.9,-1.50,.13,.045,1,.15)):
        n,x=gold.necklace(loop(w,dr,z0,yb),r,pn,ps); G.append(n); g+=x
    P=loop(.98,1.9,-1.5,.15); G.append(geo.balls([P[30]+[0,-.05,-.22]],.17,3,(1,.45,1.2))); g.append((np.array([P[30]+[0,-.12,-.22]]),.085))
    # waist belt
    a=np.linspace(0,2*np.pi,160); E=lambda z,kx,ky:np.stack([kx*np.sin(a),.03-ky*np.cos(a),z+.05*np.cos(a)*0],1)
    for z,kx,ky,r in((-3.90,1.02,.70,.05),(-4.14,1.12,.80,.05)): G.append(geo.beads(E(z,kx,ky),r))
    n,x=gold.necklace(E(-4.02,1.09,.76)[::-1],.045,1,.16); G.append(n); g+=x; G.append(geo.balls([(0,-.84,-4.02)],.24,3,(1,.35,1))); g.append((np.array([[0,-.95,-4.02]]),.11))
    return G,g
def goddess(kind='idol',h=.018,open_=1.0,pedestal_=True,seed=3):
    """kind idol: 4 arms seated. kind cosmic: 16 arms, blazing mane"""
    P={}; 
    def put(k,m): P.setdefault(k,[]).append(m)
    L=lion.build(open_,h=.014,mane_kw=dict(L=1.0 if kind=='idol' else 1.35,seed=seed,curl=1.0 if kind=='idol' else 1.3))
    for k,m in L.items(): put(k,m)
    c,g=gold.crown(); cz=(0,.10,.86); put('gold',geo.xf(c,None,cz)); put('ruby',geo.xf(gold.gems_mesh(g),None,cz))
    for s in(-1,1): put('gold',gold.earring((s*1.0,-.28,-.12),.26))
    a,b=mesh(torso_sdf,(-1.7,-1.1,-5.2),(1.7,1.0,-.6),h); put('skin',dict(V=a,F=b)); a,b=mesh(blouse_sdf,(-1.7,-1.2,-3.2),(1.7,1.0,-1.2),h)
    P0=mesh(pallu_sdf,(-1.7,-1.4,-4.3),(1.7,1.1,-1.3),h); uu=P0[0][:,0]*.80-(P0[0][:,2]+2.75)*.62; zz=(uu>.26)|(uu<-.50)|((np.abs((uu*7)%1-.5)<.10)&(np.abs((P0[0][:,2]*4.5)%1-.5)<.12)); put('silk',dict(V=P0[0],F=P0[1],col=np.stack([zz.astype(F)]*3,1)))
    z=((a[:,2]<-2.84)|((a[:,2]>-1.88+.12*np.abs(a[:,0])**2*1.2)&(np.abs(a[:,0])<1.6))).astype(F); put('silkB',dict(V=a,F=b,col=np.stack([z]*3,1)))
    G,g=jewels(); [put('gold',x) for x in G]; put('ruby',gold.gems_mesh(g))
    if kind=='idol':
        a,b=mesh(legs_sdf,(-3.3,-2.6,-5.9),(3.3,1.2,-3.9),.022); z=zari_legs(a).astype(F); put('silk',dict(V=a,F=b,col=np.stack([z]*3,1))); put('silk',fan())
        arms=[((-1.22,.12,-1.84),(-2.15,.10,-2.60),(-2.42,-.62,-1.30),(.25,-1,.10),(1,.2,0),'fist',False,'trishula'),((1.22,.12,-1.84),(2.15,.10,-2.60),(2.42,-.62,-1.30),(-.25,-1,.10),(-1,.2,0),'fist',True,'pasha'),
              ((-1.18,-.05,-1.95),(-1.78,-.30,-3.25),(-1.78,-1.40,-2.95),(-.06,-.12,1),(0,-1,-.1),'open',False,None),((1.18,-.05,-1.95),(1.80,-.25,-3.30),(1.22,-1.45,-3.75),(-.75,-.65,.0),(0,-.1,1),'cup',True,'kapala')]
        if pedestal_:
            for k,m in pedestal().items(): put({'petalg':'copper','base':'stone'}.get(k,k),m)
    else:
        arms=[]; W=['trishula','sword','chakra','gada','spear','shield','damaru','bell']; W2=['pasha','sword','shield','spear','chakra','gada','bell','kapala']
        n=8
        for s,ws in((1,W),(-1,W2)):
            for i in range(n):
                th=np.radians(78-i*20.5); R1=1.55; R2=1.75; el=np.array([s*(1.15+R1*np.cos(th)*1.0),.35-.05*i,-1.9+R1*np.sin(th)*.85]); th2=th+np.radians(18); wr=el+np.array([s*R2*np.cos(th2),-.55-.05*i,R2*np.sin(th2)]); ax=geo.norm(wr-el)
                up=geo.norm(np.array([s*np.cos(th2)*.75,0,np.sin(th2)*.8+.75])); z_=np.array([0,-1.,0]); arms.append(((s*1.2,.10,-1.86),el,wr,tuple(z_),tuple(np.cross(z_,up)*(1 if s>0 else -1)),'fist',s>0,ws[i]))
    for sh,el,wr,zf,pl,ps,lf,w in arms:
        m,H=arm(sh,el,wr,zf,pl,ps,lf,h=.020 if kind=='idol' else .026,hs=1.0); put('skin',m)
        sh,el,wr=map(np.array,(sh,el,wr)); put('gold',gold.bangle(sh+(el-sh)*.55,el-sh,.31,.045,3)); put('gold',gold.bangle(el+(wr-el)*.86,wr-el,.185,.034,4))
        if w:
            W=WEAP[w]()
            for k,m in W.items():
                if w=='kapala' and kind=='idol': m2=geo.xf(m,None,H['t']+H['R']@np.array([0,-.36,.42]))
                elif w=='shield': m2=geo.xf(m,None,H['t']+H['R']@np.array([0,-.3,.4]))
                else:
                    # keep weapon upright-ish : grip axis from hand
                    m2=place(m,H)
                put(k,m2)
    return {k:geo.join(x) for k,x in P.items()}
def standing_skirt(z0=-4.02,z1=-11.6):
    """cosmic form: long pleated silk saree falling from the waist, with gold zari borders and a front pleat fan"""
    na,nz=900,260; a=np.linspace(-np.pi,np.pi,na); v=np.linspace(0,1,nz); z=z0+(z1-z0)*v; rx=np.interp(v,[0,.035,.12,.24,.45,.70,1],[.98,1.10,1.40,1.50,1.42,1.55,2.25]); ry=rx*np.interp(v,[0,.2,1],[.72,.80,.84]); A,V=np.meshgrid(a,v,indexing='ij'); RX=rx[None]; RY=ry[None]
    am=np.interp(v,[0,.05,.3,1],[.010,.018,.045,.13])[None]; w=np.sin(A*21+1.3*np.sin(A*3+1)+V*1.8)*.62+np.sin(A*37+2.1*np.sin(A*2)+V*2.6)*.38; sw=.10*V*V*np.sin(A*2+.6); r=1+am*w+sw
    X=np.stack([RX*r*np.sin(A),-RY*r*np.cos(A)+.05,np.broadcast_to(z[None],A.shape)+.05*V*np.sin(A*21)],-1); m=geo.sheet(X); u=(A/np.pi*9)%1; q=(V*17+.5*np.floor(A/np.pi*9))%1; zz=((V>.905)&(V<.985)|(V>.875)&(V<.888)|(((u-.5)**2*1.0+(q-.5)**2*1.0)<.035)&(V>.10)&(V<.85)).astype(np.float32); m['col']=np.repeat(zz.reshape(-1,1),3,1).astype(np.float32)
    # front pleats: a folded fan tucked at the waist
    nb,nv=420,240; b=np.linspace(-1,1,nb); vv=np.linspace(.03,1,nv); B,VV=np.meshgrid(b,vv,indexing='ij'); W=np.interp(vv,[0,.1,.4,1],[.30,.36,.46,.86])[None]; d=np.interp(vv,[0,.1,1],[.05,.07,.17])[None]; tri=np.abs(((B*7.0+.25)%1)-.5)*2; f=np.interp(vv,v,ry)[None]
    Y=-f*1.07-d*(.35+tri)*(1-.25*B**2)-.05; X2=np.stack([W*B+.05*np.sin(VV*5)*VV+.02*tri,Y,np.broadcast_to((z0+(z1-z0)*vv)[None],B.shape)],-1); n=geo.sheet(X2); z2=((np.abs(B)>.90)|(VV>.905)&(VV<.985)|(VV>.875)&(VV<.888)).astype(np.float32); n['col']=np.repeat(z2.reshape(-1,1),3,1).astype(np.float32)
    # hanging waist sash ends and a jewelled hip belt
    t=np.linspace(-np.pi*.98,np.pi*.98,240); belt=[geo.beads(np.stack([1.17*np.sin(t),-.90*np.cos(t)+.05,-4.42-.16*np.cos(t)-.0*t],1),.062),geo.beads(np.stack([1.36*np.sin(t),-1.08*np.cos(t)+.05,-4.82-.34*np.cos(t)**2*(np.cos(t)>0)],1),.045)]
    dr=[geo.beads(np.stack([np.full(9,1.38*np.sin(q)),np.full(9,-1.13*np.cos(q)+.05),-4.86-.34*np.cos(q)**2-np.linspace(.05,.5,9)],1),np.linspace(.045,.075,9) if False else .05) for q in np.linspace(-1.25,1.25,13)]
    return {'silk':geo.join([m,n]),'gold':geo.join(belt+dr)}
