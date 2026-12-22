import sys,numpy as np,geo,bl,body,human as H,props as P,props2 as Q,pickle
import sets as SS
from sets import *
from sdf import rotm
bx=P.bx
def leg(*a,**k): return bl.light(*a,**k)
def tile_floor(k,x0,x1,y0,y1,n=1): pu({k:P.terrain(x0,x1,y0,y1,lambda x,y:0*x,4,4)})
# ---------------- 2A temple at dusk
def temple_ext(s,built=True):
    mp=None if built else {k:'concr' for k in('cream','terra','teal','skinA','skinB','skinC','goldp','gold')}
    pu({'granite':P.terrain(-16,16,-14,3,lambda x,y:.010*np.sign(np.sin(x*2.6))*np.sign(np.sin(y*2.6))+.006*np.sin(x*9)*np.cos(y*7),240,200)})
    pu(P.gopuram(6.2,10.2,5 if built else 2),(0,0,.35),map=mp); [pu({'granite':bx((0,-1.9-.35*i,.30-.10*i),(2.2+.3*i,.35,.08))}) for i in range(3)]
    if built:
        for sg in(-1,1):
            for i in range(26): pu({('whitew' if i%2 else 'trimr'):bx((sg*(3.3+.42*i),.2,1.25),(.21,.18,1.25))},base=90+i%2)
            pu({'terra':bx((sg*8.7,.2,2.56),(5.5,.26,.08))})
        g=P.garland([(-1.0,-1.86,2.95),(-.5,-1.90,2.45),(0,-1.92,2.80),(.5,-1.90,2.45),(1.0,-1.86,2.95)],.06,60); pu(g)
        for x in(-1.02,1.02): pu(P.garland([(x,-1.90,2.95),(x*1.02,-1.93,1.9),(x,-1.90,.7)],.06,60))
        idol((0,1.5,.62),.155); pu({'stoned':bx((0,2.3,1.6),(1.5,.05,1.7))}); pu({'granite':bx((0,1.4,.5),(.9,.7,.14))})
    else: pu({'stoned':geo.join([bx((0,2.3,1.6),(1.6,.05,1.8)),bx((-1.45,.9,1.6),(.05,1.4,1.8)),bx((1.45,.9,1.6),(.05,1.4,1.8))])})
    for sg,y,h,sd in((-1,5,7.5,3),(1,6,8,4),(-1.75,3.5,7,5),(1.8,3.8,6.6,6)): pu(P.tree(h,3.2,sd,nleaf=9000,leaf=.22),(sg*6.3,y,0),40*sd,1.0,map=dict(leaf='leafd') if built else None)
    pu(P.palm(11,4),(-4.6,6.5,0),0,1,map=dict(leaf='leafd') if built else None); pu(P.palm(10,7),(5.0,5.8,0),0,1,map=dict(leaf='leafd') if built else None)
def s2a(b):
    s=new('s2a',os_=1.34,scale=.90); s.L('temple'); temple_ext(s)
    s.L('people'); C=[('w',-1.55,-5.9,175,1.56,('#c02848','#9a1c38','#e8b040')),('d',-.62,-6.5,184,1.70,('#e8e0cc','#d8ccb0','#f0e8d8')),('w',.98,-6.1,190,1.58,('#d8902a','#b87418','#a01828')),('s',1.85,-5.4,186,1.72,('#7f97b0','#6a82a0','#3a3c48')),('w',.25,-5.0,180,1.52,('#2a7a6a','#1c5a50','#c02040')),('d',-2.4,-5.0,170,1.66,('#c8a050','#b08838','#f0e8d8'))]
    [pray(k,(x,y,0),r,h,c,i+1) for i,(k,x,y,r,h,c) in enumerate(C)]
    s.L('homa'); pu(P.homa(.95),(.12,-9.0,0)); pu(P.flowers(40,(-.9,1.1,-9.9,-9.65),.035,3,.0)); [pu(P.diya((x,-9.78,.0),.045)) for x in(-.75,.95)]
    s.L('fg'); pu(P.plate(.36),(-.30,-10.75,.22)); pu(P.chillies(230,.30,.19,1,.085),(-.30,-10.75,.235)); pu({'woodd':bx((-.30,-10.75,.12),(.42,.40,.09))}); pu(P.plate(.26),(.52,-10.6,.0)); pu(P.flowers(46,(.34,.70,-10.78,-10.42),.034,8,.03)); pu(P.chillies(26,.55,.01,5,.08),(.1,-10.95,.0)); pu(Q.coconut((.98,-10.5,.09),.085)); K,Fl=P.kuthu(.62); pu(K,(-.95,-10.35,0))
    s.pts(homa=(.12,-9.0,.22),diya=[(-.75,-9.835,.032),(.95,-9.835,.032)],kuthu=Fl+np.array([-.95,-10.35,0]),gate=(0,1.2,1.7),bulbs=[(x*(3.05*(1-k*.125)),-1.78*(1-k*.125)-.12,2.95+1.30*k-.03*k*k) for k in range(5) for x in np.linspace(-1,1,15-k*2)])
    bl.world('#26356e','#d8785a',strength=.55,ground='#2a1c20'); leg('SUN',(0,0,10),.55,'#ff9a70',.05,(-6,3,-1.6),'dusk'); leg('AREA',(-2.6,-4.2,.3),420,'#ffa550',1.0,(-1.2,0,5),'lamp'); leg('AREA',(2.6,-4.2,.3),420,'#ffa550',1.0,(1.2,0,5),'lamp'); leg('POINT',(0,.4,2.2),160,'#ffb860',.2,grp='gate'); leg('POINT',(0,-3.2,2.4),90,'#ffb060',.3,grp='gate'); leg('POINT',(.12,-9.0,.85),75,'#ff7a28',.15,grp='fire'); leg('AREA',(-1.6,-12.2,1.7),20,'#ffd0a0',.8,(-.2,-10.7,.2),'fire')
    s.cam((0,-12.6,1.35),(0,-2,2.55),25); s.bake(b,spp=44)
