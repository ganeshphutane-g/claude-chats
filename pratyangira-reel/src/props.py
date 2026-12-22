"""Locations and props, all parametric. Metres, z up."""
import numpy as np, geo, body
from sdf import *
P0=lambda:{}
def add(P,k,m): P.setdefault(k,[]).append(m)
def done(P): return {k:geo.join(x) for k,x in P.items()}
def bx(c,h,R=None): return geo.box(c,h,R)
def moved(P,t=(0,0,0),R=None,s=1.0): return {k:geo.xf(m,R,t,s) for k,m in P.items()}
def merge(*Ps):
    r={}
    for p in Ps:
        for k,m in p.items(): r.setdefault(k,[]).append(m)
    return {k:geo.join(x) for k,x in r.items()}
# ---------- foliage
_LT=np.array([(0,0,0),(.30,.24,.05),(.38,.58,.02),(.0,1.0,-.10),(-.38,.58,.02),(-.30,.24,.05),(0,.30,-.02),(0,.62,-.05)],float); _LF=np.array([(0,1,6,-1),(1,2,7,6),(2,3,7,-1),(3,4,7,-1),(4,5,6,7),(5,0,6,-1)])
_PT=np.array([(0,0,0),(.24,.22,.03),(.46,.68,.09),(.0,.90,.02),(-.46,.68,.09),(-.24,.22,.03),(0,.30,-.02),(0,.62,-.03)],float)
def leaves(C,D,Nn,s,w=1.0,rs=None,petal=False):
    """C centres, D growth dirs, Nn normals; vectorised leaf mesh, col = per leaf random tint"""
    _LT=_PT if petal else globals()['_LT']; n=len(C); D=geo.norm(D); X=geo.norm(np.cross(D,Nn)); Nn=np.cross(X,D); s=np.broadcast_to(s,(n,)); V=C[:,None]+s[:,None,None]*(_LT[None,:,0:1]*w*X[:,None]+_LT[None,:,1:2]*D[:,None]+_LT[None,:,2:3]*Nn[:,None])
    Fc=np.where(_LF[None]>=0,_LF[None]+np.arange(n)[:,None,None]*8,-1).reshape(-1,4); r=(rs or np.random.RandomState(0)).rand(n,3); uv=np.tile(_LT[:,:2],(n,1))
    return dict(V=V.reshape(-1,3).astype(F),F=Fc.astype(np.int32),uv=uv.astype(F),col=np.repeat(r,8,0).astype(F))
def tree(h=6,spread=3.0,seed=0,trunk=.28,nleaf=16000,leaf=.16,levels=4,fork=.35,droop=.3,leafw=.9,lean=(0,0)):
    rs=np.random.RandomState(seed); wood=[]; tips=[]
    def grow(p,d,L,r,lv,weld=None):
        n=10; pts=[p]; dd=d; d0=None if weld is None else weld[2]
        for i in range(n): dd=geo.norm(dd+rs.normal(0,.10,3)+np.array([0,0,.03 if lv>1 else 0])); pts.append(pts[-1]+dd*L/n)
        pts=np.array(pts)
        if d0 is not None: q=np.linspace(0,1,n+1)[:,None]; pts=pts+(d0-d)*L*.42*q*np.exp(-3.2*q)   # leave the parent smoothly
        r1=r*.62; rr=np.linspace(r,r1,n+1)*(1+(.5*np.exp(-np.arange(n+1)*.9) if lv==levels else 0)); PT,RR=(pts,rr) if weld is None else (np.concatenate([weld[0],pts[1:]]),np.concatenate([weld[1],rr[1:]]))
        if lv<=2: tips.extend([(pts[i],dd,lv) for i in range(3,n+1)])
        def emit():
            m=len(PT)*2+4; q=np.linspace(0,1,m); wood.append(geo.tube(geo.spline(PT,m),np.interp(q,np.linspace(0,1,len(RR)),RR),16 if lv>1 else 6,groove=5 if len(PT)>25 else 0,gd=.10))
        if lv==0: emit(); return
        k=rs.randint(3,5) if lv>1 else 3; ph=rs.uniform(0,6.28)
        for i in range(k):
            a=ph+i/k*6.28+rs.uniform(-.4,.4); sp=rs.uniform(.45,.95)*spread/3.0; nd=geo.norm(dd*(1-.35*sp)+sp*np.array([np.cos(a),np.sin(a),rs.uniform(-.1,.35)])); at=pts[-1] if i<2 or lv==levels and False else pts[rs.randint(6,n)]; Lk=L*rs.uniform(.62,.82); rk=r1*(.93 if i==0 else rs.uniform(.65,.85)); grow(at,nd,Lk,rk,lv-1,(PT,RR,dd) if i==0 else None)
    grow(np.zeros(3),geo.norm(np.array([lean[0],lean[1],1.])),h*fork,trunk,levels)
    T=np.array([t[0] for t in tips]); TD=np.array([t[1] for t in tips]); i=rs.randint(0,len(T),nleaf); c=T[i]+rs.normal(0,.20*h/6*1.2,(nleaf,3)); cen=T.mean(0); out=geo.norm(c-cen); D=geo.norm(out*.8+TD[i]*.5+rs.normal(0,.5,(nleaf,3))+np.array([0,0,-droop])); Nn=geo.norm(out*.5+np.array([0,0,1.])+rs.normal(0,.45,(nleaf,3)))
    return dict(bark=geo.join(wood),leaf=leaves(c,D,Nn,leaf*rs.uniform(.7,1.25,nleaf),leafw,rs))
def jackfruit(c,s=.22,rs=None):
    c=np.array(c,float); m=geo.balls([(0,0,0)],1.0,4,(1,1,1.45)); V=m['V']; nn=geo.norm(V); b=np.maximum(0,np.sin(nn[:,2]*38)*np.sin(np.arctan2(nn[:,1],nn[:,0])*22)); m['V']=(V*(1+.05*b[:,None])*s+c+np.array([0,0,-s*1.3])).astype(F); return m,geo.tube([c+[0,0,.12],c],.018,6)
