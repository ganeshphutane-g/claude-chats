import sys
from sets2 import *
from sets2 import leg,bx
import sets as SS, lion, gold
A=np.array
def states(s,b,pref,n,**kw):
    """bake layers pref0..n-1 one at a time, others hidden"""
    s._flush(); s.cur=None
    for k in range(n):
        for q,obs in s.layers.items():
            if q.startswith(pref) and q[len(pref):].isdigit():
                for o in obs: o.hide_render=q!=f'{pref}{k}'
        if not b or f'{pref}{k}' in b: s.bake([f'{pref}{k}'],**kw)
    for q,obs in s.layers.items():
        if q.startswith(pref) and q[len(pref):].isdigit():
            for o in obs: o.hide_render=True
    r=[q for q in s.layers if not(q.startswith(pref) and q[len(pref):].isdigit()) and (not b or q in b)]
    if r: s.bake(r,**kw)
def arms2(who,shR,elR,wrR,zR,pR,poseR,shL=None,elL=None,wrL=None,zL=None,pL=None,poseL=None,k=.85,fem=False,skin='#98694a',t=(0,0,0),r=0,base=400):
    m=H.mats(bl,None,'arm'+who,skin=skin); G=[]; B=[]
    for S,a in(('R',(shR,elR,wrR,zR,pR,poseR)),('L',(shL,elL,wrL,zL,pL,poseL))):
        if a[0] is None: continue
        q,_=body.arm(a[0],a[1],a[2],a[3],a[4],a[5],S=='L',r=(.046*k,.036*k,.0335*k,.0235*k),hs=.186*(.94 if fem else 1),h=.0045,thin=.95); G.append(q)
        if fem: w,e=A(a[2],float),A(a[1],float); B.append(gold.bangle(w+(e-w)*.10,e-w,.034,.0035,5,2.4))
    P_={'skin':geo.join(G)}; 
    if B: P_['gold']=geo.join(B)
    return H.put(bl,P_,m,bl.M(t,H.rotm(rz=r)),base)
# ---------------- 6
def s6a(b):
    """golden hour, side on: rider stops for an old man"""
    s=new('s6a',os_=1.3,scale=.95); s.L('mid'); pu({'asphalt':P.terrain(-14,14,-1.5,2.2,lambda x,y:.015*np.sin(x*3)*np.cos(y*2)-.02*y*y*.2,240,60)}); [pu({'line':P.terrain(x,x+1.3,.42,.52,lambda a,c:0*a+.012,4,3)}) for x in np.arange(-13,13,2.8)]
    pu({'ground':P.terrain(-26,26,2.1,60,lambda x,y:.04+hump(x,y)+.02*np.clip(y-3,0,3),160,160)}); pu({'ground':P.terrain(-14,14,-6,-1.4,lambda x,y:.03+.5*hump(x,y),120,60)}); pu({'grass':P.grass(9000,(-9,9,2.2,9),.26,2,lambda x,y:.04+hump(x,y))}); pu({'grass':P.grass(2600,(-4,4,-3.2,-1.6),.20,3,lambda x,y:.03+.5*hump(x,y))}); pu({'dry':P.fallen(300,(-6,6,-2,4),.08,1,lambda x,y:0*x+.03)})
    T=[P.tree(6+i,3,20+i,nleaf=9000,leaf=.20) for i in range(3)]; [pu(T[i%3],(x,y,0),i*70) for i,(x,y) in enumerate(((-4.6,7),(4.4,9),(-9,12),(8.5,13),(.6,22),(-5,24),(6,27)))]; [pu(P.palm(9.5,i),(x,y,0),i*50) for i,(x,y) in enumerate(((2.6,13),(-2.4,17),(-7,19)))]; [pu({'leafd':P.bush((x,30,0),3,1200,.5,i)}) for i,x in enumerate(np.arange(-20,21,3.6))]; [pu(P.epole(),(x,4.6,0),90) for x in(-7,7)]; [pu({'pole':P.wire((-7,4.6+a,6.6),(7,4.6+a,6.6),.5)}) for a in(-.8,-.4,.4,.8)]
    s.L('hero'); H.NOSE=.42; rider((-.62,.25,0),90,headR=(0,0,-6),face=.8); H.NOSE=1.0; s.noshadow('hero')
    s.L('body'); J=OLDJ(); oldman(J,(1.02,-.10,0),-82,handR=None,face=.45); pu(P.cloth_bag(0,h=.007),(1.22,-.40,.44),80,.95)
    n=20
    for k in range(n):
        u=k/(n-1); s.L(f'a{k}'); el=A((-.25,-.02,1.08))*(1-u)+A((-.27,-.25,1.26))*u; wr=A((-.27,-.08,.86))*(1-u)+A((-.24,-.50,1.33))*u; z=A((0,-.15,-1))*(1-u)+A((.05,-1,.18))*u
        arms2('old',(-.155,-.02,1.31),el,wr,z,(1-.1*u,0,.4*u),'relax',skin='#7f5439',t=(1.02,-.10,0),r=-82)
    s.hold={f'a{k}':['body'] for k in range(n)}; s.pts(sun=(0,40,6)); bl.world('#6a8ad0','#ffc890',strength=.7,ground='#6a5030'); leg('SUN',(0,0,20),4.6,'#ffb468',.02,(-2.2,-5.5,-2.5),'sun'); leg('AREA',(-1,-7,3),110,'#a8c0ff',2.5,(0,0,1),'fill'); s.cam((.05,-6.3,1.25),(.08,0,1.42),40); states(s,b,'a',n,spp=40)
