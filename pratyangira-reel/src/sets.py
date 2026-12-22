import sys,numpy as np,pickle,geo,bl,mats,pmats,human as H,props as P,divine
from bake import Set,OUT
S='/tmp/claude-0/s/792872091202/scratchpad/'
G=lambda k:pickle.load(open(S+f'g_{k}.pkl','rb'))
M=None
def new(name,**kw):
    global M; s=Set(name,**kw); M=pmats.all_(); return s
def pu(p,t=(0,0,0),r=0,s=1,map=None,**k): return pmats.put(p,M,bl.M(t,P.rotm(rz=r),s),map=map,**k)
def god(kind,t,s=1.0,r=0,who=None,rx=0,skip=(),eye=None):
    m={k:v for k,v in G(kind).items() if k not in skip}
    if kind=='cosmic':
        import body as B_
        for k,v in B_.standing_skirt().items(): m[k]=geo.join([m[k],v])
    mm=mats.goddess(kind) if kind in('idol','cosmic') else divine.materials(bl,mats,kind); return mats.put(m,mm,bl.M(t,P.rotm(rx=rx,rz=r),s))
IDZ=7.42   # idol base offset in its own units
def idol(t,s,r=0,**k): return god('idol',(t[0],t[1],t[2]+IDZ*s),s,r,**k)
hump=lambda x,y:.05*np.sin(x*.9)*np.cos(y*.7)+.03*np.sin(x*2.3+y*1.7)
# ------------- characters (locked looks)
def gourish(J=None,t=(0,0,0),r=0,**k): return H.put(bl,H.person(J or H.base_pose(1.72),'shirt','short',seed=2,**k),H.mats(bl,None,'g',skin='#98694a',c1='#a9bfd2',c1b='#93acc4',c2='#2c2f3a'),bl.M(t,H.rotm(rz=r)),130)
def mother(J=None,t=(0,0,0),r=0,**k): return H.put(bl,H.person(J or H.base_pose(1.60),'saree','bun',fem=1,seed=3,**k),H.mats(bl,None,'m',skin='#98694a',c2='#0f6a5a',c2b='#0a4f46',c3='#8a1226'),bl.M(t,H.rotm(rz=r)),150)
OLDJ=lambda:H.base_pose(1.62,hed=(0,-.09,1.505),nek=(0,-.04,1.37),che=(0,.0,1.20),shR=(-.155,-.02,1.31),shL=(.155,-.02,1.31))
def oldman(J=None,t=(0,0,0),r=0,**k): return H.put(bl,H.person(J or OLDJ(),'dhoti','old',old=1,seed=4,**k),H.mats(bl,None,'o',skin='#7f5439',hair='#d9d6cf',c1='#efe7d6',c2='#f2ecdf'),bl.M(t,H.rotm(rz=r)),170)
def father(J=None,t=(0,0,0),r=0,**k): return H.put(bl,H.person(J or H.base_pose(1.70),'shirtdhoti','short',seed=6,stout=1.1,**k),H.mats(bl,None,'f',skin='#8a6044',hair='#1e1a18',c1='#e8dfc8',c1b='#dcd0b4',c2='#efe8d8'),bl.M(t,H.rotm(rz=r)),190)
def grandpa(J=None,t=(0,0,0),r=0,**k): return H.put(bl,H.person(J or OLDJ(),'dhoti','old',old=1,seed=7,**k),H.mats(bl,None,'gp',skin='#80573e',hair='#e6e3dc',c1='#d8b060',c1b='#c89a48',c2='#f0e8d4'),bl.M(t,H.rotm(rz=r)),210)
def grandma(J=None,t=(0,0,0),r=0,**k): return H.put(bl,H.person(J or H.base_pose(1.52,hed=(0,-.03,1.436)),'saree','bun',fem=1,seed=8,**k),H.mats(bl,None,'gm',skin='#8a6044',hair='#93908a',c2='#7a2a5a',c2b='#5a1c44',c3='#d8a030'),bl.M(t,H.rotm(rz=r)),230)
PRAY=lambda h=1.65:H.base_pose(h,elR=(-.23*h/1.7,-.09,1.12*h/1.7),elL=(.23*h/1.7,-.09,1.12*h/1.7),wrR=(-.03,-.23,1.22*h/1.7),wrL=(.03,-.23,1.22*h/1.7))
def pray(kind,t,r=0,h=1.65,c=('#b03060','#8a2048','#e0a030'),seed=0):
    J=PRAY(h); kw=dict(handR='namaste',handL='namaste',hzR=(0,-.35,1),hzL=(0,-.35,1),pR=(1,0,0),pL=(-1,0,0),seed=seed)
    if kind=='w': p=H.person(J,'saree','bun',fem=1,**kw); m=H.mats(bl,None,f'pw{seed}',c2=c[0],c2b=c[1],c3=c[2])
    elif kind=='d': p=H.person(J,'shirtdhoti','short',**kw); m=H.mats(bl,None,f'pd{seed}',c1=c[0],c1b=c[1],c2=c[2])
    else: p=H.person(J,'shirt','short',**kw); m=H.mats(bl,None,f'ps{seed}',c1=c[0],c1b=c[1],c2=c[2])
    return H.put(bl,p,m,bl.M(t,H.rotm(rz=r)),250+seed*10)
