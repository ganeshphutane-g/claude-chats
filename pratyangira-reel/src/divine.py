"""Narasimha (rage / shanta), Sharabha, Gandaberunda"""
import numpy as np, geo, lion, gold, body
from sdf import *
def mtorso(p):
    q=mx(p); d=cap(q,(0,.15,-.7),(0,.10,-1.5),.52,.55); d=smin(d,ell(q,(0,.08,-2.2),(1.35,.72,.95)),.3); d=smin(d,cap(q,(.4,.1,-1.55),(1.55,.12,-1.85),.38,.48),.25)
    d=smin(d,ell(q,(.52,-.50,-2.10),(.56,.28,.40)),.12); d=smin(d,ell(q,(0,.05,-3.4),(.92,.58,.95)),.35); d=smin(d,ell(q,(0,.08,-4.5),(1.05,.75,.6)),.3)
    for i,z in enumerate((-2.85,-3.22,-3.60)): d=smin(d,ell(q,(.25,-.525+.02*i,z),(.26,.085,.215)),.12)
    d=smax(d,-cap(q,(0,-.72,-2.0),(0,-.68,-3.9),.03,.03),.08); d=smax(d,-sph(q,(0,-.66,-3.95),.05),.05); return d
def surf(f,x,z,off):
    ys=np.linspace(-1.8,.4,260); P=np.stack(np.broadcast_arrays(np.asarray(x)[:,None],ys[None],np.asarray(z)[:,None]),-1).astype(F).reshape(-1,3); d=f(P).reshape(len(x),-1)-off; k=np.argmax(d<0,1); return ys[np.where((d<0).any(1),k,220)]
def neck(f,w,drop,z0,r,pn=0,ps=.15,off=.05):
    a=np.linspace(-1,1,80); x=w*np.sin(a*np.pi/2); z=z0-drop*np.cos(a*np.pi/2)**.9+.12*np.abs(a)**4; y=surf(f,x,z,off); y=np.convolve(np.pad(y,4,'edge'),np.ones(9)/9,'valid')-.03; return gold.necklace(np.stack([x,y,z],1),r,pn,ps)
def dhoti(p):
    q=mx(p); a=chain(q,[(.45,.05,-4.5),(1.15,-.35,-6.4),(1.25,-.1,-8.6)],[.78,.66,.42],.2); d=smin(a,ell(q,(0,.05,-4.75),(1.12,.82,.55)),.3); w=np.clip((-4.7-p[...,2])*1.5,0,1); return d-w*.035*np.sin(p[...,2]*7+q[...,0]*9+3*noise(p*.9))