def s6b(b):
    """bus stand, bag left behind"""
    s=new('s6b',os_=1.26); s.L('mid'); pu({'asphalt':P.terrain(-14,14,-9,-1.6,lambda x,y:.01*np.sin(x*3),200,60)}); pu({'ground':P.terrain(-26,26,-1.7,50,lambda x,y:.03+.6*hump(x,y),160,160)}); pu({'grass':P.grass(5000,(-9,9,2,9),.26,2)}); T=[P.tree(7+i,3.4,30+i,nleaf=10000,leaf=.20) for i in range(2)]; [pu(T[i%2],(x,y,0),i*70,map=dict(leaf='leafd')) for i,(x,y) in enumerate(((-4.2,4.2),(3.8,5.2),(0,9),(-8,10),(8,12)))]; pu({'leafd':P.bush((-3.6,1.8,0),.8,1600,.14,2)}); [pu({'leafd':P.bush((x,26,0),3,1200,.5,i)}) for i,x in enumerate(np.arange(-20,21,3.6))]
    pu(P.busstand(),(0,0,0)); pu({'dry':P.fallen(170,(-3,3,-4.5,-.9),.08,4,lambda x,y:0*x+.03)}); pu({'dry':P.fallen(26,(-2,2,-.8,.4),.08,9,lambda x,y:0*x+.20)})
    s.L('bag'); pu(P.cloth_bag(.06,h=.005),(.34,.46,.665),-14,1.15); s.L('hero'); rider((-.42,-2.35,0),104,headR=(0,0,48)); s.pts(bag=(.34,.40,.95))
    bl.world('#5a6aa8','#ffb088',strength=.65,ground='#50402c'); leg('SUN',(0,0,20),2.6,'#ff9c58',.03,(5,4.2,-2.4),'sun'); leg('AREA',(0,-8,4),120,'#98b0ff',3,(0,0,1),'fill'); leg('SPOT',(.9,-.6,2.45),70,'#ffd090',.1,(.34,.46,.7),'bag',46); s.cam((.10,-6.2,1.45),(.02,0,1.30),38); s.bake(b,spp=44)
def roomwall(col='wall'):
    pu({col:bx((0,2.2,.9),(3.6,.05,2.2))}); pu({'trimr':bx((0,2.13,-.15),(3.6,.02,.60))}); pu({'floor':P.terrain(-3.6,3.6,-3,2.2,lambda x,y:0*x-.75,4,4)})
    pu({'woodd':geo.join([bx((-1.05,2.10,.95),(.50,.04,.035)),bx((-1.05,2.02,.92),(.48,.12,.012))])}); K,F_=P.kuthu(.30,5); pu(K,(-1.2,2.02,.935)); pu({'brass':geo.xf(P.kalasha(.16),None,(-.86,2.02,.935))}); pu(Q.calendar(.34,.50),(.95,2.13,1.05)); return F_+np.array([-1.2,2.02,.935])
def s6c(b):
    s=new('s6c',os_=1.22); s.L('mid'); K=roomwall('wallg'); pu({'floor':P.terrain(-4,4,.2,2.6,lambda x,y:0*x-.75,8,8)}); pu({'woodd':bx((0,2.02,-.38),(4,.04,.40))}); s.L('mom'); mother(H.base_pose(1.60,elR=(-.325,-.19,1.15),elL=(.325,-.19,1.15)),t=(0,.62,-.75),r=0,handR=None,handL=None); s.L('tab'); pu({'woodd':bx((0,.05,-.03),(1.5,.52,.03))}); n=22
    for k in range(n):
        u=k/(n-1); s.L(f'b{k}'); pu(P.cloth_bag(u,h=.0042,drop=.17*u,hang=True),(0,0,0)); idol((0,0,.035),.0355) if u>=.12 else None
        x=.125+.095*u; z=.425-.17*u; W=lambda sg:A((sg*x,.10-.02*u,z+.095)); E_=lambda sg:A((sg*.325,.425,.395)); S_=lambda sg:E_(sg)+.22*(A((sg*.15,.62,.555))-E_(sg)); Z=lambda sg:A((-sg*.10,-.75,-.62))
        arms2('mom',S_(-1),E_(-1),W(-1),Z(-1),(.75,-.1,-.5),'cup',S_(1),E_(1),W(1),Z(1),(-.75,-.1,-.5),'cup',.80,True); l=leg('POINT',(0,-.02,.33-.02*u),1.6*u*u,'#ffb648',.05,grp='inner'); l['f']=k; l.visible_glossy=False
    s.hold={f'b{k}':['mom'] for k in range(n)}; s.pts(k=K); leg('AREA',(-1.4,-.7,1.5),16,'#ffd9a8',.5,(0,0,.25),'key'); leg('AREA',(1.4,1.2,1.4),16,'#8fa8ff',.5,(0,.2,.4),'rim'); leg('POINT',(-1.2,1.85,1.35),6,'#ff9a40',.05,grp='lamp'); bl.world('#4a4a68','#7a5a40',strength=.30); s.cam((0,-1.30,.61),(0,.10,.198),56)
    import bpy; s._flush(); s.cur=None
    for k in range(n):
        if b and f'b{k}' not in b: continue
        for q,obs in s.layers.items():
            if q[0]=='b':
                for o in obs: o.hide_render=q!=f'b{k}'
        for l in bpy.data.objects:
            if l.type=='LIGHT' and 'f' in l: l.hide_render=l['f']!=k
        s.bake([f'b{k}'],spp=40)
    r=[q for q in('mid','mom','tab') if not b or q in b]
    for q,obs in s.layers.items():
        if q[0]=='b':
            for o in obs: o.hide_render=True
    if r: s.bake(r,spp=40)