# ---------------- 2B, 10B, 11 sanctum
def sanctum(s,people=True,chil=True):
    s.L('back'); tile_floor('floors',-4,4,-6,1.6); pu({'stoned':bx((0,1.5,2),(3.2,.06,2.2))}); 
    for x in(-1.0,-.5,.5,1.0): pu({'stoned':bx((x*2.2,1.42,2),(.10,.05,2.2))})
    for sg in(-1,1): pu(P.pillar(3.5,.21),(sg*1.42,-.35,0)); pu(P.pillar(3.5,.21),(sg*1.55,-2.5,0)); pu({'stoned':bx((sg*2.6,-1.5,2),(.08,3.2,2.2))})
    pu({'stoned':bx((0,-.35,3.62),(2.4,.30,.14))}); pu({'stoned':bx((0,-1,3.95),(3,3,.1))}); [pu({'granite':bx((0,.45,.09+.17*i),(1.12-.12*i,.78-.10*i,.085))}) for i in range(3)]; pu({'silkc':P.terrain(-.60,.60,-.32,-.30,lambda x,y:0*x+.5,4,4)}) if False else None
    pu(Q.arch(1.05,2.35),(0,.92,.44)); pu(P.garland([(-1.2,-.62,3.35),(-.6,-.66,2.92),(0,-.66,3.22),(.6,-.66,2.92),(1.2,-.62,3.35)],.045,80))
    for x in(-1.16,1.16): pu(P.garland([(x,-.66,3.35),(x*1.0,-.68,2.4),(x,-.66,1.7)],.042,60))
    s.L('god'); idol((0,.40,.545),.163)
    g=P.garland([(-.24,.10,1.78),(-.225,-.05,1.42),(-.13,-.17,1.18),(0,-.21,1.10),(.13,-.17,1.18),(.225,-.05,1.42),(.24,.10,1.78)],.021,120); pu(g)
    s.L('fg'); K,Fk=P.kuthu(1.25,5); FL=[]
    for x in(-.86,.86): pu(K,(x,-.62,0)); FL.append(Fk+np.array([x,-.62,0]))
    Hl,Fh=P.hanging_lamp(1.3,.85); FH=[]
    for x in(-.62,.62): pu(Hl,(x,-.30,2.32)); FH.append(Fh+np.array([x,-.30,2.32]))
    dx=np.linspace(-.62,.62,7); [pu(P.diya((x,-.52-.0*abs(x),.0),.05)) for x in dx]; pu(P.flowers(120,(-.62,.62,-.40,-.30),.034,3,.17)); pu(P.flowers(60,(-.75,.75,-.78,-.60),.034,5,.0)); 
    if chil: pu(P.plate(.24),(-.36,-.98,.0)); pu(P.chillies(150,.20,.13,3,.07),(-.36,-.98,.012)); pu(P.plate(.22),(.38,-.98,.0)); [pu(Q.coconut((.38+a,-.98+b_,.085),.07)) for a,b_ in((-.07,0),(.08,.03),(.0,-.09))]
    s.pts(kuthu=np.concatenate(FL),hang=np.concatenate(FH),diya=[(x,-.52-.0525,.032) for x in dx],face=(0,.02,1.72))
    if people:
        s.L('dev'); pray('w',(-.60,-2.45,-.12),176,1.55,('#a81c44','#84142f','#e8b040'),1); pray('d',(.66,-2.55,-.12),186,1.68,('#e4dac0','#d4c8a8','#efe6d4'),2)
    bl.world('#2a2030','#4a3020',strength=.16,ground='#201410'); leg('POINT',(-.86,-.72,1.32),17,'#ff9a40',.08,grp='lampL'); leg('POINT',(.86,-.72,1.32),17,'#ff9a40',.08,grp='lampR'); leg('AREA',(0,-.95,.18),7,'#ff9038',.9,(0,.3,1.6),'lampR'); leg('AREA',(-.7,-1.9,2.7),26,'#ffd8a8',.5,(0,.2,1.5),'key'); leg('AREA',(.95,1.2,2.9),34,'#ffb060',.4,(0,.2,1.7),'rim'); leg('AREA',(-.95,1.2,2.9),30,'#ff8a50',.4,(0,.2,1.7),'rim'); leg('AREA',(0,-4.2,3.0),18,'#7f90ff',1.0,(0,-1,1),'amb')