def banana(h=3.2,n=9,seed=0):
    rs=np.random.RandomState(seed); G=[geo.tube([(0,0,0),(.02,0,h*.3),(.03,.02,h*.62)],[.13,.10,.06],12)]; Lf=[]
    for i in range(n):
        a=i*2.4+rs.uniform(-.3,.3); e=rs.uniform(.9,1.35) if i>2 else 1.45; L=h*rs.uniform(.55,.75); t=np.linspace(0,1,40); out=np.array([np.cos(a),np.sin(a),0]); C=np.array([.03,.02,h*.60])+out*(L*t*np.cos(e*(1-.2*t)))[:,None]+np.array([0,0,1.])*(L*(t*np.sin(e)-.75*t**2.4))[:,None]
        T,_,_=geo.frames(C); S=geo.norm(np.cross(T,(0,0,1.))); Nn=np.cross(S,T); u=np.linspace(-1,1,13); w=.33*(h/3.2)*np.clip(np.sin(np.pi*np.clip((t-.12)/.88,0,1)**.75),0,1)**.7; X=C[None]+S[None]*(u[:,None]*w[None])[...,None]+Nn[None]*(-.35*np.abs(u)[:,None]**1.3*w[None]+.025*np.sin(t*60+i)[None]*np.abs(u)[:,None])[...,None]; m=geo.sheet(X); m['col']=np.repeat(rs.rand(1,3),len(m['V']),0).astype(F); m['col'][:,2]=np.repeat(np.abs(u),40); Lf.append(m); G.append(geo.tube(C,.022*(1-t*.8)+.003,6))
    return dict(stem=geo.join(G),leafb=geo.join(Lf))
def palm(h=9,seed=0,n=20):
    rs=np.random.RandomState(seed); t=np.linspace(0,1,40); C=np.stack([.6*t**2*rs.uniform(-1,1),.3*t**2*rs.uniform(-1,1),h*t],1); tr=geo.tube(C,.17-.06*t+.012*np.sin(t*160),14); top=C[-1]; Lf=[];st=[]
    for i in range(n):
        a=i*2.4; e=rs.uniform(-.25,1.25); L=h*.30*rs.uniform(.9,1.15); s=np.linspace(0,1,34); o=np.array([np.cos(a),np.sin(a),0]); R=top+o*(L*s*np.cos(e*(1-.5*s)))[:,None]+np.array([0,0,1.])*(L*(s*np.sin(e)-.62*s**2))[:,None]; st.append(geo.tube(R,.028*(1-s*.85),6)); T,_,_=geo.frames(R); S=geo.norm(np.cross(T,(0,0,1.)))
        k=np.linspace(3,33,64).astype(int); 
        for sd in(-1,1): Lf.append((R[k],geo.norm(S[k]*sd+T[k]*.55+np.array([0,0,-.45])),np.cross(S[k],T[k]),.62*(h/9)*np.sin(np.pi*np.clip(s[k]*.85+.12,0,1))))
    lf=leaves(np.concatenate([x[0] for x in Lf]),np.concatenate([x[1] for x in Lf]),np.concatenate([x[2] for x in Lf]),np.concatenate([x[3] for x in Lf]),.10,rs); nuts=geo.balls(top+np.stack([.25*np.cos(np.arange(7)*.9),.25*np.sin(np.arange(7)*.9),np.full(7,-.18)],1),.13,2); return dict(bark=tr,leaf=lf,stem=geo.join(st),nut=nuts)
def grass(n,area,h=.18,seed=0,hf=None,mask=None):
    rs=np.random.RandomState(seed); x=rs.uniform(area[0],area[1],n); y=rs.uniform(area[2],area[3],n)
    if mask is not None: k=mask(x,y); x,y=x[k],y[k]; n=len(x)
    z=hf(x,y) if hf else 0*x; a=rs.uniform(0,6.28,n); D=np.stack([.45*np.cos(a),.45*np.sin(a),np.ones(n)],1); return leaves(np.stack([x,y,z],1),D,np.stack([np.cos(a+1.5),np.sin(a+1.5),.2+0*x],1),h*rs.uniform(.5,1.4,n),.16,rs)
def bush(c,r=.6,n=1800,leaf=.12,seed=0,w=.8):
    rs=np.random.RandomState(seed); d=geo.norm(rs.normal(size=(n,3))); d[:,2]=np.abs(d[:,2]); c_=np.array(c)+d*r*rs.uniform(.6,1,(n,1))*np.array([1,1,.8]); return leaves(c_,d+rs.normal(0,.5,(n,3)),d+np.array([0,0,.6]),leaf*rs.uniform(.7,1.3,n),w,rs)
def terrain(x0,x1,y0,y1,hf,nx=260,ny=260):
    X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny),indexing='ij'); m=geo.sheet(np.stack([X,Y,hf(X,Y)],-1)); return m
def fallen(n,area,s=.09,seed=0,hf=None):
    rs=np.random.RandomState(seed); x=rs.uniform(area[0],area[1],n); y=rs.uniform(area[2],area[3],n); a=rs.uniform(0,6.28,n); return leaves(np.stack([x,y,(hf(x,y) if hf else 0*x)+.012],1),np.stack([np.cos(a),np.sin(a),rs.uniform(-.1,.25,n)],1),np.stack([rs.normal(0,.3,n),rs.normal(0,.3,n),np.ones(n)],1),s*rs.uniform(.6,1.3,n),.7,rs)