def narasimha(mode='rage',h=.022):
    P={}; put=lambda k,m:P.setdefault(k,[]).append(m); calm=1.0 if mode=='calm' else 0.0
    L=lion.build(0 if calm else 1.25,h=.014,mane_kw=dict(L=1.0 if calm else 1.35,seed=11,curl=.6 if calm else 1.3),calm=calm,eye3=False)
    for k,m in L.items(): put(k,m)
    c,g=gold.crown(); put('gold',geo.xf(c,None,(0,.10,.86))); put('ruby',geo.xf(gold.gems_mesh(g),None,(0,.10,.86)))
    for s in(-1,1): put('gold',gold.earring((s*1.0,-.28,-.12),.26))
    # naamam on forehead
    t=np.linspace(0,1,30); put('ivory',geo.tube(np.stack([.10*np.sin(np.pi*(t-.5)),-.955+.02*np.abs(t-.5),.98-.42*np.sin(np.pi*t)],1),.018,8)); put('kum',geo.tube([(0,-.975,.62),(0,-.93,.96)],.016,8))
    a,b=mesh(mtorso,(-2.2,-1.3,-5.3),(2.2,1.1,-.6),h); put('skin',dict(V=a,F=b)); a,b=mesh(dhoti,(-2.4,-1.5,-9.2),(2.4,1.3,-4.0),.03); zz=((np.abs(((a[:,2]*1.0)%1.3)-.1)<.05)|(np.abs(a[:,2]+8.7)<.2)).astype(F); put('silkY',dict(V=a,F=b,col=np.stack([zz]*3,1)))
    for w,dr,z0,r,pn,ps in((.55,.2,-1.25,.05,0,0),(.8,.5,-1.35,.04,1,.17),(1.05,1.0,-1.5,.045,1,.19),(1.15,2.0,-1.55,.055,1,.17)): n,x=neck(mtorso,w,dr,z0,r,pn,ps); put('gold',n); put('ruby',gold.gems_mesh(x)) if x else None
    a=np.linspace(0,2*np.pi,160)
    for z,kx,ky in((-4.2,1.1,.80),(-4.42,1.16,.86)): put('gold',geo.beads(np.stack([kx*np.sin(a),.06-ky*np.cos(a),0*a+z],1),.055))
    put('gold',geo.balls([(0,-.88,-4.3)],.26,3,(1,.4,1))); put('ruby',geo.balls([(0,-1.0,-4.3)],.12,3,(1,.5,1)))
    # garland
    x=np.linspace(-1,1,50); pts=np.stack([1.2*np.sin(x*np.pi/2),0*x,-1.5-3.3*np.cos(x*np.pi/2)**.8],1); pts[:,1]=np.minimum(surf(mtorso,pts[:,0],np.maximum(pts[:,2],-4.4),.10),-.2); q=geo.resample(pts,.13); put('marigold',geo.balls(q,.115,2,(1,.8,1)))
    arms=[]
    if calm:
        arms=[((-1.55,0,-1.85),(-2.2,-.2,-3.4),(-1.95,-1.5,-2.9),(-.05,-.1,1),(0,-1,-.1),'open',False,None),((1.55,0,-1.85),(2.2,-.2,-3.5),(1.7,-1.5,-4.2),(.1,-.5,-1),(0,-1,.3),'open',True,None),
              ((-1.5,.2,-1.8),(-2.7,.2,-2.2),(-2.8,-.3,-.7),(.2,-1,.1),(1,.2,0),'fist',False,'chakra'),((1.5,.2,-1.8),(2.7,.2,-2.2),(2.8,-.3,-.7),(-.2,-1,.1),(-1,.2,0),'fist',True,'gada')]
    else:
        for s in(-1,1):
            for i,(e,w,z_,pl) in enumerate([((2.7,.0,-1.0),(3.5,-.9,.5),(.25,-.45,1),(-.3,-1,-.4)),((3.1,.15,-2.0),(4.5,-.8,-1.2),(.6,-.5,.7),(-.4,-1,0)),((2.9,.1,-3.1),(4.2,-1.0,-3.4),(.8,-.6,.1),(0,-1,.6))]): sg=np.array([s,1,1]); arms.append((np.array((1.55,.05+.1*i,-1.85))*sg,np.array(e)*sg,np.array(w)*sg,np.array(z_)*sg,np.array(pl)*sg,'claw',s>0,None))
    body.POSE['claw']=[(12,40,45),(8,40,45),(8,40,45),(14,40,45)]; body.THUMB['claw']=(.75,-.35,.45,30)
    for sh,el,wr,zf,pl,ps,lf,w in arms:
        m,H=body.arm(sh,el,wr,zf,pl,ps,lf,h=.024,r=(.44,.34,.33,.18),hs=1.25,thin=1.15); put('skin',m); sh,el,wr=[np.array(x,float) for x in(sh,el,wr)]
        put('gold',gold.bangle(sh+(el-sh)*.5,el-sh,.46,.055,3)); put('gold',gold.bangle(el+(wr-el)*.84,wr-el,.27,.045,4))
        if w: [put(k,body.place(m2,H)) for k,m2 in body.WEAP[w](1.15).items()]
    return {k:geo.join(x) for k,x in P.items()}