def s2b(b): s=new('s2b',os_=1.24); sanctum(s); s.cam((0,-4.75,1.45),(0,.3,1.52),37); s.bake(b,spp=48)
def s11(b): s=new('s11',os_=1.24); sanctum(s,False); s.cam((0,-2.75,1.62),(0,.3,1.52),40); s.bake(b,spp=56)
def s11f(b):
    """hero face close"""
    s=new('s11f',os_=1.24); sanctum(s,False,False); s.cam((.10,-1.55,1.62),(0,.3,1.69),62); s.bake(b,spp=64)
# ---------------- 3 garden
hg=lambda x,y:.07*np.sin(x*.7+.4)*np.cos(y*.5)+.03*np.sin(x*2.1)*np.sin(y*1.7)
def fruits(tr,k,n,seed,s=.075):
    """hang fruit under the canopy of a tree mesh"""
    rs=np.random.RandomState(seed); V=tr['leaf']['V'][::8]; i=rs.choice(np.where(V[:,2]<np.percentile(V[:,2],45))[0],n); c=V[i]-np.array([0,0,.16]); return {k:geo.balls(c,s*rs.uniform(.85,1.15,n),2,(1,.85,1.25)),'stem':geo.join([geo.tube([a+[0,0,s],a+[0,0,.25]],.006,5) for a in c])}
def gground(L=(-6,60),W=26,dry=600,seed=0,gr=16000): pu({'soilr':P.terrain(-W,W,*L,hg,200,240)}); pu({'grass':P.grass(gr,(-7,7,L[0]+1,16),.17,seed,hg,lambda x,y:(np.sin(x*1.9+1)*np.cos(y*1.3)+.5*np.sin(x*5)*np.sin(y*4))>-.05)}); [pu({'leafd':P.bush((x_,40+4*np.sin(x_),0),3.2,1400,.55,i_)}) for i_,x_ in enumerate(np.arange(-26,27,3.6))]; pu({'dry':P.fallen(dry,(-5,5,L[0]+1,10),.10,seed+1,hg)})
def orchard(seed=0,path=1.5,rows=range(3,34,5),dark=False):
    mp=dict(leaf='leafd') if dark else None; T1=P.tree(5.2,2.6,seed+1,nleaf=11000,leaf=.17); T2=P.tree(4.6,2.4,seed+2,nleaf=11000,leaf=.14); B=[P.banana(3.0+.4*i,9,seed+i) for i in range(3)]; pl=[P.palm(9,seed),P.palm(10.5,seed+3)]; rs=np.random.RandomState(seed)
    F1=fruits(T1,'mango',60,seed); F2=fruits(T2,'chikoo',60,seed,.055)
    for i,y in enumerate(rows):
        for sg in(-1,1):
            x=sg*(path+2.0+rs.uniform(0,.9)); r=rs.uniform(0,360); a=(i+(sg>0))%2; t=(x,y+rs.uniform(-.8,.8),0); pu([T1,T2][a],t,r,map=mp); pu([F1,F2][a],t,r) if not dark and y<16 else None
            pu(B[(i*2+(sg>0))%3],(sg*(path+.35+rs.uniform(0,.5)),y-2.2+rs.uniform(-.5,.5),0),rs.uniform(0,360),1,map=dict(leafb='leafd') if dark else None)
            if i%2==0: pu(pl[(sg>0)*1],(sg*(path+4.2),y+2.4,0),rs.uniform(0,360),1,map=mp)