# ---------- lamps, puja objects
def diya(c=(0,0,0),s=.05):
    P={}; c=np.array(c,float); add(P,'clay',geo.xf(geo.lathe([(.01,0),(.55,.02),(.95,.35),(1.0,.55),(.90,.55),(.80,.36),(.02,.22)],40,lambda A,t,z:.22*np.exp(-((A-np.pi*0)/.28)**2)*(z>.2)+.22*np.exp(-((A-2*np.pi)/.28)**2)*(z>.2)),None,c,s)); add(P,'oil',geo.xf(geo.lathe([(.001,.46),(.86,.46)],32),None,c,s)); add(P,'wick',geo.tube([c+np.array([0,-.55*s,.45*s]),c+np.array([0,-1.05*s,.64*s])],.05*s,6)); return done(P)
def kuthu(h=1.1,wicks=5):
    """standing brass lamp"""
    p=[(.26,0),(.27,.03),(.22,.06),(.12,.10),(.05,.16),(.035,.22),(.07,.27),(.035,.32),(.03,.45),(.065,.50),(.03,.55),(.028,.70),(.06,.74),(.03,.78),(.05,.84),(.19,.88),(.20,.91),(.18,.915),(.05,.895),(.03,.93),(.045,.97),(.02,1.0),(.035,1.03),(.004,1.10)]; k=h/1.1; q=[p[0]]
    Q_=np.array([p[0]]+list(p)+[p[-1]],float); q=[p[0]]
    for i in range(1,len(Q_)-2):
        a,b,c,d=Q_[i-1:i+3]
        for t in np.linspace(0,1,9)[1:]: h_=t*t*(3-2*t); w_=.55*(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))+.45*(b+(c-b)*h_); q.append((max(w_[0],.003),w_[1]))
    m=geo.lathe([(a*k,b*k) for a,b in q],64); a=np.arange(wicks)/wicks*2*np.pi; F_=np.stack([.185*k*np.sin(a),-.185*k*np.cos(a),np.full(wicks,.915*k)],1); return dict(brass=m,wick=geo.balls(F_,.010*k,1)),F_
def hanging_lamp(drop=1.6,s=1.0):
    P={}; z=0; add(P,'brass',geo.lathe([(.004*s,.42*s),(.03*s,.40*s),(.02*s,.30*s),(.05*s,.26*s),(.02*s,.20*s),(.03*s,.06*s),(.15*s,.03*s),(.16*s,.0),(.12*s,-.03*s),(.03*s,-.07*s),(.004*s,-.12*s)],48)); L=np.stack([0*np.linspace(0,1,60),0*np.linspace(0,1,60),np.linspace(.42*s,drop,60)],1); add(P,'brass',geo.beads(L,.011*s,2.2,1)); a=np.arange(5)/5*2*np.pi; W=np.stack([.15*s*np.sin(a),-.15*s*np.cos(a),0*a+.03*s],1); return done(P),W