def s6d(b):
    s=new('s6d',os_=1.24); s.L('mid'); K=roomwall('wallg'); s.L('fam'); kw=dict(handR='namaste',handL='namaste',hzR=(0,-.35,1),hzL=(0,-.35,1),pR=(1,0,0),pL=(-1,0,0)); mother(PRAY(1.60),(-.36,1.05,-.72),12,**kw); gourish(PRAY(1.72),(.38,1.15,-.75),-12,**kw)
    s.L('idol'); pu({'woodd':bx((0,.05,-.03),(1.5,.62,.03))}); pu({'jute':P.cloth_bag(1.0,h=.0036,drop=.255)['jute']},(0,0,.0),0,1.12); idol((0,0,.03),.0400); g=P.garland([(-.055,-.030,.315),(-.060,-.062,.235),(-.035,-.088,.185),(0,-.096,.165),(.035,-.088,.185),(.060,-.062,.235),(.055,-.030,.315)],.0062,140,'jasmine',k2='marigold'); pu(g)
    rs=np.random.RandomState(3); [pu(P.flowers(1,(x-.001,x+.001,y-.001,y+.001),.020,i,z)) for i,(x,y,z) in enumerate(((-.050,-.02,.372),(.052,-.02,.370),(0,-.045,.405)))]; pu(P.flowers(46,(-.33,.33,-.30,-.18),.020,7,.0)); pu(P.diya((.27,-.20,0),.032)); pu(P.diya((-.29,-.21,0),.032)); s.pts(k=K,diya=[(.27,-.2336,.0205),(-.29,-.2436,.0205)],eyes=[(-.0125,-.036,.340),(.0125,-.036,.340)],head=(0,-.02,.33))
    leg('AREA',(-.8,-1.0,.95),6.5,'#ffd9a0',.3,(0,0,.27),'key'); leg('POINT',(0,-1.05,.34),3.2,'#ffb040',.22,grp='inner').visible_glossy=False; leg('AREA',(.55,.45,.62),4.5,'#ff9a48',.16,(0,0,.27),'rim'); leg('AREA',(-.6,.4,.60),3.4,'#6f8cff',.16,(0,0,.27),'rim'); leg('AREA',(0,.2,.9),6,'#ffb868',.3,(0,1.1,.4),'inner'); leg('POINT',(-1.2,1.85,1.35),6,'#ff9a40',.05,grp='lamp'); bl.world('#3a4470','#7a5a40',strength=.28); s.cam((.02,-1.20,.44),(0,0,.228),66); s.bake(b,spp=60)
# ---------------- 7
def s7a0(b):
    """asking at old temples: stone mantapa, family backs, priest silhouette in lit doorway"""
    s=new('s7a0',os_=1.26); s.L('mid'); pu({'granite':P.terrain(-8,8,-6,6,lambda x,y:.006*np.sign(np.sin(x*3))*np.sign(np.sin(y*3)),160,160)}); [pu(P.pillar(3.3,.20),(sg*1.35,y,0)) for sg in(-1,1) for y in(-1.6,.6,2.8)]; pu({'stoned':bx((0,1.5,3.42),(3.2,4.4,.12))}); pu({'stoned':geo.join([bx((-2.1,4.4,1.7),(1.45,.1,1.7)),bx((2.1,4.4,1.7),(1.45,.1,1.7)),bx((0,4.4,3.0),(.7,.1,.5))])}); pu({'goldp':geo.join([bx((sg*.70,4.28,1.25),(.07,.06,1.25)) for sg in(-1,1)]+[bx((0,4.28,2.52),(.80,.06,.07))])}); pu({'winglow':bx((0,6.0,1.4),(1.2,.02,1.4))}); pu(P.garland([(-.72,4.2,2.5),(-.36,4.18,2.2),(0,4.18,2.42),(.36,4.18,2.2),(.72,4.2,2.5)],.045,60)); [pu({'stoned':bx((sg*2.95,1.5,1.7),(.1,4.4,1.7))}) for sg in(-1,1)]; K,Fk=P.kuthu(1.1); [pu(K,(sg*.98,3.7,0)) for sg in(-1,1)]
    s.L('priest'); J=OLDJ(); J.update(elR=A((-.29,-.10,1.12)),wrR=A((-.20,-.34,1.24)),elL=A((.29,-.10,1.12)),wrL=A((.20,-.34,1.24))); grandpa(J,(0,3.5,.0),0,handR='open',handL='open',hzR=(-.5,-.5,.7),hzL=(.5,-.5,.7),pR=(0,0,1),pL=(0,0,1))
    s.L('fam'); J=H.base_pose(1.60); J.update(elR=A((-.23,-.12,1.02)),wrR=A((-.08,-.30,1.02)),elL=A((.23,-.12,1.02)),wrL=A((.08,-.30,1.02))); mother(J,(-.42,.4,0),190,handR='cup',handL='cup',hzR=(.4,-1,0),hzL=(-.4,-1,0),pR=(0,0,1),pL=(0,0,1)); gourish(t=(.42,.15,0),r=172); pu(Q.coversilk((0,0,0),.40,.13),(-.42-.05,.4+.36,1.03))
    s.pts(k=np.concatenate([Fk+A([sg*.98,3.7,0]) for sg in(-1,1)])); bl.world('#5a6fb0','#c8a080',strength=.30,ground='#302820'); leg('POINT',(0,5.0,1.9),190,'#ffb050',.2,grp='gate'); leg('POINT',(-.98,3.5,1.25),22,'#ff9a40',.06,grp='lamp'); leg('POINT',(.98,3.5,1.25),22,'#ff9a40',.06,grp='lamp'); leg('AREA',(-3.5,-3.5,3.2),120,'#9ab4ff',1.2,(0,.5,1.2),'key'); s.cam((.0,-3.5,1.45),(0,3,1.42),36); s.bake(b,spp=44)
def s7a(b):
    s=new('s7a',os_=1.24); s.L('room'); pu({'wallg':bx((0,1.3,.9),(3,.05,1.8))}); pu(Q.calendar(.40,.58),(-.33,1.24,.80)); pu({'woodd':bx((0,.1,-.04),(1.6,.9,.04))}); K,Fk=P.kuthu(.36,5); pu(K,(.46,.50,0)); pu({'brass':geo.xf(P.kalasha(.18),None,(-.62,.48,0))}); pu(P.flowers(18,(-.45,.45,-.46,-.40),.022,2,.0))
    R=.33; H_=.21; s.L('bowl'); pu({'copperv':geo.lathe([(.01,0),(R*.45,0),(R*.75,H_*.12),(R*.95,H_*.45),(R*.99,H_*.80),(R*1.10,H_*.97),(R*1.12,H_*1.0),(R*1.08,H_*1.0),(R*.95,H_*.82),(R*.91,H_*.46),(R*.70,H_*.17),(.01,H_*.07)],140,None,150)})
    s.L('water'); pu(Q.water(R*.945,.168)); s.L('idol'); idol((0,.02,.022),.0415); s.L('pet'); rs=np.random.RandomState(4); pts=[(r*np.cos(a),r*np.sin(a)) for r,a in((.24,-1.0),(.27,-2.0),(.22,-2.5),(.26,-.45),(.25,2.5),(.27,.7))]; [pu(P.flowers(1,(x-.001,x+.001,y-.001,y+.001),.021,i+1,.166)) for i,(x,y) in enumerate(pts)]
    s.hold=dict(idol=['water','bowl'],water=['bowl'],pet=['bowl','idol']); s.pts(k=Fk+A([.46,.50,0]),water=[(0,0,.168),(R*.945,0,.168),(0,-R*.945,.168),(0,R*.945,.168)])
    leg('AREA',(-1.5,-.7,1.6),26,'#fff0d0',.35,(0,0,.15),'day'); leg('AREA',(1.3,-.3,1.5),12,'#7f9cff',.35,(0,0,.2),'night'); leg('POINT',(.46,.38,.46),2.2,'#ff9a40',.03,grp='lamp'); leg('AREA',(.6,.7,.9),7,'#ffb868',.2,(0,0,.3),'rim'); bl.world('#5a6a90','#a08860',strength=.38,ground='#5a4030'); s.cam((.02,-1.42,.80),(0,.04,.255),54); s.bake(b,spp=60)