def day(sun=3.4,az=(4.5,5,-6.5),amb=.75,sc='#ffd59a',top='#5a92d8',hor='#ffe2b0'): bl.world(top,hor,strength=amb,ground='#8a7040'); leg('SUN',(0,0,20),sun,sc,.02,az,'sun')
def s3a(b):
    s=new('s3a',os_=1.28,scale=.95); s.L('mid'); gground(); orchard(3); s.L('fgL'); B=P.banana(2.7,8,5); pu(B,(-1.45,-3.0,0),30); T=P.tree(4.6,2.4,9,nleaf=5200,leaf=.15); 
    s.L('fgR'); rs=np.random.RandomState(2); br=geo.spline([(1.6,-3.9,2.6),(1.0,-3.95,2.45),(.45,-4.0,2.55),(.1,-4.0,2.40)],30); pu({'bark':geo.tube(br,np.linspace(.035,.008,30),8)}); i=rs.randint(4,30,150); d=np.stack([rs.normal(-.3,.6,150),rs.normal(0,.6,150),rs.normal(-.45,.4,150)],1); pu({'leaf':P.leaves(br[i]+rs.normal(0,.05,(150,3)),d,np.stack([rs.normal(0,.4,150),0*i-.6,1+0*i],1),rs.uniform(.12,.20,150),.55,rs)}); pu({'mango':geo.balls([(.62,-3.98,2.22),(.80,-4.02,2.16),(.28,-4.0,2.18)],.058,3,(1,.85,1.25)),'stem':geo.join([geo.tube([(x,-4,2.5),(x,-4,z+.05)],.005,5) for x,z in((.62,2.22),(.8,2.16),(.28,2.18))])})
    day(4.2,(-3.8,-5.5,-5.2)); leg('AREA',(0,-7,3),70,'#fff0d0',2,(0,0,1.5),'fill'); s.cam((0,-5.6,1.65),(0,5,2.1),29); s.bake(b,spp=40)
def jacktree(t,seed=11,nl=15000):
    T=P.tree(7.0,3.4,seed,trunk=.42,nleaf=nl,leaf=.16,leafw=1.0); pu(T,t,0); rs=np.random.RandomState(seed); 
    V=T['bark']['V']; got=[]
    for i in range(400):   # fruit hangs from real bark: pick a point on the camera side, stalk grows out of it
        z=rs.uniform(1.55,3.0); q=V[np.abs(V[:,2]-z)<.05]; q=q[np.hypot(q[:,0],q[:,1])<1.0]
        if len(q)<8 or len(got)>=8: continue
        m=q.mean(0); b=q[rs.randint(len(q))]; o=geo.norm((b-m)*[1,1,0]); sz=rs.uniform(.13,.19)
        if o[1]>-.25: continue
        c=b+o*(sz*.95)+np.array([0,0,-.16])
        if any(np.linalg.norm((c-g)*[1,1,.72])<1.12*(sz+w) for g,w in got): continue
        got.append((c,sz)); J,_=P.jackfruit(c+np.array(t),sz,rs); st=geo.tube(geo.spline([b-o*.05+[0,0,.03],b+o*sz*.5+[0,0,.05],c+[0,0,.05],c+[0,0,-.04]],14)+np.array(t),.021,7); pu({'jack':J,'stem':st})
def s3b(b):
    s=new('s3b',os_=1.24); s.L('mid'); gground(gr=13000); orchard(7,3.2,range(6,34,5)); s.L('tree'); jacktree((.25,1.35,0)); s.L('shr'); pu(P.shrineM(1.12),(-.1,-.15,.42)); pu({'leaf':P.bush((1.75,.5,.1),.45,1500,.11,3)}); pu({'leaf':P.bush((-1.7,.8,.1),.5,1500,.11,4)}); pu({'grass':P.grass(900,(-2,2,-1.9,-1.1),.16,3,hg)}); s.pts(diya=[(x*1.12-.1,-.15-.53*1.12,.42-.13*1.12) for x in(-.35,0,.35)])
    s.L('fg'); rs=np.random.RandomState(5); br=geo.spline([(-1.5,-2.9,2.75),(-.9,-2.95,2.55),(-.3,-3.0,2.62)],30); i=rs.randint(2,30,130); pu({'bark':geo.tube(br,np.linspace(.03,.008,30),8),'leaf':P.leaves(br[i]+rs.normal(0,.06,(130,3)),np.stack([rs.normal(.2,.6,130),rs.normal(0,.6,130),rs.normal(-.45,.4,130)],1),np.stack([rs.normal(0,.4,130),0*i-.6,1+0*i],1),rs.uniform(.12,.2,130),.8,rs)})
    day(4.4,(3.4,-4.6,-5.6),.7); leg('AREA',(-2,-5,2.2),60,'#ffe8c0',1.6,(0,0,.8),'fill'); leg('POINT',(-.1,-1.0,.6),4,'#ff9a40',.1,grp='lamp'); s.cam((0,-4.6,1.35),(0,0,1.35),33); s.bake(b,spp=44)