def garland(pts,r=.03,n=60,col='marigold',sag=0,k2='jasmine',alt=6):
    P={}; q=geo.resample(geo.spline(pts,n),r*1.5); i=np.arange(len(q)); a=(i//alt)%3!=2; rs=np.random.RandomState(1); add(P,col,geo.balls(q[a]+rs.normal(0,r*.12,(a.sum(),3)),r*rs.uniform(.9,1.15,a.sum()),2)); add(P,k2,geo.balls(q[~a],r*.9,2)); return done(P)
def pillar(h=3.2,w=.22,bands=True):
    P={}; add(P,'stone',bx((0,0,.18),(w*1.35,w*1.35,.18))); add(P,'stone',bx((0,0,.42),(w*1.15,w*1.15,.07))); d=lambda A,t,z:.012*np.cos(A*16)*((t>.18)&(t<.80)); add(P,'stone',geo.lathe([(w*a,.48+(h-1.1)*b) for a,b in((1.05,0),(1.08,.04),(.92,.07),(.90,.16),(1.02,.18),(.88,.21),(.84,.5),(.86,.78),(1.0,.81),(.9,.84),(1.05,.90),(1.25,.95),(1.05,1.0))],96,d,80)); add(P,'stone',bx((0,0,h-.54),(w*1.3,w*1.3,.08)))
    for sx,sy in((1,0),(-1,0),(0,1),(0,-1)): add(P,'stone',geo.tube(geo.spline([(sx*w*.8,sy*w*.8,h-.60),(sx*w*1.9,sy*w*1.9,h-.42),(sx*w*2.5,sy*w*2.5,h-.22),(sx*w*2.2,sy*w*2.2,h-.10)],16),np.linspace(.10,.07,16),8,.9))
    add(P,'stone',bx((0,0,h-.30),(w*1.05,w*1.05,.2))); add(P,'stone',bx((0,0,h-.05),(w*2.7,w*2.7,.05)))
    for z in(.72,h-.75): add(P,'gold',geo.xf(geo.beads(np.stack([w*1.08*np.sin(np.linspace(0,6.283,60)),w*1.08*np.cos(np.linspace(0,6.283,60)),np.zeros(60)],1),.017),None,(0,0,z)))
    return done(P)
def kalasha(s=1.0): return geo.lathe([(a*s,b*s) for a,b in((.16,0),(.18,.04),(.07,.10),(.10,.16),(.26,.30),(.28,.42),(.20,.54),(.08,.60),(.12,.66),(.07,.72),(.10,.84),(.03,1.0),(.004,1.18))],48,None,60)
def kudu(w,h,d):
    """horseshoe arch niche"""
    t=np.linspace(-.15*np.pi,1.15*np.pi,30); L=np.stack([-w*np.cos(t),0*t-d,h*.35+h*.62*np.sin(t)],1); return geo.join([geo.tube(L,w*.16,8),geo.balls([(0,-d,h*1.10)],w*.20,2)])
def statuette(s,seed=0):
    rs=np.random.RandomState(seed); q=rs.uniform(-1,1,6); return geo.join([geo.balls([(0,-.02,.86)],.095,2,(1,1,1.1)),geo.lathe([(.10,.93),(.11,.98),(.06,1.08),(.01,1.18)],16),geo.tube(geo.spline([(0,0,.80),(.02*q[0],0,.60),(.03*q[1],0,.42)],8),[.075,.13,.14,.12,.10,.11,.13,.13],10),geo.tube(geo.spline([(.05,0,.42),(.09+.04*q[2],-.05,.22),(.06,0,.0)],8),.065,8),geo.tube(geo.spline([(-.05,0,.42),(-.09+.04*q[3],-.05,.22),(-.06,0,.0)],8),.065,8),geo.tube(geo.spline([(.12,0,.72),(.27,-.03,.62+.1*q[4]),(.24,-.10,.80+.12*q[4])],8),.036,8),geo.tube(geo.spline([(-.12,0,.72),(-.27,-.03,.62+.1*q[5]),(-.24,-.10,.62+.12*q[5])],8),.036,8)])|{}
def gopuram(W=5.0,H=9.0,tiers=5,seed=0):
    """stepped south Indian tower. returns meshes by paint key"""
    P={}; D=W*.55; z=0; rs=np.random.RandomState(seed); b=2.5
    add(P,'granite',bx((-W*.33,0,b*.5),(W*.17,D/2,b*.5))); add(P,'granite',bx((W*.33,0,b*.5),(W*.17,D/2,b*.5))); add(P,'granite',bx((0,0,b*.93),(W*.5,D/2,b*.07)))
    for zz,e in((.12,.10),(.32,.05),(b*.88,.06),(b*.99,.14)): 
        for s in(-1,1): add(P,'granite',bx((s*W*.33,0,zz),(W*.17+e,D/2+e,.055)))
    for s in(-1,1):
        for x in(.19,.29,.39,.48): add(P,'granite',bx((s*W*x,-D/2-.03,b*.5),(.055,.06,b*.42))); add(P,'granite',bx((s*W*x,-D/2-.05,b*.86),(.10,.09,.05)))
        add(P,'goldp',bx((s*W*.165,-D/2-.02,b*.44),(.05,.10,b*.44)))
    add(P,'goldp',bx((0,-D/2-.02,b*.88),(W*.175,.10,.06))); z=b*1.0; th=(H-b)/ (tiers+.9)
    cols=['cream','terra','teal']
    for k in range(tiers):
        f=1-k*.125; w=W*f*.5; d=D*f*.5; hh=th*(1-.045*k); add(P,'cream',bx((0,0,z+hh*.5),(w*.90,d*.90,hh*.5)))
        add(P,'terra',bx((0,0,z+.05),(w*1.03,d*1.05,.05))); add(P,'teal',bx((0,0,z+.13),(w*.97,d*.99,.035))); add(P,'terra',bx((0,0,z+hh*.78),(w*1.0,d*1.02,.035))); add(P,'cream',bx((0,0,z+hh*.86),(w*1.05,d*1.08,.05))); add(P,'goldp',bx((0,0,z+hh*.92),(w*1.0,d*1.02,.02)))
        n=7-k if k<4 else 3
        if n%2==0: n+=1
        for i in range(n):
            x=(i-(n-1)/2)/((n-1)/2)*w*.84; mid=i==(n-1)//2; ww=w*.80/n; hh2=hh*(.60 if not mid else .74)
            for s in(-1,1): add(P,'cream' if not mid else 'goldp',bx((x+s*ww*.82,-d*.93,z+.16+hh2*.42),(ww*.13,.06,hh2*.42)))
            add(P,'dark',bx((x,-d*.905,z+.16+hh2*.4),(ww*.62,.015,hh2*.4))); sc=hh2*.86; add(P,['skinA','skinB','skinC'][rs.randint(3)] if not mid else 'skinA',geo.xf(statuette(1,seed*100+k*20+i),None,(x,-d*.97,z+.16),sc)); kd=kudu(ww*.62,hh*.30,0); add(P,'goldp' if mid else cols[(i+k)%3],geo.xf(kd,None,(x,-d*1.02,z+hh*(.60 if not mid else .72))))
        for s in(-1,1):
            add(P,'teal' if k%2 else 'terra',geo.xf(geo.lathe([(.30,0),(.33,.08),(.24,.30),(.27,.34),(.12,.55),(.02,.75)],24),None,(s*w*.93,-d*.9,z+hh*.92),hh*.45))
        z+=hh
    # barrel vault (shala) with kalashas
    f=1-tiers*.125; w=W*f*.5; d=D*f*.5; t=np.linspace(-.12*np.pi,1.12*np.pi,40); r=d*1.05; U=np.linspace(-1,1,30); X=np.stack([np.repeat((U*w*1.02)[:,None],40,1),np.repeat((-r*np.cos(t))[None],30,0),z+.32*r+np.repeat((r*np.sin(t))[None],30,0)+.02*np.cos(U*40)[:,None]],-1); add(P,'terra',geo.sheet(X)); add(P,'cream',bx((0,0,z+.08),(w*1.05,d*1.05,.08)))
    for s in(-1,1): kd=geo.xf(kudu(r*1.0,r*1.7,0),rotm(rz=90),(s*w*1.02,0,z)); add(P,'goldp',kd)
    add(P,'goldp',geo.xf(kudu(r*.75,r*1.25,0),None,(0,-r*1.03,z+.10))); add(P,'skinA',geo.xf(statuette(1,99),None,(0,-r*1.05,z+.2),r*.95))
    for i in range(5): add(P,'gold',geo.xf(kalasha(.62*W/5),None,((i-2)*w*.44,0,z+1.28*r)))
    return done(P)
def homa(s=1.0):
    P={}
    for i,(w,h) in enumerate(((.62,.10),(.52,.10),(.42,.10))):
        z=.10*i*2*.6+h*.6
        for sx,sy in((1,0),(-1,0),(0,1),(0,-1)): add(P,['brickr','brickw','brickr'][i],bx((sx*(w-.05),sy*(w-.05),.06+.12*i),((.05 if sx else w),(.05 if sy else w),.06)))
    rs=np.random.RandomState(3)
    for i in range(22): a=rs.uniform(0,6.28); d=np.array([np.cos(a),np.sin(a),0])*rs.uniform(.10,.28); add(P,'char',geo.tube([np.array([0,0,.16+rs.uniform(0,.22)])-d,np.array([0,0,.24+rs.uniform(0,.22)])+d],rs.uniform(.018,.035),7))
    add(P,'ember',geo.balls(np.stack([rs.uniform(-.3,.3,90),rs.uniform(-.3,.3,90),rs.uniform(.12,.22,90)],1),rs.uniform(.015,.035,90),1)); return {k:geo.xf(geo.join(x),None,(0,0,0),s) for k,x in P.items()}
def chillies(n,r=.35,hgt=.22,seed=0,s=.075):
    """heap of dry red chillies"""
    rs=np.random.RandomState(seed); G=[];S=[]
    for i in range(n):
        q=np.sqrt(rs.uniform(0,1)); a=rs.uniform(0,6.28); z=hgt*(1-q**1.6)*rs.uniform(.82,1.05); c=np.array([q*r*np.cos(a),q*r*np.sin(a),z+.01]); b=rs.uniform(0,6.28); d=np.array([np.cos(b),np.sin(b),rs.uniform(-.35,.35)]); d/=np.linalg.norm(d); sd=np.cross(d,(0,0,1.)); L=s*rs.uniform(.8,1.3); t=np.linspace(0,1,12); cv=rs.uniform(-.35,.35); P=c+d*((t-.5)*L)[:,None]+sd*(cv*L*(t-.5)**2)[:,None]+np.array([0,0,1.])*(.10*L*np.sin(t*7+i))[:,None]*.3; m=geo.tube(P,L*.115*np.sqrt(np.clip(1-t**2.2,0,1))*(1+.10*np.sin(t*24+i))+.0006,8,.8); m['col']=np.repeat(rs.rand(1,3),len(m['V']),0).astype(F); G.append(m); S.append(geo.tube([P[0],P[0]-d*L*.26+np.array([0,0,.05*L])],L*.028,5))
    return dict(chilli=geo.join(G),stalk=geo.join(S))
def plate(r=.3): return dict(brass=geo.lathe([(.001,.0),(r*.8,.0),(r*.95,.025),(r,.045),(r*.985,.05),(r*.93,.032),(r*.78,.010),(.001,.010)],80))
def petals(C,D,Nn,s,w,cup=.25,ruf=.0,tip=.55,nu=7,nv=8,rs=None):
    """curved petals as real sheets. C base, D growth dir, Nn face normal; tip = roundness of the end"""
    n=len(C); D=geo.norm(D); X=geo.norm(np.cross(D,Nn)); Nn=np.cross(X,D); s=np.broadcast_to(s,(n,)); rs=rs or np.random.RandomState(0)
    u,v_=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv),indexing='ij'); wd=(.16+.84*np.sin(np.pi*np.clip(v_*.62+.02,0,1))**1.1)*np.sqrt(np.clip(1-np.clip((v_-tip)/(1.001-tip),0,1)**2.4,0,1)); ph=rs.uniform(0,6.28,(n,1,1))
    x=u*wd*w*.5; y=v_*(1-.07*u**2)+.02*np.sin(u*9)*v_**4; z=cup*(v_**1.6)-.30*cup*(v_**4)*1.2+.16*w*u**2*wd+ruf*np.sin(u[None]*7+ph)*v_[None]**2.5-.03*np.exp(-(u*4)**2)*v_
    q=s[:,None,None]*rs.uniform(.90,1.10,(n,1,1)); V=C[:,None,None]+(q*x)[...,None]*X[:,None,None]+(q*y)[...,None]*D[:,None,None]+(q*np.broadcast_to(z,(n,nu,nv)))[...,None]*Nn[:,None,None]
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij'); k=(i*nv+j).ravel(); Fc=np.stack([k,k+1,k+nv+1,k+nv],1); Fc=(Fc[None]+np.arange(n)[:,None,None]*nu*nv).reshape(-1,4)
    uv=np.tile(np.stack([u*.5+.5,v_],-1).reshape(-1,2),(n,1)); return dict(V=V.reshape(-1,3).astype(F),F=Fc.astype(np.int32),uv=uv.astype(F),col=np.repeat(rs.rand(n,3),nu*nv,0).astype(F))