RIDE=dict(pel=(0,.40,.95),che=(0,.31,1.28),nek=(0,.27,1.46),hed=(0,.22,1.62),shR=(-.165,.28,1.40),shL=(.165,.28,1.40),elR=(-.31,.08,1.16),elL=(.31,.08,1.16),wrR=(-.335,-.17,1.08),wrL=(.335,-.17,1.08),hiR=(-.10,.36,.93),hiL=(.10,.36,.93),knR=(-.17,-.06,.80),knL=(.26,.02,.56),anR=(-.14,-.10,.44),anL=(.36,.12,.09))
def rider(t,r=0,**k):
    J={a:np.array(b,float) for a,b in RIDE.items()}; J.update(k.pop('J',{})); pu(P.scooter(),t,r,base=300); return gourish(J,t,r,handR='fist',handL='fist',hzR=(0,-1,-.25),hzL=(0,-1,-.25),pR=(0,-.2,-1),pL=(0,-.2,-1),bag=True,**k)
def cards(n,x0,x1,y0,y1,seed,**k):
    rs=np.random.RandomState(seed); return [(rs.uniform(x0,x1),rs.uniform(y0,y1),rs.uniform(0,360)) for _ in range(n)]
def road(wid=2.6,L=(-8,70),wet=False):
    pu({'asphalt':P.terrain(-wid,wid,*L,lambda x,y:.02*np.sin(x*3)*np.cos(y*1.3)-.025*(x/wid)**2,60,300)}); 
    for y in np.arange(L[0],L[1],3.0): pu({'line':P.terrain(-.05,.05,y,y+1.4,lambda x,yy:0*x+.022,3,6)})
    for s in(-1,1):
        f=lambda x,y,s=s:.06+hump(x,y)+.10*np.clip(np.abs(x)-wid,0,1); a,b=(wid-.15,16); pu({'ground':P.terrain(*(sorted((s*a,s*b))),*L,f,90,220)}); g=P.grass(9000,(*sorted((s*(wid-.1),s*(wid+4))),-3,26),.22,5+s,f); pu({'grass':g}); pu({'dry':P.fallen(500,(*sorted((s*(wid-1.0),s*(wid+3))),-3,20),.08,9+s,lambda x,y:f(x,y)+.02)})
def treeline(seed=0,near=5.5,ys=range(3,60,5),dark=True):
    rs=np.random.RandomState(seed); T=[P.tree(rs.uniform(6,8),rs.uniform(2.6,3.4),seed*10+i,nleaf=9000,leaf=.21) for i in range(3)]; ob=[]
    for i,y in enumerate(ys):
        for s in(-1,1): pu(T[(i+(s>0))%3],(s*(near+rs.uniform(-.6,1.6)),y+rs.uniform(-1.5,1.5),0),rs.uniform(0,360),rs.uniform(.85,1.25),map=dict(leaf='leafd') if dark else None)
    pl=P.palm(9,seed); [pu(pl,(s*(near+2.8+rs.uniform(0,2)),y,0),rs.uniform(0,360),rs.uniform(.85,1.15),map=dict(leaf='leafd') if dark else None) for s,y in((-1,16),(1,24),(-1,33),(1,41))]
    rs2=np.random.RandomState(seed+4); [pu({'leafd' if dark else 'leaf':P.bush((0,0,.2),.9,1500,.16,i)},(s*(near-1.3+rs2.uniform(0,1.6)),y,0),0,rs2.uniform(.7,1.4)) for i,y in enumerate(range(2,40,3)) for s in(-1,1)]