def s3c(b):
    s=new('s3c',os_=1.24); s.L('mid'); gground(gr=13000,seed=4); orchard(9,3.4,range(5,34,5)); s.L('shr'); pu(P.shrineC(),(.62,0,.0),-6); pu({'leaf':P.bush((1.9,.4,.1),.45,1500,.11,3)}); pu({'hibiscus':P.leaves(np.random.RandomState(1).normal(0,.30,(40,3))*[1,1,.6]+[1.9,.2,.5],np.random.RandomState(2).normal(0,1,(40,3)),np.random.RandomState(3).normal(0,1,(40,3)),.07,1.2)})
    s.L('ppl'); pray('w',(.30,-1.75,0),188,1.56,('#d06a20','#a84e14','#7a1020'),1); pray('d',(1.04,-1.95,0),176,1.68,('#e8e0cc','#d8ccb0','#d8d0bc'),2)
    s.L('lady'); grandma(H.base_pose(1.52,hed=(0,-.035,1.434),elR=(-.25,-.02,1.0),elL=(.25,-.02,1.0),wrR=(-.20,-.27,.90),wrL=(.20,-.27,.90)),t=(-.98,-1.12,0),r=14,face=.55); s.L('sell'); [pu(P.basket(.25,f,i),(x,y,z)) for i,(f,x,y,z) in enumerate((('mango',-.98,-1.92,.42),('guava',-.48,-2.0,.42),('chikoo',-1.46,-1.80,.42)))]; pu({'woodl':geo.join([bx((-.97,-1.88,.40),(.85,.36,.02))]+[bx((-.97+a*.75,-1.88+c*.30,.19),(.03,.03,.19)) for a in(-1,1) for c in(-1,1)])}); J,st=P.jackfruit((-1.40,-2.28,.42),.14);  pu({'jack':J})
    s.pts(diya=[(.62+x*.995,-.67-x*-.1,.20) for x in(-.42,.42)])
    day(4.2,(4.2,-3.6,-5.2),.7); leg('AREA',(-2,-6,2.5),70,'#ffe8c0',1.6,(0,0,.9),'fill'); leg('POINT',(.62,-.5,1.0),5,'#ff9a40',.1,grp='lamp'); s.cam((-.12,-5.4,1.5),(-.10,0,1.42),35); s.bake(b,spp=44)
def s4b(b):
    s=new('s4b',os_=1.28,scale=.95); s.L('mid'); gground(dry=2600,seed=6,gr=4200); orchard(3,2.1,range(6,40,5),True); pu(P.shrineC(),(-1.5,2.3,0),14); s.L('car'); pu(Q.car2(),(1.05,4.6,0),180 if False else 0+4); s.noshadow('car')
    s.L('fg'); pu({'grass':P.grass(260,(-1.9,-.6,-4.1,-3.4),.5,3)}); pu({'dry':P.fallen(70,(-1.5,1.5,-3.9,-2.4),.09,8,hg)})
    s.pts(diya=[(-1.5-.42,1.62-.1,.20),(-1.5+.42,1.62+.1,.20)],tail=[(1.05-.62-.14,6.65,.70),(1.05+.62-.14,6.65,.70)]); bl.world('#46587c','#b8907a',strength=.5,ground='#40352c'); leg('SUN',(0,0,20),1.0,'#ff9a68',.06,(-5,-7,-1.9),'sun'); leg('POINT',(-1.5,1.4,.9),7,'#ff9a40',.1,grp='lamp'); leg('AREA',(0,-7,4),45,'#8fa8e0',3,(0,0,1),'fill'); s.cam((0,-5.6,1.65),(0,5,1.9),30); s.bake(b,spp=40)