def flowers(n,area,s=.022,seed=0,z=0):
    """loose offering flowers: hibiscus (5 ruffled petals, stamen), marigold (packed rosette), jasmine (6 slim petals)"""
    rs=np.random.RandomState(seed); P={}; x=rs.uniform(area[0],area[1],n); y=rs.uniform(area[2],area[3],n); k=rs.randint(0,3,n)
    for xi,yi,j in zip(x,y,k):
        c=np.array([xi,yi,z+s*.10]); a0=rs.uniform(0,6.28); t=geo.norm(np.array([rs.normal(0,.10),rs.normal(0,.10)-.10,1.])); e1=geo.norm(np.cross(t,(0,1,.1))); e2=np.cross(t,e1); c=c+np.array([0,0,s*.10])
        def ring(m,r0,el,L,w,ph=0,**kw):
            a=np.arange(m)/m*6.283+a0+ph; R=np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2; return petals(c+R*r0*s+t*kw.pop('h',0)*s,R*np.cos(el)+t*np.sin(el),t*np.cos(el)-R*np.sin(el),L*s,w,rs=rs,**kw)
        if j==0:
            add(P,'hibiscus',ring(5,.05,.50,1.40,1.32,cup=-.16,ruf=.05,tip=.52,nu=11,nv=11)); d=geo.norm(t+.45*(np.cos(a0)*e1+np.sin(a0)*e2)); L=np.linspace(0,1.15,8)[:,None]*s; add(P,'hibiscus',geo.tube(c+d*L,.045*s,6)); b=c+d*np.linspace(.75,1.2,7)[:,None]*s+rs.normal(0,.07*s,(7,3)); add(P,'marigold',geo.balls(b,.055*s,1))
        elif j==1:
            for m,r0,el,L,w,h in((14,.34,.02,.72,.42,.0),(13,.28,.38,.62,.42,.08),(11,.20,.75,.52,.42,.14),(9,.11,1.08,.42,.42,.17),(5,.04,1.35,.32,.45,.18)): add(P,'marigold',ring(m,r0,el,L,w,rs.uniform(0,6),h=h,cup=.20,ruf=.03,tip=.55,nu=5,nv=6))
        else:
            add(P,'jasmine',ring(6,.06,.22,1.0,.46,cup=.16,ruf=.0,tip=.45,nu=7,nv=8)); add(P,'marigold',geo.balls([c+t*.06*s],.10*s,2,(1,1,.7)))
    return done(P)