# ----------- wings
def feather(root,dirv,L,w,nrm,curve=.15,n=16,tip=.0):
    d=geo.norm(np.array(dirv,float)); nm=geo.norm(np.array(nrm,float)); s=geo.norm(np.cross(d,nm)); t=np.linspace(0,1,n); u=np.linspace(-1,1,7)
    C=np.array(root)+d*(t*L)[:,None]+s*(curve*L*t**2)[:,None]; wd=w*np.clip(np.sin(np.pi*(t*.80+.10))**.6*np.clip((1-t)*4.5,0,1)**.6,0.02,1)
    X=C[None]+s*(u[:,None,None]*wd[None,:,None])+nm*(.22*wd[None,:]*(1-u[:,None]**2)+.0)[:,:,None]; m=geo.sheet(X); m['col']=np.stack([np.repeat(np.linspace(0,1,n)[None],7,0).ravel()]*2+[np.repeat(np.abs(u)[:,None],n,1).ravel()],1).astype(F); return m
def wing(s=1,span=7.0,up=.9,seed=0,layers=True):
    """s=+1 right side. returns (feathers with col=(t along feather, t, |u|)), arm bone curve"""
    rs=np.random.RandomState(seed); B=geo.spline([(0,0,0),(span*.26,.25,span*.34*up),(span*.52,.1,span*.47*up),(span*.80,-.25,span*.80*up)],60); G=[]
    def pt(t): i=t*(len(B)-1); a=int(min(i,len(B)-2)); return B[a]+(B[a+1]-B[a])*(i-a)
    for lay,(n,L0,L1,w,y,t0) in enumerate(((26,.42,.86,.055,.00,.0),(28,.30,.50,.050,-.10,.0),(32,.18,.28,.042,-.18,.02),(38,.10,.15,.034,-.25,.02),(44,.06,.08,.026,-.31,.02))):
        for i in range(n):
            t=t0+(1-t0)*i/(n-1); L=span*(L0+(L1-L0)*t**1.3)*rs.uniform(.95,1.05); a=np.radians(-100+ (128*t**1.7)*up+rs.uniform(-2,2)); d=np.array([np.cos(a),.05*np.sin(i),np.sin(a)]); G.append(feather(pt(t)+np.array([0,y-.004*i,0]),d,L,span*w*(1.0+.25*t),(0,-1,.05),curve=-.10*(1-t)))
    m=geo.join(G); V=m['V'].copy(); V[:,0]*=s; m['V']=V; B=B.copy(); B[:,0]*=s; bone=geo.tube(B,np.linspace(.30,.10,60)*span/7,14); return m,bone
def talon(c,s=1.0,flip=1):
    G=[];N=[]; c=np.array(c,float)
    for a in(-35,0,35,180):
        r=np.radians(a); d=np.array([np.sin(r)*flip,-np.cos(r),0]); P=geo.spline([c,c+d*.45*s+[0,0,.05*s],c+d*.85*s+[0,0,-.18*s]],12); G.append(geo.tube(P,np.linspace(.17,.11,12)*s,10)); N.append(lion.tooth(P[-1],P[-1]+d*.18*s+np.array([0,0,-.42*s]),.11*s,d*.10*s))
    return geo.join(G),geo.join(N)