# ---------------- 4A, 5A, 5B, 5C
def s4a(b):
    s=new('s4a',os_=1.26); s.L('t'); pu({'woodd':P.terrain(-1.2,1.2,-1.2,1.2,lambda x,y:.0008*np.sin(x*60+3*np.sin(y*3)),200,60)}); pu(Q.deed((-.02,.085),-9,.002,1)); pu(Q.deed((.085,.05),7,.006,2)); pu(Q.deed((-.045,-.055),-3,.011,3)); 
    s.L('p'); pn=Q.pen(); [bl.add(k,m,SS.M[k],pass_index=50+i,mw=bl.M((.075,-.205,.0205),rotm(ry=90)@rotm(rz=0),1) if False else bl.M((-.02,-.245,.0215),rotm(rz=24)@rotm(ry=84),1)) for i,(k,m) in enumerate(pn.items())]; pu({'iron2':geo.join([geo.tube(np.stack([-.17+.022*np.cos(np.linspace(0,6.28,40)),.21+.022*np.sin(np.linspace(0,6.28,40)),0*np.linspace(0,1,40)+.004],1),.0025,8),geo.tube([(-.17,.188,.006),(-.155,.115,.006)],.0035,8),bx((-.150,.125,.006),(.010,.004,.002)),bx((-.151,.135,.006),(.008,.003,.002))])})
    f=[o for o in H.put(bl,H.person(H.base_pose(1.0),'shirt','short',seed=6),H.mats(bl,None,'f'),bl.M((.10,1.25,-.27),None,1.0),190).values()]; 
    for o in f: o['nocam']=True
    leg('SPOT',(.42,3.6,2.3),900,'#ffc888',.03,(.0,.1,0),'sun',44); bl.world('#5a6a90','#a08870',strength=.35,ground='#40352c'); leg('AREA',(-1,-.8,.9),3.2,'#8fa8e0',.6,(0,0,0),'fill')
    s.cam((.02,-.62,.70),(.0,-.005,0),44); s.bake(b,spp=56,paint=dict(kuw=3,lw=1.0))
def s5a(b):
    s=new('s5a',os_=1.26); s.L('t'); pu({'woodd':P.terrain(-1,1,-1,1,lambda x,y:0*x,40,40)}); c=.27; pu({'mat':P.terrain(-.42,.42,-.50,.50,lambda x,y:.004+.0012*np.sign(np.sin(x*260))*np.sign(np.sin(y*260)),260,300)}); pu({'silkc':(lambda m:dict(m,col=np.stack([((np.maximum(np.abs(m['V'][:,0]),np.abs(m['V'][:,1]))>c*.93)&(np.maximum(np.abs(m['V'][:,0]),np.abs(m['V'][:,1]))<c*.98)).astype(np.float32)]*3,1)))(P.terrain(-c,c,-c,c,lambda x,y:.008+.0022*np.sin(x*13+2)*np.sin(y*11),200,200))})
    rs=np.random.RandomState(3); L=[]; q=.21
    for a in(-1,-.5,.5,1): L+= [((-q,a*q),(q,a*q)),((a*q,-q),(a*q,q))] if abs(a)==1 else [((-q,a*q),(-q*.5,a*q)),((q*.5,a*q),(q,a*q)),((a*q,-q),(a*q,-q*.5)),((a*q,q*.5),(a*q,q))] 
    L+=[((-q*.5,-q*.5),(q*.5,-q*.5)),((-q*.5,q*.5),(q*.5,q*.5)),((-q*.5,-q*.5),(-q*.5,q*.5)),((q*.5,-q*.5),(q*.5,q*.5)),((0,-q),(0,-q*.5)),((0,q*.5),(0,q)),((-q,0),(-q*.5,0)),((q*.5,0),(q,0))]; pts=np.concatenate([np.stack([np.linspace(a[0],d[0],70),np.linspace(a[1],d[1],70),0*np.linspace(0,1,70)+.0115],1) for a,d in L]); pu({'jasmine':geo.balls(pts+rs.normal(0,.0011,pts.shape)*[1,1,.4],.0024,1)})
    K,Fl=P.kuthu(.20,5); pu(K,(-.255,.34,.004)); pu(P.diya((.27,-.37,.006),.034)); pu({'leaf':P.leaves(np.array([(.24,.33,.012),(.27,.36,.015),(.21,.37,.018)]),np.array([(.3,1,0),(-.3,1,0),(1,.4,0)]),np.array([(0,0,1.)]*3),.13,.9)}); pu(P.flowers(16,(.18,.31,.27,.33),.017,2,.02)); pu({'brass':geo.join([geo.xf(geo.lathe([(.0,.0),(.012,0),(.013,.0015),(.012,.003),(.0,.003)],30),None,(x,y,.012)) for x,y in((-.30,-.34),(-.275,-.36),(-.31,-.372),(-.265,-.33))])})
    s.pts(kuthu=Fl+np.array([-.255,.34,.004]),diya=(.27,-.37-.0357,.006+.022))
    cs=[Q.cowrie(.0135,True),Q.cowrie(.0135,False)]; n=27; e=np.stack([rs.uniform(-.17,.17,n),rs.uniform(-.17,.17,n)],1)
    for _ in range(60):
        d=e[:,None]-e[None]; r=np.linalg.norm(d,axis=-1)+np.eye(n); e+=(d/r[...,None]*np.clip(.034-r,0,1)[...,None]).sum(1)*.5
    up=rs.rand(n)<.6; ro=rs.uniform(0,360,n); st=np.stack([rs.normal(0,.030,n),rs.normal(0,.030,n)],1); ST=[]
    for k in range(9):
        t=k/8; u=1-(1-t)**2.4; s.L(f'k{k}'); G=[]
        for i in range(n):
            p=st[i]*(1-u)+e[i]*u; dv=e[i]-st[i]; ax=np.arctan2(dv[1],dv[0]); roll=(1-u)*560*(1 if i%2 else -1); lift=.0065*abs(np.sin(np.radians(roll)))+(.020*(i%3)*(1-u)**2); G.append(geo.xf(cs[0 if up[i] else 1],rotm(rz=np.degrees(ax))@rotm(ry=roll)@rotm(rz=ro[i]),(p[0],p[1],.0125+lift),1.0))
        pu({'shell':geo.join(G)}); ST.append(st*(1-u)+e*u)
    s.pts(sh=np.concatenate([np.c_[q_,0*q_[:,:1]+.018] for q_ in ST]))
    leg('POINT',(-.255,.30,.27),2.6,'#ff9a40',.02,grp='lamp'); leg('POINT',(.27,-.40,.10),.55,'#ff9a40',.015,grp='lamp2'); leg('AREA',(.3,.6,1.4),7,'#ffd8a8',.35,(0,0,0),'key'); bl.world('#3a4470','#4a3828',strength=.25)
    s.cam((0,-.10,1.06),(0,.0,0),46); s._flush(); s.cur=None
    for k in range(9):
        for q_,obs in s.layers.items():
            if q_[0]=='k':
                for o in obs: o.hide_render=q_!=f'k{k}'
        if not b or f'k{k}' in b: s.bake([f'k{k}'],spp=36,paint=dict(kuw=3,lw=1.0))
    # table twice: clean, and with the settled shells' contact shadows
    s.layers={'t0':s.layers['t'],**s.layers}
    for tn in('t','t0'):
        if b and tn not in b: continue
        for q_,obs in s.layers.items():
            if q_[0]=='k':
                for o in obs: o.hide_render=(q_!='k8') if tn=='t' else True
        s.bake([tn],spp=44,paint=dict(kuw=3,lw=1.0))