# ---------- modern props
def scooter():
    P={}
    f=lambda p:smin(smin(ell(p*v(1,1,1),(0,.42,.62),(.17,.40,.20)),box(p,(0,.02,.33),(.15,.36,.045),.04),.08),box(p,(0,-.40,.62),(.17,.035,.30),.035,rotm(rx=-14)),.06); a,b=mesh(f,(-.5,-1,-.1),(.5,1.1,1.2),.012); add(P,'paint',dict(V=a,F=b))
    add(P,'paint',geo.tube([(0,-.40,.80),(0,-.33,1.0)],.055,14)); g=lambda p:smin(ell(p,(0,-.40,1.02),(.13,.12,.09)),cap(mx(p),(.0,-.36,1.03),(.26,-.30,1.04),.028,.022),.05); a,b=mesh(g,(-.45,-.7,.8),(.45,-.1,1.25),.010); add(P,'paint',dict(V=a,F=b))
    for s in(-1,1): add(P,'rubber',geo.tube([(s*.25,-.30,1.04),(s*.36,-.285,1.04)],.022,10)); add(P,'chrome',geo.tube([(s*.18,-.34,1.05),(s*.24,-.36,1.30)],.006,6)); add(P,'chrome',geo.balls([(s*.25,-.36,1.36)],.062,3,(1.15,.35,.85))); add(P,'mirror',geo.balls([(s*.25,-.343,1.36)],.054,3,(1.15,.18,.85))); add(P,'orange',geo.balls([(s*.15,.80,.60)],.035,2,(1,.7,.8)))
    f=lambda p:smin(box(p,(0,.36,.84),(.135,.34,.045),.045),ell(p,(0,.62,.87),(.12,.14,.05)),.04); a,b=mesh(f,(-.3,-.1,.7),(.3,.9,1.0),.010); add(P,'seat',dict(V=a,F=b))
    for y in(-.62,.55):
        X=rotm(ry=90); a=np.linspace(0,2*np.pi,60); add(P,'rubber',geo.tube(np.stack([0*a,y+.20*np.cos(a),.25+.20*np.sin(a)],1),.055,14)); add(P,'chrome',geo.xf(geo.lathe([(.01,-.05),(.15,-.045),(.16,0),(.15,.045),(.01,.05)],32),X,(0,y,.25)))
    add(P,'paint',geo.tube(np.stack([0*np.linspace(.3,2.8,20),-.62+.29*np.cos(np.linspace(.3,2.8,20)),.27+.29*np.sin(np.linspace(.3,2.8,20))],1),.085,10,.4)); add(P,'chrome',geo.tube([(0,-.60,.26),(0,-.42,.8)],.03,10))
    add(P,'tail',geo.balls([(0,.83,.66)],.055,3,(1.2,.45,.8))); add(P,'head',geo.balls([(0,-.505,1.02)],.075,3,(1,.4,1))); add(P,'plate',bx((0,.86,.50),(.11,.006,.055))); add(P,'chrome',geo.tube([(.12,.30,.30),(.15,.85,.30)],.035,12)); return done(P)
def car():
    """rounded 1950s style sedan"""
    P={}
    f=lambda p:smin(smin(ell(mx(p),(0,.0,.62),(.82,2.10,.40)),ell(p,(0,.15,1.05),(.66,1.05,.52)),.20),np.minimum(ell(mx(p),(.62,-1.25,.60),(.24,.62,.34)),ell(mx(p),(.62,1.30,.58),(.24,.60,.34))),.14); g=lambda p:smax(smax(f(p),-(p[...,2]-.26),.05),-np.minimum(cyl(mx(p),(.75,-1.3,.34),.37,.22,0,rotm(ry=90)),cyl(mx(p),(.75,1.3,.34),.37,.22,0,rotm(ry=90))),.03); a,b=mesh(g,(-1.1,-2.4,0),(1.1,2.4,1.8),.025); add(P,'carp',dict(V=a,F=b))
    w=lambda p:np.maximum(f(p)-.006,-(p[...,2]-1.03)); w2=lambda p:np.maximum(np.maximum(w(p),p[...,2]-1.40),-np.minimum(np.abs(np.abs(p[...,0])-.56)-.035+np.where(np.abs(p[...,1]-.15)>.8,0,9),9)); a,b=mesh(w2,(-1.1,-2.4,.9),(1.1,2.4,1.7),.02); add(P,'glassd',dict(V=a,F=b))
    for sx in(-1,1):
        for y in(-1.3,1.3): a=np.linspace(0,2*np.pi,40); add(P,'rubber',geo.tube(np.stack([0*a+sx*.70,y+.25*np.cos(a),.33+.25*np.sin(a)],1),.085,12)); add(P,'chrome',geo.xf(geo.lathe([(.01,0),(.17,.0),(.18,-.03)],24),rotm(ry=90*sx),(sx*.76,y,.33)))
        add(P,'tail',geo.balls([(sx*.62,1.86,.70)],.075,3,(.8,.5,1.3)))
    add(P,'chrome',geo.tube(geo.spline([(-.86,1.85,.42),(-.5,2.16,.42),(.5,2.16,.42),(.86,1.85,.42)],30),.05,10,.6)); add(P,'plate',bx((0,2.10,.60),(.24,.01,.06))); return done(P)