# =================== SETS
def s1a(b):
    s=new('s1a'); s.L('mid'); road(); treeline(1,7.4); pu(P.epole(),(3.7,9,0)); pu(P.epole(),(3.9,26,0)); [pu({'pole':P.wire((3.7+x,9,6.6),(3.9+x,26,6.6))}) for x in(-.8,-.4,.4,.8)]; [pu({'pole':P.wire((3.7+x,9,6.6),(3.4+x,-9,6.6))}) for x in(-.8,-.4,.4,.8)]
    pu(P.lamp_post(4.9),(2.75,7.2,0)); s.L('old'); J=OLDJ(); J.update(wrR=np.array((-.30,-.12,.98)),elR=np.array((-.25,.02,1.10))); oldman(J,(-.35,9.0,0),180,handR='fist',hzR=(0,-1,0),pR=(1,0,0)); pu({'pole':geo.tube([(-.05,9.12,0),(-.05,9.10,1.12)],.016,8)})
    s.L('bag'); pu(P.cloth_bag(0.0,h=.007,hang=True),(-.42,3.9,0),18,1.25); s.L('hero'); rider((.42,0,0),180)
    s.L('fg'); pu({'grass':P.grass(260,(-1.6,-.75,-3.1,-2.2),.55,3)}); pu({'grass':P.grass(200,(1.15,1.9,-3.1,-2.3),.5,4)})
    bl.world('#1a2c5a','#22365f',strength=.32,ground='#0a1020'); bl.light('SUN',(0,0,10),.8,'#8fb0ff',.03,(4,5,-10),'moon'); bl.light('POINT',(1.70,7.2,4.72),520,'#ff9a3a',.15,grp='lamp'); bl.light('SPOT',(.42,.55,1.05),700,'#ffe2a8',.05,(.0,7,.1),'head',58,blend=.7); bl.light('AREA',(-2.6,-2.6,2.6),45,'#7f9cff',1.2,(.4,0,1.1),'rim'); bl.light('AREA',(2.0,3.2,2.4),60,'#ffb060',.8,(.4,.2,1.2),'lamp')
    bl.light('POINT',(-.42,3.8,.7),30,'#ffb040',.12,grp='magic')
    s.cam((.05,-4.4,1.75),(-.05,5,1.25),30); s.bake(b,spp=48)
BAGN=14
def s1b(b):
    s=new('s1b'); s.L('gr'); pu({'asphalt':P.terrain(-4,4,-3,9,lambda x,y:.012*np.sin(x*5)*np.cos(y*3),160,160)}); pu({'dry':P.fallen(170,(-2,2,-1.2,4),.07,3)}); pu({'grass':P.grass(4000,(-4,4,4.5,9),.3,5)}); pu({'leafd':P.bush((0,0,.2),1,2500,.12,1)},(-2.2,6.2,0)); pu({'leafd':P.bush((0,0,.2),1,2500,.12,2)},(2.0,6.6,0),0,1.3)
    for i in range(BAGN):
        o=(i/(BAGN-1)); s.L(f'b{i:02d}'); k=s.L; pu(P.cloth_bag(o,h=.0045,drop=.17*o,hang=True),(0,0,.0),0,1.0)
        if i>=2: idol((0,.0,.035),.0355,0)
        l=bl.light('POINT',(0,-.02,.33-.02*o),0.0+2.6*o,'#ffb648',.05,grp='inner'); l['f']=i
    bl.light('AREA',(-1.6,-1.5,1.6),14,'#7f9cff',.8,(0,0,.2),'moon'); bl.light('AREA',(1.4,1.6,1.3),22,'#ff9a48',.5,(0,0,.25),'lamp'); bl.light('AREA',(.3,-1.4,.9),5,'#ffd9a0',.6,(0,0,.3),'front'); bl.world('#1a2c5a','#22365f',strength=.25,ground='#0a1020')
    s.cam((0,-1.42,.80),(0,0,.235),50)
    import bpy; s._flush(); s.cur=None
    for i in range(BAGN):
        if b and f'b{i:02d}' not in b: continue
        for k,obs in s.layers.items():
            if k[0]=='b':
                for o in obs: o.hide_render=(k!=f'b{i:02d}')
        for l in bpy.data.objects:
            if l.type=='LIGHT' and 'f' in l: l.hide_render=(l['f']!=i)
        s.bake([f'b{i:02d}'],spp=40)
    s.bake(['gr'],spp=40) if not b or 'gr' in b else None
def s1c(b):
    """idol face macro"""
    s=new('s1c',os_=1.22); s.L('idol'); idol((0,0,0),.0355*1.0); s.L('bag'); pu(P.cloth_bag(1.0,h=.004,drop=.17),(0,0,-.035),0,1.0)
    bl.light('AREA',(-.5,-.7,.75),2.2,'#ffd9a0',.25,(0,0,.27),'key'); bl.light('POINT',(.0,-.16,.17),.55,'#ffb040',.03,grp='inner'); bl.light('AREA',(.45,.35,.5),2.6,'#ff9a48',.12,(0,0,.29),'rim'); bl.light('AREA',(-.5,.3,.45),2.2,'#6f8cff',.12,(0,0,.29),'rim2'); bl.world('#2c3c70','#ffd9a8',strength=.35,ground='#5a4030')
    s.cam((.03,-.56,.335),(0,0,.288),62); s.bake(b,spp=64)
if __name__=='__main__':
    n=sys.argv[1]; globals()[n](sys.argv[2].split(',') if len(sys.argv)>2 else None)