def halftone(src,out):
    import cv2
    g=cv2.cvtColor(cv2.imread(src),cv2.COLOR_BGR2GRAY).astype(np.float32)/255; g=cv2.createCLAHE(3.0,(6,6)).apply((g*255).astype(np.uint8)).astype(np.float32)/255; g=cv2.resize(g,(1400,int(1400*g.shape[0]/g.shape[1]))); h,w=g.shape; Y,X=np.mgrid[:h,:w]; c=9.0; a=.785; u=(X*np.cos(a)+Y*np.sin(a))/c; v_=(-X*np.sin(a)+Y*np.cos(a))/c; s_=(np.cos(u*2*np.pi)*np.cos(v_*2*np.pi)+1)/2; d=np.clip((g-(s_*.75+.12))*5+.5,0,1); cv2.imwrite(out,(cv2.GaussianBlur(d,(0,0),1.0)*200+35).astype(np.uint8))
def s7b(b):
    s=new('s7b',os_=1.24); import bpy; s.L('t'); pu({'woodd':P.terrain(-1.2,1.2,-1.2,1.2,lambda x,y:.0008*np.sin(x*60+3*np.sin(y*3)),200,60)}); N_,pic=Q.newspaper(); pu({k:geo.join(x) for k,x in N_.items()}); 
    im=bpy.data.images.load(SS.S+'half.png'); m=bpy.data.materials.new('pic'); m.use_nodes=True; g=bl.N(m.node_tree); p=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; tx=g('ShaderNodeTexImage',{'Vector':g('ShaderNodeUVMap',uv_map='UVMap').outputs[0]}); tx.image=im; g.l.new(bl.mixc(g,.88,(*bl.lin('#d8cfb8'),1),tx.outputs[0],'MULTIPLY'),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.9; p.inputs['Specular IOR Level'].default_value=.1
    X=np.stack(np.meshgrid(np.linspace(.035,.325,30),np.linspace(-.185,.183,30),indexing='ij'),-1); bl.add('pic',geo.sheet(np.concatenate([X,0*X[...,:1]+.0054],-1)),m,pass_index=70); pu({'brass':geo.xf(geo.lathe([(.001,0),(.038,0),(.040,.006),(.034,.075),(.043,.084),(.040,.084),(.031,.074),(.001,.01)],60),None,(-.02,.36,0))}); pu({'oil':geo.xf(geo.lathe([(.001,.066),(.031,.066)],30),None,(-.02,.36,0))})
    n=18
    for k in range(n):
        u=k/(n-1); s.L(f'k{k}'); W,H_=.36,.52; U,V_=np.meshgrid(np.linspace(0,1,50),np.linspace(-H_/2,H_/2,40),indexing='ij'); th0=np.pi*u; bend=1.1*np.sin(np.pi*u); th=th0-bend*(U)*1.0+.18*np.sin(np.pi*u)*V_/H_; dx=np.cumsum(np.cos(th),0)*W/50; dz=np.cumsum(np.sin(th),0)*W/50; X3=np.stack([dx,V_,np.maximum(dz,0)+.0068],-1); pu({'news':geo.sheet(X3)})
        T_=Q.scribble(.02,W-.01,-.24,.06,44,0,21,cols=3); T2=Q.scribble(.02,W-.01,.10,.24,16,0,22,cols=2); I=geo.join([T_,T2,Q.scribble(.02,W-.01,.068,.094,1,0,3,head=True)]); Vt=I['V'].copy(); uu=np.clip(Vt[:,0]/W*49,0,48.99); i0=uu.astype(int); f=uu-i0; j0=np.clip(((Vt[:,1]+H_/2)/H_*39).round().astype(int),0,39); pos=X3[i0,j0]*(1-f)[:,None]+X3[np.minimum(i0+1,49),j0]*f[:,None]; tg=geo.norm(X3[np.minimum(i0+1,49),j0]-X3[i0,j0]); nn=np.stack([-tg[:,2],0*f,tg[:,0]],1); 
        for sd in(1,-1): I2=dict(I); I2['V']=(np.stack([pos[:,0],Vt[:,1],pos[:,2]],1)+nn*(.0007*sd+Vt[:,2:3])).astype(np.float32); pu({'inkn':I2},base=80)
    leg('AREA',(-.9,.9,1.2),9,'#ffe2b8',.35,(0,0,0),'key'); leg('AREA',(.9,-.6,1.0),2.5,'#9ab4ff',.5,(.1,0,0),'fill'); leg('SPOT',(.6,.4,.9),16,'#ffc070',.06,(.18,.0,0),'spot',26,blend=.9); bl.world('#5a6a90','#a08860',strength=.3); s.cam((.06,-.46,.92),(.06,.0,0),44); states(s,b,'k',n,spp=36,paint=dict(kuw=3,lw=1.0))
def s7c(b):
    s=new('s7c',os_=1.24); s.L('train'); pu(Q.coach(),(.4,0,0)); J=H.base_pose(1.60); mother(J,(.35,-.62,1.12),12,face=.8); gourish(t=(-1.45,-.62,1.08),r=-14,face=.9); pu(Q.coversilk((0,0,0),.42,.14),(.08,-1.10,2.18)); father(t=(2.4,-.6,1.08),r=10,face=.7);
    s.L('bog'); pu(Q.bogie(),(-.55,0,0)); s.noshadow('bog')
    bl.world('#7ab0e8','#fff0d0',strength=.85,ground='#5a7030'); leg('SUN',(0,0,20),4.0,'#ffe0a8',.02,(2.6,4.8,-4.2),'sun'); leg('POINT',(.3,.4,3.3),30,'#ffd090',.3,grp='in'); s.cam((0,-11.5,2.5),(0,0,2.55),50); s.bake(b,spp=44)
def s7t(b):
    """the track alone, exactly periodic every 4 sleepers so it can stream past under the train. Same camera as s7c, wider frame"""
    s=new('s7t',os_=1.75,scale=.85); Pd=2.48; w=2*np.pi/Pd; s.L('cast'); pu(Q.coach(),(.4,0,0)); s.L('track'); bh=lambda x,y:-.015-.22*np.clip(-y-1.6,0,3)+.012*np.sin(w*x+y*2)*np.cos(y*4.7-2*w*x)
    pu({'ballast':P.terrain(-14,14,-3.2,2.5,bh,400,80)}); rs=np.random.RandomState(12)
    for n,r,q in((800,.050,(1.2,.9,.7)),(800,.040,(.9,1.2,.75)),(420,.062,(1.1,1,.65))):
        x,y,R=rs.uniform(0,Pd,n),rs.uniform(-3.2,1.6,n),r*rs.uniform(.7,1.25,n); pu({'ballast':geo.join([geo.balls(np.stack([x+Pd*k,y,bh(x,y)+r*.25],1),R,1,q) for k in range(-3,3)])})
    pu({'steel':geo.join([bx((0,y,.10),(14,.035,.07)) for y in(-.85,.85)])}); [pu({'concr':bx((x,0,.03),(.12,1.35,.05))}) for x in np.arange(-21,22)*.62]
    bl.world('#7ab0e8','#fff0d0',strength=.85,ground='#5a7030'); leg('SUN',(0,0,20),4.0,'#ffe0a8',.02,(2.6,4.8,-4.2),'sun'); s.cam((0,-11.5,2.5),(0,0,2.55),50); s.bake(b or ['track'],spp=44)
def s7d(b):
    """wide scrolling Kerala background + near plants, same camera as s7c"""
    s=new('s7d',os_=1.24,scale=.72); s.L('bg'); hh=lambda x,y:-1.0+.06*np.sin(x*.8)*np.cos(y*.6); pu({'paddy':P.terrain(-60,60,6,40,lambda x,y:hh(x,y)+.12*np.sign(np.sin(y*.55))*0,300,120)}); pu({'waterf':P.terrain(-70,70,40,62,lambda x,y:0*x-1.0,60,20)}); pu({'paddy':P.terrain(-90,90,62,120,lambda x,y:-.9+.02*(y-62),60,30)}); pu({'grass':P.grass(20000,(-34,34,6,22),.55,3,hh)}); pl=[P.palm(9+i,i,18) for i in range(4)]; rs=np.random.RandomState(4)
    for i,x in enumerate(np.arange(-34,34,2.7)): pu(pl[i%4],(x+rs.uniform(-1,1),rs.uniform(13,36),-1),rs.uniform(0,360),rs.uniform(.8,1.2))
    for i,x in enumerate(np.arange(-60,60,2.6)): pu(pl[i%4],(x,rs.uniform(64,80),-1),rs.uniform(0,360),rs.uniform(.9,1.3)); pu({'leaf':P.bush((x,66+3*np.sin(i),-.5),2.4,700,.6,i)})
    T=P.tree(5,2.6,3,nleaf=7000,leaf=.2); B=P.banana(3.2,9,1); [pu(B,(x+rs.uniform(-1,1),rs.uniform(7.5,12),-1),rs.uniform(0,360)) for x in np.arange(-32,32,5.5)]; [pu(T,(x,16,-1),x*40) for x in(-22,-6,11,27)]
    s.L('nr'); [pu({'grass':P.grass(420,(x-1.2,x+1.2,-8.3,-7.6),.9,int(x*3)%97,lambda a,c:0*a+.55)}) for x in np.arange(-9,9.5,2.1)]; [pu(P.banana(2.4,7,i),(x,-7.6,-.2),i*80) for i,x in enumerate((-7.5,-1.8,4.6))]
    bl.world('#7ab0e8','#fff0d0',strength=.85,ground='#5a7030'); leg('SUN',(0,0,20),4.0,'#ffe0a8',.02,(2.6,4.8,-4.2),'sun'); s.cam((0,-11.5,2.5),(0,0,2.55),50); s.bake(b,spp=32,w=3600,h=1920)
# ---------------- 8
def SIT(h=1.68,**k):
    J=H.base_pose(h); J.update(pel=A([0,0,.16]),che=A([0,-.0,.50]),nek=A([0,-.0,.69]),hed=A([0,-.02,.83]),shR=A([-.19,0,.63]),shL=A([.19,0,.63]),elR=A([-.30,-.08,.36]),elL=A([.30,-.08,.36]),wrR=A([-.27,-.34,.24]),wrL=A([.27,-.34,.24]),hiR=A([-.10,0,.13]),hiL=A([.10,0,.13]),knR=A([-.42,-.26,.13]),knL=A([.42,-.26,.13]),anR=A([.10,-.40,.07]),anL=A([-.10,-.44,.10])); J.update({a:A(c,float) for a,c in k.items()}); return J
def guru(t=(0,0,0),r=0,face=.40,**k): return H.put(bl,H.person(SIT(),'sage','sage',face=face,old=1,sit=True,seed=5,pR=(0,0,1),pL=(0,0,1),**k),H.mats(bl,None,'s',skin='#96684a',hair='#eceae4',c1='#d8772a',c1b='#c0621a',c2='#f0e6d0'),bl.M(t,H.rotm(rz=r)),90)
def groom(s):
    s.L('back'); pu({'floor':P.terrain(-3,3,-5,2,lambda x,y:0*x,4,4)}); pu({'wall':bx((0,1.9,1.6),(3,.05,1.7))}); pu({'woodd':geo.join([bx((x,1.80,1.6),(.07,.07,1.7)) for x in(-1.5,-.75,.75,1.5)]+[bx((0,1.80,2.45),(3,.07,.06)),bx((0,1.80,.80),(3,.05,.05)),bx((0,1.0,3.2),(3,.09,.09)),bx((0,-1.0,3.2),(3,.09,.09))])}); 
    for x in(-1.62,1.62): pu({'woodd':geo.lathe([(.15,0),(.15,.18),(.09,.25),(.085,1.1),(.12,1.2),(.09,1.3),(.085,2.6),(.13,2.75),(.16,3.1)],28,None,70)},(x,.15,0))
    pu({'woodl':bx((0,.05,.045),(.62,.52,.045))}); pu({'silkc':(lambda m:dict(m,col=np.stack([(np.abs(m['V'][:,0])>.52).astype(np.float32)]*3,1)))(P.terrain(-.56,.56,-.40,.50,lambda x,y:.095+.003*np.sin(x*20),60,40))}); pu({'silkc':(lambda m:dict(m,col=0*m['V']))(geo.balls([(0,.52,.42)],.36,4,(1.15,.38,.95)))}); K,Fk=P.kuthu(.95); [pu(K,(sg*.86,.10,0)) for sg in(-1,1)]; Hl,Fh=P.hanging_lamp(1.6,.8); pu(Hl,(0,1.35,5.0)); pu({'paper':geo.join([bx((.62,-.36,.03+.022*i),(.15,.045,.009),rotm(rz=8*i-8)) for i in range(3)])}); return np.concatenate([Fk+A([sg*.86,.10,0]) for sg in(-1,1)]),Fh+A([0,1.35,5.0])
def glights(): leg('POINT',(-.86,-.02,1.10),13,'#ff9a40',.06,grp='lamp'); leg('POINT',(.86,-.02,1.10),13,'#ff9a40',.06,grp='lamp'); leg('AREA',(-2.2,-2.4,2.6),55,'#ffe0b8',.7,(0,0,.6),'key'); leg('AREA',(1.6,1.5,2.6),50,'#ffb060',.4,(0,0,.7),'rim'); leg('AREA',(-1.6,1.5,2.4),36,'#7f9cff',.4,(0,0,.7),'rim'); bl.world('#4a5a90','#8a6040',strength=.24,ground='#402818')
def s8a(b):
    s=new('s8a',os_=1.24); a,h=groom(s); s.L('guru'); guru((0,.05,.10)); s.L('cov'); pu(P.plate(.22),(0,-1.02,.0)); pu(Q.coversilk((0,0,0),.40,.15),(0,-1.02,.02)); pu(P.flowers(24,(-.3,.3,-1.32,-1.22),.025,3,.0))
    s.L('fam'); K=dict(sit=True); pr=dict(elR=(-.24,-.10,.40),elL=(.24,-.10,.40),wrR=(-.03,-.24,.50),wrL=(.03,-.24,.50)); kw=dict(handR='namaste',handL='namaste',hzR=(0,-.35,1),hzL=(0,-.35,1),pR=(1,0,0),pL=(-1,0,0)); 
    for f,x,y,r in((mother,-.62,-2.02,166),(father,.64,-2.0,194)): f(SIT(**pr),(x,y,0),r,sit=True,**kw)
    s.pts(k=a,h=h,eyes=(0,-.1,1.05)); glights(); leg('POINT',(0,-1.25,.35),1.5,'#ffb040',.08,grp='magic').visible_glossy=False; s.cam((0,-4.35,1.35),(0,0,.98),41); s.bake(b,spp=48)
def s8b(b):
    s=new('s8b',os_=1.24); a,h=groom(s); s.L('guru'); guru((0,.05,.10),handR=None,face=.40); n=18
    for k in range(n):
        u=k/(n-1); s.L(f'a{k}'); el=A((-.30,-.08,.36))*(1-u)+A((-.285,-.17,.37))*u; wr=A((-.27,-.34,.24))*(1-u)+A((-.205,-.36,.60))*u+A((0,-.10,0))*np.sin(np.pi*u); z=A((0,-1,-.15))*(1-u)+A((.03,-.12,1))*u; pal=A((0,0,1.))*(1-u)+A((.15,-1,.0))*u; arms2('guru',(-.19,0,.63),el,wr,z,pal,'open',skin='#96684a',t=(0,.05,.10))
    s.pts(k=a,h=h,eyes=(0,-.1,.95)); s.hold={f'a{k}':['guru'] for k in range(n)}; glights(); leg('AREA',(.5,-1.3,.35),4,'#ffb050',.3,(0,0,.9),'magic'); s.cam((.03,-1.62,.98),(-.02,0,.90),56); states(s,b,'a',n,spp=44)
def s8d(b):
    """family reaction, underlit by the covered idol"""
    s=new('s8d',os_=1.24); s.L('back'); pu({'floor':P.terrain(-3,3,-3,3,lambda x,y:0*x,4,4)}); pu({'wall':bx((0,2.2,1.6),(3,.05,1.7))}); pu({'woodd':geo.join([bx((x,2.1,1.6),(.07,.07,1.7)) for x in(-1.5,-.6,.6,1.5)]+[bx((0,2.1,2.3),(3,.07,.06))])}); s.L('fam'); pr=dict(elR=(-.24,-.10,.40),elL=(.24,-.10,.40),wrR=(-.03,-.24,.50),wrL=(.03,-.24,.50)); kw=dict(handR='namaste',handL='namaste',hzR=(0,-.35,1),hzL=(0,-.35,1),pR=(1,0,0),pL=(-1,0,0),sit=True,face=.88); mother(SIT(**pr),(-.46,.62,0),14,**kw); father(SIT(**pr),(.48,.66,0),-14,**kw); gourish(SIT(**pr),(.02,1.05,.12),0,**kw)
    s.L('cov'); pu(P.plate(.22),(0,-.25,.0)); pu(Q.coversilk((0,0,0),.40,.15),(0,-.25,.02)); pu(P.flowers(24,(-.3,.3,-.55,-.45),.025,3,.0)); s.pts(cov=(0,-.25,.25)); leg('POINT',(0,-.02,.52),6.5,'#ffb040',.08,grp='magic').visible_glossy=False; leg('POINT',(0,-.75,.3),2.0,'#ffb040',.08,grp='magic').visible_glossy=False; leg('AREA',(1.8,1.8,2.2),46,'#ffa858',.4,(0,.7,.7),'rim'); leg('AREA',(-1.8,1.7,2.2),46,'#7f9cff',.4,(0,.7,.7),'rim'); leg('AREA',(-1.5,-2.4,2.2),20,'#ffe0b8',.7,(0,.6,.7),'key'); bl.world('#4a5a90','#8a6040',strength=.22,ground='#402818'); s.cam((0,-2.45,.95),(0,.4,.72),45); s.bake(b,spp=48)
# ---------------- 9 gods
def glight(k=1.0,z=-2,rimc='#ffa040',keyc='#ffd9b0'): leg('AREA',(-10,-14,7),6200*k,keyc,3,(0,0,z),'key'); leg('AREA',(11,8,5),9000*k,rimc,2.5,(0,0,z),'rim'); leg('AREA',(-11,8,4),7000*k,'#5a8cff',2.5,(0,0,z),'rim2'); leg('AREA',(0,-8,-12),3000*k,'#ff5a18',4,(0,0,z),'fire'); bl.world('#2c3c70','#ffd9a8',strength=.6,ground='#5a3020')
def s9a(b): s=new('s9a',os_=1.24); s.L('god'); god('nara_rage',(0,0,0)); s.pts(eyes=[(-.36,-.9,.25),(.36,-.9,.25)],mouth=(0,-1,-.4)); glight(); s.cam((1.2,-15.5,-2.6),(.1,0,-.95),60); s.bake(b,spp=56)
def s9b(b): s=new('s9b',os_=1.24); s.L('god'); god('sharabha',(0,0,0)); s.pts(wL=(9,0,3),wR=(-9,0,3),head=(0,0,0)); glight(2.6,-1); s.cam((2,-33,-3),(0,0,.6),52); s.bake(b,spp=48)
def s9g(b): s=new('s9g',os_=1.24); s.L('god'); god('ganda',(0,0,0)); s.pts(heads=[(-2,0,3),(2,0,3)]); glight(2.4,1,'#ffb050','#ffd090'); s.cam((-2,-31,-2),(0,0,1.9),50); s.bake(b,spp=48)
def s9e(b): s=new('s9e',os_=1.24); s.L('god'); god('nara_calm',(0,0,0)); glight(.8,-1,'#ffc880','#ffe6c8'); s.cam((-.8,-13.5,-.9),(0,0,-1.2),50); s.bake(b,spp=60)
def s9c(b):
    s=new('s9c',os_=1.3); s.L('faces'); m=G('cosmic'); mm=mats.goddess('cosmic'); q=mats.put({k:m[k] for k in('head','lids','nose','teeth','tongue','eye','iris','pupil','glint','mane')},mm); first=True
    for ring,(n,R,sc,y) in enumerate(((13,4.6,.62,2.6),(19,7.0,.74,4.2),(25,9.8,.86,6.0))):
        for i in range(n):
            a=np.pi*(-.18+1.36*(i+(.5 if ring%2 else 0))/(n-(0 if ring%2 else 1))); T=bl.M((R*np.cos(a),y,.1+R*np.sin(a)*1.05),H.rotm(ry=-(np.degrees(a)-90)*.55*-1),sc)
            for o in q.values(): c=bl.inst(o,T)
    for o in q.values(): o['nocam']=True; o.hide_render=True
    s.L('god'); god('cosmic',(0,0,0)); s.pts(eyes=[(-.36,-.98,.36),(.36,-.98,.36)],mouth=(0,-1.1,-.45),head=(0,0,.2)); glight(1.0,-1); leg('AREA',(0,1.2,-3),5200,'#ff7a20',7,(0,6,3),'faces'); s.cam((0,-19.5,-1.6),(0,0,-.05),44); s.bake(b,spp=48)
def s9f(b):
    """cosmic face close"""
    s=new('s9f',os_=1.24); s.L('god'); god('cosmic',(0,0,0)); s.pts(eyes=[(-.36,-.98,.36),(.36,-.98,.36)],mouth=(0,-1.1,-.45)); glight(.8,0); s.cam((.5,-8.2,-.3),(0,0,.42),62); s.bake(b,spp=60)
def s9w(b):
    """weapons"""
    s=new('s9w',os_=1.24); s.L('god'); god('cosmic',(0,0,0)); glight(.9,-1); s.cam((-5.2,-9.5,-.6),(-3.6,0,.6),46); s.bake(b,spp=52)
# ---------------- 10, 11
def s10a(b):
    s=new('s10a',os_=1.28,scale=.92); s.L('temple'); temple_ext(s,False); pu({k:m for k,m in Q.scaffold(8.0,9.6,-2.35,7,6,1).items()}); [pu({'granite':bx((x,y,z),(.42,.30,.22),rotm(rz=r))}) for x,y,z,r in((-2.3,-5.2,.22,10),(-1.5,-5.5,.22,-14),(-1.95,-5.3,.66,4),(2.7,-6.4,.22,20),(2.2,-4.2,.22,-8))]; pu({'ground':P.terrain(1.4,3.4,-8.2,-6.6,lambda x,y:.75*np.exp(-(((x-2.4)/.55)**2+((y-7.4+14.8)/.5)**2)),50,50)}) 
    s.L('men'); J=H.base_pose(1.68); J.update(elR=A((-.30,-.18,1.25)),wrR=A((-.16,-.36,1.42)),elL=A((.27,-.20,1.10)),wrL=A((.08,-.38,1.10)),che=A((0,-.05,1.27)),hed=A((0,-.14,1.58))); H.put(bl,H.person(J,'dhoti','short',seed=8,handR='fist',handL='fist',hzR=(.3,-1,.3),hzL=(-.3,-1,0),shawl=False),H.mats(bl,None,'w1',skin='#6f4a32',c2='#d8d0c0'),bl.M((-1.55,-6.35,0),H.rotm(rz=165)),300); H.put(bl,H.person(H.base_pose(1.66),'shirt','short',seed=9),H.mats(bl,None,'w2',skin='#6f4a32',c1='#c0a070',c1b='#a88858',c2='#4a4038'),bl.M((1.35,-5.6,0),H.rotm(rz=200)),330)
    s.L('fg'); pu({'woodd':bx((-.05,-10.75,.36),(.62,.42,.05))}); pu({'silkc':(lambda m:dict(m,col=0*m['V']))(P.terrain(-.50,.40,-11.05,-10.45,lambda x,y:.418+.008*np.sin(x*13)*np.sin(y*11),60,60))}); a=np.linspace(0,2*np.pi,70); pu({'gold':geo.join([geo.tube(np.stack([cx+.052*np.cos(a),cy+.052*np.sin(a),0*a+z],1),.0068,8) for cx,cy,z in((-.24,-10.86,.436),(-.21,-10.83,.450),(-.27,-10.80,.436),(.14,-10.60,.436))])}); L=geo.spline([(-.12,-10.62,.437),(-.05,-10.90,.437),(.07,-10.96,.437),(.20,-10.86,.437),(.24,-10.62,.437)],120); [pu({'gold':x}) for x in gold.necklace(L,.011,9,.034)[:1] if isinstance(x,dict)]; pu({'ruby2':geo.balls([(.07,-10.99,.445)],.022,3,(1,1.3,.6))},map=dict(ruby2='red'))
    bl.world('#6a9ae0','#ffe8c0',strength=.75,ground='#8a7a60'); leg('SUN',(0,0,20),4.0,'#ffd090',.02,(4.5,4.0,-4.6),'sun'); leg('AREA',(0,-13.6,3),50,'#ffe8c8',1.6,(0,-10,.5),'fill'); s.cam((0,-12.6,1.45),(0,-2,2.6),25); s.bake(b,spp=40)
def s10c(b):
    s=new('s10c',os_=1.24); s.L('back'); tile_floor('floors',-5,5,-6,6); pu({'stoned':bx((0,5.2,2),(5,.1,2.4))}); [pu(P.pillar(3.4,.22),(sg*1.5,2.6,0)) for sg in(-1,1)]; pu(Q.arch(1.05,2.35),(0,4.6,.5)); [pu({'granite':bx((0,4.1,.10+.2*i),(1.2-.12*i,.8-.1*i,.10))}) for i in range(3)]; idol((0,4.05,.60),.165); K,Fk=P.kuthu(1.2); [pu(K,(sg*.95,3.1,0)) for sg in(-1,1)]
    s.L('homa'); pu(P.homa(.95)); pu(P.flowers(50,(-.8,.8,-.95,-.72),.035,3,.0)); pu(P.plate(.26),(.62,-1.0,.0)); pu(P.chillies(150,.21,.14,3,.075),(.62,-1.0,.012)); pu(P.plate(.2),(-.68,-.95,0)); [pu(Q.coconut((-.68+a,-.95+c,.085),.075)) for a,c in((-.05,0),(.09,.03))]
    s.L('hand'); arms2('pr',(-.98,-.10,1.16),(-.64,-.24,.96),(-.29,-.16,.98),(1,.1,-.12),(0,0,1),'cup',skin='#7f5439',k=1.0); pu(P.plate(.19),(-.10,-.13,.985)); pu(P.chillies(110,.15,.10,5,.07),(-.10,-.13,.997))
    s.pts(k=np.concatenate([Fk+A([sg*.95,3.1,0]) for sg in(-1,1)]),fire=(0,0,.24),drop=(.10,-.08,1.0),face=(0,3.7,1.82)); bl.world('#2a2030','#4a3020',strength=.22,ground='#201410'); leg('POINT',(0,-.02,.62),30,'#ff7a28',.12,grp='fire'); leg('POINT',(0,-.75,.55),8,'#ff8a38',.2,grp='fire'); leg('POINT',(-.95,2.9,1.35),20,'#ff9a40',.08,grp='lamp'); leg('POINT',(.95,2.9,1.35),20,'#ff9a40',.08,grp='lamp'); leg('AREA',(0,2.2,2.6),40,'#ffc080',.5,(0,4,1.6),'lamp'); leg('AREA',(-1.4,-1.9,2.2),16,'#ffd8a8',.5,(-.2,-.2,.5),'key'); leg('AREA',(1.6,1.2,1.8),20,'#7f90ff',.5,(0,0,.6),'rim'); s.cam((.02,-2.55,1.28),(0,.6,.86),37); s.bake(b,spp=48)
def s11a(b):
    s=new('s11a',os_=1.28,scale=.95); s.L('sky'); pu(Q.skyline(3),(0,-20,0),0,(1,1,1.9)); s.L('mid'); road(2.6,(-8,110)); treeline(5,5.2,range(5,40,8)); pu(P.epole(),(-3.7,8,0)); pu(P.epole(),(-3.9,26,0)); [pu({'pole':P.wire((-3.7+x,8,6.6),(-3.9+x,26,6.6))}) for x in(-.8,-.4,.4,.8)]; [pu({'pole':P.wire((-3.7+x,8,6.6),(-3.4+x,-9,6.6))}) for x in(-.8,-.4,.4,.8)]; L=P.lamp_post(4.9); [pu(L,(2.75,y,0)) for y in(6.5,20,34)]
    s.pts(lamp=[(1.70,y,4.80) for y in(6.5,20,34)]); bl.world('#2c3c80','#e08860',strength=.55,ground='#2a2024'); leg('SUN',(0,0,10),.9,'#ff8a60',.05,(3,-6,-1.6),'dusk'); [leg('POINT',(1.70,y,4.68),420,'#ff9a3a',.12,grp='lamp') for y in(6.5,20,34)]; s.cam((.0,-4.6,1.55),(0,8,2.15),30); s.bake(b,spp=40)
if __name__=='__main__':
    for n in sys.argv[1].split('+'): globals()[n](sys.argv[2].split(',') if len(sys.argv)>2 else None)