def s5b(b):
    s=new('s5b',os_=1.26); s.L('man'); father(t=(.55,2.5,-.30),r=-160); s.L('lamp'); K,Fl=P.kuthu(1.1,5); pu(K); pu(P.garland([(-.05,-.035,.80),(-.075,-.05,.70),(0,-.085,.63),(.075,-.05,.70),(.05,-.035,.80)],.012,70)); s.pts(kuthu=Fl); leg('POINT',(0,-.10,1.06),1.6,'#ff9a40',.05,grp='lamp'); leg('AREA',(.7,.8,1.5),9,'#ff9a50',.3,(0,0,.9),'rim'); leg('AREA',(-.8,.5,1.3),7,'#6f8cff',.3,(0,0,.9),'rim2'); leg('AREA',(1.6,3.6,2.2),40,'#ff9a50',.5,(.5,2.5,1.1),'rim'); bl.world('#3a4470','#5a3a28',strength=.3,ground='#201410'); s.cam((0,-.98,1.10),(0,0,.96),50); s.bake(b,spp=64,paint=dict(kuw=3))
def s5c(b):
    s=new('s5c',os_=1.24); s.L('mid'); gground(gr=12000,seed=8); orchard(5,3.2,range(5,30,5)); jacktree((.9,1.5,0),12,9000); s.L('shr'); pu(P.shrineM(1.0),(.05,-.05,.42)); pu({'grass':P.grass(700,(-1.6,1.6,-1.2,-.9),.15,3,hg)}); s.pts(diya=[(x+.05,-.05-.53,.42-.13) for x in(-.35,0,.35)],hands=(.12,-1.20,1.02))
    s.L('boy'); J=H.base_pose(1.72,hed=(0,-.13,1.60),nek=(0,-.055,1.46),che=(0,-.02,1.28),elR=(-.23,-.20,1.12),elL=(.23,-.20,1.12),wrR=(-.055,-.44,1.10),wrL=(.055,-.44,1.10)); gourish(J,(.36,-1.72,-.02),194,handR='cup',handL='cup',hzR=(.28,-1,.0),hzL=(-.28,-1,.0),pR=(0,0,1),pL=(0,0,1))
    fl=P.flowers(26,(-.055,.055,-.065,.055),.024,3,.0); pu(fl,(.24,-1.24,1.135),14)
    day(3.6,(4.2,-3.0,-5.0),.6,'#ffcf90'); leg('AREA',(-2.2,-3.6,2.4),55,'#ffe8c0',1.2,(.2,-.8,.9),'fill'); leg('POINT',(.05,-.85,.6),4,'#ff9a40',.1,grp='lamp'); s.cam((-.42,-3.35,1.72),(.14,-.55,.86),40); s.bake(b,spp=44)