def cloth_bag(open_=0.0,s=1.0,h=.006,z0=0,drop=0.0,hang=False):
    """old man's jute/cloth jhola. open_ 0..1 pulls the mouth wide. hang: set down, handles already fallen to the sides"""
    P={}; w=.20; top=.40-drop
    def f(p):
        z=p[...,2]; t=np.clip(z/top,0,1); rx=w*(1.0+.10*np.sin(np.pi*t))*(1-.30*(1-open_)*t**2+.10*open_*t); ry=.13*(1.0+.15*np.sin(np.pi*t))*(1-.72*(1-open_)*t**1.6+.45*open_*t); an=np.arctan2(p[...,0],-p[...,1]); r=np.sqrt((p[...,0]/rx)**2+(p[...,1]/ry)**2); d=(r-1)*np.minimum(rx,ry)-.010*np.sin(an*9+3*noise(p*9))*t**1.2-.012*noise(p*v(14,14,7)); rim=.022*np.sin(an*2+.5)*open_+.010*np.sin(an*5); d=np.abs(d)-.0045; bot=np.maximum(ell(p,(0,0,.05),(w*1.02,.135,.055)),0*z-1)
        d=np.maximum(d,z-top-rim); d=np.maximum(d,.04-z); return smin(d,smax(ell(p,(0,0,.045),(w,.13,.05)),z-.05,.01),.012)
    a,b=mesh(f,(-.36,-.30,-.02),(.36,.30,.52),h); stripe=((a[:,2]>.07)&(a[:,2]<.10)|(a[:,2]>.115)&(a[:,2]<.125)|(a[:,2]>top-.06)&(a[:,2]<top-.045)).astype(F); add(P,'jute',dict(V=a,F=b,col=np.stack([stripe]*3,1)))
    for s_ in(-1,1):
        q=.13*(1+.40*open_)*s_*.9*(.35+.65*open_); L=geo.spline([(-.11,q,top-.04),(-.10,q*1.15+s_*.05*open_,top+.07-.09*open_),(0,q*1.3+s_*.12*open_,top+.20-.36*open_),(.10,q*1.15+s_*.05*open_,top+.07-.09*open_),(.11,q,top-.04)],40)
        if hang: o=open_; L=geo.spline([(-.11,q,top-.04),(-.112,s_*(.128+.080*o),top*.62),(-.055,s_*(.172+.10*o),top*.62*.42+.02),(0,s_*(.192+.15*o),.052-.034*o),(.055,s_*(.172+.10*o),top*.62*.42+.02),(.112,s_*(.128+.080*o),top*.62),(.11,q,top-.04)],60)
        add(P,'strap',geo.tube(L,.014,8,.4))
    return done(P)
def lamp_post(h=5.5): return dict(pole=geo.join([geo.tube(geo.spline([(0,0,0),(0,0,h*.7),(-.1,0,h*.95),(-.9,0,h)],40),np.linspace(.07,.04,40),10),geo.balls([(-1.05,0,h-.03)],.16,3,(1.5,.8,.5))]),bulb=geo.balls([(-1.05,0,h-.09)],.11,3,(1.4,.8,.4)))
def epole(h=7): return dict(pole=geo.join([geo.tube([(0,0,0),(0,0,h)],.10,8),bx((0,0,h-.5),(.9,.04,.05)),bx((0,0,h-1.1),(.6,.04,.05))]+[geo.balls([(x,0,h-.40)],.05,2,(1,1,1.6)) for x in(-.8,-.4,.4,.8)]))
def wire(a,b,sag=.6): t=np.linspace(0,1,40)[:,None]; P=np.array(a)*(1-t)+np.array(b)*t; P[:,2]-=sag*4*(t*(1-t))[:,0]; return geo.tube(P,.012,5)
def busstand():
    P={}; add(P,'concr',bx((0,0,.10),(2.3,1.0,.10))); add(P,'wallp',bx((0,.92,1.35),(2.2,.07,1.2))); add(P,'concr',bx((0,-.05,2.62),(2.5,1.25,.08))); add(P,'trimr',bx((0,-1.31,2.62),(2.5,.02,.13)))
    for x in(-2.05,2.05): add(P,'concr',bx((x,-.95,1.35),(.09,.09,1.2)))
    add(P,'concr',bx((0,.55,.62),(1.8,.24,.05))); 
    for x in(-1.4,0,1.4): add(P,'concr',bx((x,.58,.38),(.10,.18,.2)))
    add(P,'trimr',bx((0,.845,.95),(2.2,.005,.05))); 
    rs=np.random.RandomState(4)
    for i in range(7): add(P,['posterA','posterB','posterC'][i%3],bx((-1.7+.55*i+rs.uniform(-.08,.08),.842-.002*i,1.70+rs.uniform(-.2,.25)),(.20,.004,.27),rotm(ry=rs.uniform(-5,5)))) if i not in(3,) else None
    return done(P)