def sharabha():
    P={}; put=lambda k,m:P.setdefault(k,[]).append(m)
    for k,m in lion.build(1.1,h=.016,mane_kw=dict(L=1.25,seed=21,curl=1.2)).items(): put(k,m)
    # matted jata bun, crescent moon, serpent
    put('mane',geo.lathe([(.75,.95),(.72,1.25),(.62,1.5),(.70,1.7),(.55,2.05),(.30,2.3),(.02,2.42)],96,lambda A,t,z:.05*np.sin(A*14+z*9),60)); put('gold',geo.beads(np.stack([.76*np.sin(np.linspace(0,6.28,100)),.10-.80*np.cos(np.linspace(0,6.28,100)),np.full(100,.98)],1),.05)); put('gold',geo.beads(np.stack([.70*np.sin(np.linspace(0,6.28,100)),-.70*np.cos(np.linspace(0,6.28,100)),np.full(100,1.5)],1),.045))
    t=np.linspace(-1,1,40); P0=np.stack([.32*np.sin(t*2.2),np.full(40,-.86),1.95-.32*np.cos(t*2.2)],1); put('moon',geo.tube(P0,.085*np.cos(t*np.pi/2)**.7+.004,12,.5,up=(0,-1,0)))
    a,b=mesh(mtorso,(-2.2,-1.3,-5.3),(2.2,1.1,-.6),.026); put('skin',dict(V=a,F=b))
    f=lambda p:smin(chain(mx(p),[(.5,.1,-4.95),(1.08,-.50,-6.1),(1.02,.28,-7.35),(1.3,-.15,-8.3)],[.78,.62,.36,.25],.3),ell(p,(0,.3,-4.8),(1.2,.9,.8)),.3); a,b=mesh(f,(-2.6,-1.8,-8.8),(2.6,1.5,-3.8),.03); put('skin',dict(V=a,F=b))
    hipc=lambda p:smax(np.minimum(f(p),mtorso(p))-.07-.03*np.sin(np.arctan2(p[...,0],-p[...,1])*30+p[...,2]*2.5),np.maximum(p[...,2]+3.98,-(p[...,2]+6.75-.42*np.abs(p[...,0])+.12*np.sin(p[...,0]*5))),.05); a,b=mesh(hipc,(-2.8,-2.1,-7.2),(2.8,1.7,-3.8),.03); zz=((a[:,2]>-4.25)|(a[:,2]<-6.53+.42*np.abs(a[:,0])-.12*np.sin(a[:,0]*5))).astype(F); put('silkY',dict(V=a,F=b,col=np.stack([zz]*3,1)))
    sash=lambda n:0
    for s in(-1,1):
        T,Nn=talon((s*1.3,-.2,-8.35),1.25); put('skin',T); put('ivory',Nn); w,bn=wing(s,9.5,1.0,5+s); put('wingR' if s>0 else 'wingL',geo.xf(w,None,(s*.9,.75,-2.2))); put('skin',geo.xf(bn,None,(s*.9,.75,-2.2)))
        m,H=body.arm((s*1.55,.05,-1.85),(s*2.75,.0,-3.1),(s*3.35,-1.2,-1.95),(s*.12,-.12,1),(-s*.10,-1,-.05),'open',s>0,h=.026,r=(.50,.38,.35,.20),hs=1.30,thin=1.15); put('skin',m); put('gold',gold.bangle((s*2.12,.03,-2.44),(s*1.2,-.05,-1.25),.50,.06,3)); put('gold',gold.bangle((s*3.27,-1.04,-2.10),(s*.6,-1.2,1.15),.27,.05,3))
    for w,dr,z0,r,pn,ps in((.8,.5,-1.35,.05,0,0),(1.05,1.2,-1.5,.05,1,.2)): n,x=neck(mtorso,w,dr,z0,r,pn,ps); put('gold',n); put('ruby',gold.gems_mesh(x)) if x else None
    a=np.linspace(0,2*np.pi,160); [put('gold',G_) for G_ in [geo.beads(np.stack([(1.10-.02*k)*np.sin(a),.06-.86*np.cos(a),0*a-4.0-.17*k],1),.08) for k in(0,1)]]; put('gold',geo.balls([(0,-.90,-4.08)],.26,3,(1,.45,1))); put('ruby',geo.balls([(0,-1.0,-4.08)],.13,3,(1,.6,1)))
    # tail feathers
    for i in range(13): x=(i-6)/6; put('wingL' if x<0 else 'wingR',feather((x*.5,1.0,-5.0),(x*.9,.25,-1),4.2*(1-.25*abs(x)),.36,(0,-1,0),curve=.05*x))
    return {k:geo.join(x) for k,x in P.items()}
def _grow(V,k=1.55):
    V=np.array(V,F); s=np.where(V[:,:1]<0,-1,1); c=np.concatenate([s*1.15,0*s-.1,0*s+1.7],1); w=np.clip((V[:,2:3]-1.0)/1.0,0,1); w=w*w*(3-2*w); return (V+(V-c)*(k-1)*w).astype(F)