def s4c(b):
    s=new('s4c',os_=1.24); s.L('house'); W=lambda c,h,k='wall':pu({k:bx(c,h)}); W((-2.6,0,1.6),(1.7,.10,1.6)); W((2.75,0,1.6),(1.85,.10,1.6)); W((0,0,.50),(.95,.10,.50)); W((0,0,2.72),(.95,.10,.50)); W((0,-.03,.25),(4.5,.12,.25),'trimr')
    for x in(-.93,.93): W((x,-.05,1.61),(.05,.12,.65),'woodd')
    for z in(.98,2.24): W((0,-.05,z),(.98,.13,.05),'woodd')
    [pu({'iron2':geo.tube([(x,-.06,1.0),(x,-.06,2.22)],.011,8)}) for x in np.linspace(-.78,.78,9)]; W((0,-.06,1.62),(.88,.02,.02),'iron2')
    W((2.25,-.09,1.12),(.50,.04,1.05),'woodd'); [W((2.25+a*.24,-.14,z),(.19,.02,.38),'woodl') for a in(-1,1) for z in(.65,1.55)]
    pu({'terra':Q.rooftiles(-4.4,4.4,-1.5,1.2,2.75,3.9,46,11)}); W((0,-1.35,2.76),(4.4,.06,.06),'woodd'); pu({'soilr':P.terrain(-8,8,-7,-1.5,hg,120,80)}); W((0,-.75,.06),(4.4,.85,.10),'floor'); pu({'leafd':P.bush((3.0,-1.9,.1),.5,1500,.12,3)}); pu({'leafd':P.bush((-3.5,-1.4,.1),.6,1500,.12,4)}); [pu(P.palm(9,i),(x,4.5+i,0),0,1,map=dict(leaf='leafd')) for i,x in enumerate((-3.2,3.6))]; pu({'dry':P.fallen(160,(-3,3,-5,-1.8),.08,4,hg)})
    s.L('in'); W((0,3.0,1.6),(3.4,.05,1.6),'wall'); pu(Q.calendar(.42,.60),(.52,2.93,1.88)); s.L('fam'); mother(t=(-.42,.55,.20),r=30); father(J=H.base_pose(1.70,hed=(0,-.07,1.565),wrR=(-.06,-.24,1.56),elR=(-.25,-.12,1.20)),t=(.36,.65,.14),r=-24,handR='open',hzR=(0,-.2,1),pR=(0,1,0)); grandpa(t=(.0,1.25,.22),r=10)
    s.L('por'); [pu({'woodd':geo.lathe([(.09,0),(.09,.1),(.06,.16),(.06,2.4),(.09,2.5),(.09,2.72)],20)},(x,-1.35,0)) for x in(-1.9,.74)]; pu(Q.tulsi(),(-.50,-1.95,0)); pu(P.diya((-.50,-2.20,.90),.05)); s.pts(diya=(-.50,-2.25,.932)); bl.world('#1a2c5a','#22365f',strength=.45,ground='#0a1020'); leg('SUN',(0,0,10),2.6,'#9ab6ff',.03,(3.2,5,-1.9),'moon').visible_glossy=False; leg('POINT',(.1,2.35,2.55),130,'#ffb050',.12,grp='room'); leg('POINT',(-.50,-2.42,1.12),4.0,'#ff9a40',.04,grp='lamp'); s.cam((.10,-4.7,1.55),(.0,0,1.70),34); s.bake(b,spp=48)
if __name__=='__main__':
    for n in sys.argv[1].split('+'): globals()[n](sys.argv[2].split(',') if len(sys.argv)>2 else None)