def shrineM(s=1.0):
    """Muneshwara: natural stones with turmeric, trident, bells, under tree"""
    P={}; rs=np.random.RandomState(5)
    f=lambda p:np.minimum(np.minimum(ell(p,(0,0,.34),(.22,.17,.40)),ell(p,(-.42,.05,.20),(.15,.12,.24))),ell(p,(.40,.02,.22),(.16,.13,.25)))-.045*fbm(p*5,3); a,b=mesh(f,(-.8,-.5,-.05),(.8,.5,.95),.012); q=np.zeros((len(a),3),F); q[:,0]=(np.abs(a[:,2]-.47)<.06)|(np.abs(a[:,2]-.30)<.025); q[:,1]=((a[:,0]**2+(a[:,2]-.47)**2)<.035**2)&(a[:,1]<0); add(P,'idolst',dict(V=a,F=b,col=q))
    add(P,'granite',bx((0,.05,-.10),(1.0,.55,.12))); add(P,'granite',bx((0,-.1,-.26),(1.25,.85,.08)))
    for x,h,k in((.72,1.5,.18),(.88,1.25,.15),(-.75,1.4,.17)): w=body.trishula(0,(h-.0)/k,1.0); [add(P,{'gold':'iron2','iron':'iron2'}[a_],geo.xf(m,None,(x,.15,-.1),k)) for a_,m in w.items()]; add(P,'lime',geo.balls([(x,.15,h*.88)],.035,2)); add(P,'kumk',bx((x,.13,h*.70),(.045,.004,.12)))
    g=garland([(-.18,-.16,.62),(-.12,-.20,.36),(0,-.22,.25),(.12,-.20,.36),(.18,-.16,.62)],.026); [add(P,k,m) for k,m in g.items()]; 
    for x in(-.35,.0,.35): [add(P,k,m) for k,m in diya((x,-.42,-.16),.05).items()]
    fl=flowers(34,(-.6,.6,-.7,-.25),.03,2,-.17); [add(P,k,m) for k,m in fl.items()]; return moved(done(P),s=s)
def shrineC():
    """small painted Chowdeshwari shrine: stone goddess in niche, tiny tower"""
    P={}; 
    for s in(-1,1): add(P,'whitew',bx((s*.62,0,.75),(.16,.55,.75)))
    add(P,'whitew',bx((0,.45,.75),(.62,.10,.75))); add(P,'whitew',bx((0,0,1.56),(.90,.68,.09))); add(P,'terra',bx((0,-.02,1.68),(.80,.58,.05))); add(P,'granite',bx((0,-.1,.08),(1.0,.85,.09)))
    for i,w in enumerate((.62,.46,.30)): add(P,'cream',bx((0,0,1.82+.22*i),(w,w*.7,.10))); add(P,'terra',bx((0,0,1.94+.22*i),(w*1.06,w*.75,.02))); add(P,'teal',geo.xf(kudu(w*.30,.18,0),None,(0,-w*.72,1.76+.22*i)))
    add(P,'terra',geo.xf(geo.lathe([(.24,0),(.28,.10),(.22,.26),(.08,.36),(.01,.40)],40),None,(0,0,2.42))); add(P,'gold',geo.xf(kalasha(.24),None,(0,0,2.78)))
    f=lambda p:smin(smin(ell(p,(0,.05,.98),(.115,.10,.14)),smin(ell(p,(0,.08,.66),(.17,.11,.20)),ell(p,(0,.02,.40),(.30,.20,.13)),.10),.05),chain(mx(p),[(.15,.05,.76),(.25,-.02,.60),(.20,-.12,.52)],[.045,.04,.035],.02),.03)-.004*noise(p*30); a,b=mesh(f,(-.4,-.25,.2),(.4,.3,1.2),.009); add(P,'idolb',dict(V=a,F=b)); add(P,'silkr',dict(V=mesh(lambda p:np.maximum(f(p)-.012,p[...,2]-.60),(-.4,-.3,.2),(.4,.3,.7),.010)[0],F=mesh(lambda p:np.maximum(f(p)-.012,p[...,2]-.60),(-.4,-.3,.2),(.4,.3,.7),.010)[1]))
    add(P,'gold',geo.xf(geo.lathe([(.12,0),(.125,.05),(.09,.12),(.095,.14),(.05,.22),(.01,.28)],40),None,(0,.05,1.06))); a=np.linspace(0,np.pi,30); add(P,'gold',geo.tube(np.stack([.34*np.cos(a),0*a+.18,.72+.52*np.sin(a)],1),.022,8)); add(P,'eyew',geo.balls([(-.045,-.045,.99),(.045,-.045,.99)],.017,2,(1.3,.6,.8))); add(P,'dark',geo.balls([(-.045,-.055,.99),(.045,-.055,.99)],.008,2)); add(P,'kumk',geo.balls([(0,-.05,1.05)],.014,2,(1,.4,1))); add(P,'gold',geo.tube([(-.02,-.055,.955),(.02,-.055,.955)],.006,6))
    g=garland([(-.16,-.10,.86),(-.10,-.17,.62),(0,-.20,.52),(.10,-.17,.62),(.16,-.10,.86)],.024); [add(P,k,m) for k,m in g.items()]; g=garland([(-.50,-.60,1.46),(-.25,-.62,1.30),(0,-.62,1.44),(.25,-.62,1.30),(.50,-.60,1.46)],.028); [add(P,k,m) for k,m in g.items()]
    for x in(-.42,.42): [add(P,k,m) for k,m in diya((x,-.62,.17),.05).items()]
    fl=flowers(26,(-.5,.5,-.85,-.45),.028,4,.17); [add(P,k,m) for k,m in fl.items()]; return done(P)
def basket(r=.26,fruit='mango',seed=0):
    P={}; rs=np.random.RandomState(seed); add(P,'cane',geo.lathe([(.01,0),(r*.72,.0),(r*.95,.16),(r*1.0,.22),(r*.94,.22),(r*.70,.03),(.01,.03)],90,lambda A,t,z:.007*np.sign(np.sin(A*24))*np.sin(z*170)))
    n=34; q=np.sqrt(rs.rand(n)); a=rs.uniform(0,6.28,n); C=np.stack([q*r*.78*np.cos(a),q*r*.78*np.sin(a),.20+.13*(1-q**2)],1); add(P,fruit,geo.balls(C,.062*rs.uniform(.85,1.1,n),3,(1,.85,1.15))); return done(P)