def coat(V,Fc,eyes,seed=0):
    """overlapping body feathers laid on a mesh, small on head and neck, larger on the breast"""
    from scipy.spatial import cKDTree
    V=np.asarray(V,float); f=Fc[:,:3]; n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); N=np.zeros_like(V); [np.add.at(N,f[:,i],n) for i in range(3)]; N=geo.norm(N); 
    if (N*(V-V.mean(0))).sum(1).mean()<0: N=-N
    rs=np.random.RandomState(seed); L=np.interp(V[:,2],[-4.6,-2.6,-.6,.8,2.4,3.6],[.34,.62,.56,.42,.30,.17]); keep=np.ones(len(V),bool)
    for e in eyes: keep&=np.linalg.norm(V-np.array(e),axis=1)>.30
    ix=rs.permutation(np.where(keep)[0]); T=cKDTree(V); dead=np.zeros(len(V),bool); G=[]
    for i in ix:
        if dead[i]: continue
        dead[T.query_ball_point(V[i],L[i]*.27)]=True; d=np.array([.10*np.sign(V[i,0])+rs.normal(0,.05),0,-1.]); d=d-N[i]*(d@N[i]); 
        if np.linalg.norm(d)<.15: continue
        d=geo.norm(geo.norm(d)+.13*N[i]); l=L[i]*rs.uniform(.92,1.10); G.append(feather(V[i]-N[i]*.012-d*l*.25,d,l,l*.27,N[i],curve=rs.uniform(-.05,.05),n=9))
    return geo.join(G)
def gandaberunda():
    P={}; put=lambda k,m:P.setdefault(k,[]).append(m)
    def f(p):
        q=mx(p); d=ell(q,(0,0,-1.6),(1.15,.85,1.75)); d=smin(d,chain(q,[(.25,0,-.3),(.85,-.05,.9),(1.05,-.1,1.9),(1.35,-.15,2.35)],[.72,.50,.40,.42],.3),.4); d=smin(d,ell(q,(1.5,-.15,2.42),(.50,.42,.42)),.2); d=smin(d,cap(q,(.55,0,-2.8),(.95,-.1,-3.9),.55,.26),.3)
        return d-.035*np.maximum(np.sin(p[...,2]*11+np.cos(p[...,0]*9)*1.6),0)*(1 if True else 0)
    a,b=mesh(f,(-2.4,-1.3,-4.6),(2.4,1.3,3.2),.026); HD=lambda V,s=None:_grow(V); put('plume',dict(V=_grow(a),F=b)); GV=_grow(a); put('coat',coat(GV,b,[_grow([(s*1.60,-.56,2.56)])[0] for s in(-1,1)]))
    for s in(-1,1):
        def bk(p,s=s):
            q=p*v(s,1,1); d=chain(q,[(1.85,-.25,2.50),(2.30,-.45,2.42),(2.55,-.60,2.12),(2.48,-.60,1.86)],[.27,.21,.12,.02],.08); d=smin(d,chain(q,[(1.80,-.25,2.18),(2.15,-.42,2.05),(2.32,-.50,2.02)],[.16,.10,.03],.05),.02); return d
        lo=(min(1.4*s,2.9*s),-1.0,1.6); hi=(max(1.4*s,2.9*s),.3,2.95); a,b=mesh(bk,lo,hi,.016); put('gold',dict(V=_grow(a),F=b)); _p=put; put=lambda k,m:_p(k,dict(m,V=_grow(m['V'])))
        put('iris',geo.balls([(s*1.60,-.56,2.56)],.115,3)); put('pupil',geo.balls([(s*1.63,-.665,2.56)],.045,2)); put('gold',geo.tube(geo.spline([(s*1.48,-.50,2.80),(s*1.75,-.54,2.76),(s*1.98,-.42,2.62)],16),.05,8))
        c,g=gold.crown(h=1.25,r=.36,nu=300); R=rotm(ry=-18*s); put('gold',geo.xf(c,R,(s*1.42,-.12,2.72))); put('ruby',geo.xf(gold.gems_mesh([(x,z*.5) for x,z in g]),R,(s*1.42,-.12,2.72)))
        put=_p
        for i in range(8): put('wingR',feather((s*(1.0+.02*i),.15,2.7-.32*i),(-s*.9,.5,.35-.1*i),.95,.16,(0,-1,.2)))
        w,bn=wing(s,8.6,1.05,30+s); put('wingR' if s>0 else 'wingL',geo.xf(w,None,(s*.6,.35,-.5))); put('plume',geo.xf(bn,None,(s*.6,.35,-.5))); T,Nn=talon((s*1.0,-.15,-4.05),1.1); put('gold',T); put('iron',Nn)
        n=gold.bangle((s*.62,-.02,.45),(s*.45,0,1),.66,.05,3); put('gold',n)
    for i in range(15): x=(i-7)/7; put('wingL' if x<0 else 'wingR',feather((x*.5,.5+.02*i,-2.8),(x*1.0,.1,-1),4.0*(1-.25*abs(x)),.40,(0,-1,0),curve=.06*x))
    return {k:geo.join(x) for k,x in P.items()}
def wingmat(bl,name,root,mid,tip,emit=0,emitc=None):
    def b(g,p,col,tc,sh):
        a=g('ShaderNodeVertexColor',layer_name='Col').outputs[0]; s=g('ShaderNodeSeparateColor',{0:a}); c=g.ramp(s.outputs[0],[(0,root),(.45,mid),(.93,tip)]); rach=g.ramp(s.outputs[2],[(0,'#ffffff'),(.10,'#808080'),(.9,'#606060'),(1,'#202020')]); g.l.new(bl.mixc(g,.6,c,rach,'OVERLAY'),p.inputs['Base Color'])
        if emit: g.l.new(bl.mixc(g,1.0,c,(*bl.lin(emitc or tip),1),'MULTIPLY'),p.inputs['Emission Color']); e=g('ShaderNodeMath',{0:s.outputs[0],1:emit},operation='MULTIPLY').outputs[0]; g.l.new(e,p.inputs['Emission Strength'])
    return bl.mat(name,mid,.38,spec=.5,build=b,bump=[('weave',6,.25,.02)],sheen=.2)
def materials(bl,mats,who):
    if who.startswith('nara'):
        M=mats.goddess('gold',eye=6 if who=='nara_rage' else .6,skin='#b5742c',mark='#f0cf95'); M['iris']=bl.mat('iris_'+who,'#ff7a10',.2,emit=6 if who=='nara_rage' else .4,emitc='#ff5a08'); M['lids']=bl.mat('lidg','#8f5a22',.5); M['silkY']=mats.silk('silkY','#f0a50c','#c87806','#b01018'); M['marigold']=bl.mat('marig','#ff8a08',.6,bump=[('voronoi',18,.8,.05)])
    elif who=='sharabha':
        M=mats.goddess('ash',eye=8,skin='#34498c',mark='#8fa8ec'); M['mane']=bl.mat('mane_sh','#5a2408',.5,color2='#d08a30',cscale=1.2,bump=[('strand',26,.6,.05)]); M['silkY']=mats.silk('silkSh','#8a0f1e','#5a0814'); M['moon']=bl.mat('moon','#eaf2ff',.3,emit=4,emitc='#cfe2ff'); M['wingL']=wingmat(bl,'wShul','#1c2a6a','#3f74e0','#cfeaff',1.6); M['wingR']=wingmat(bl,'wPrat','#4a0712','#d0281a','#ffc04a',1.6)
    else:
        M=mats.goddess('gold',eye=8,skin='#b5742c'); M['plume']=bl.mat('plume','#a03a0c',.4,color2='#e09028',cscale=1.6,sheen=.3); M['wingL']=wingmat(bl,'wG','#3a0d04','#b04a0c','#ffd070',.8); M['wingR']=M['wingL']; M['coat']=wingmat(bl,'wGc','#4a1206','#a8420c','#f0a83a',.10); M['eye']=bl.mat('eyeG','#e8930c',.12,emit=.5,emitc='#ff8a10'); M['iris']=bl.mat('irisG','#8a1404',.12,emit=.6,emitc='#ff2a08')
    return M
