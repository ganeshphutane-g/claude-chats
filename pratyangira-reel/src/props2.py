"""Interiors, table-top story objects, train, construction."""
import numpy as np, geo, body
from sdf import *
from props import *
from props import bx,add,done
FL=lambda P:done(P)
def car2():
    """plain boxy dark sedan"""
    P={}
    def cab(p):
        t=np.clip((p[...,2]-.86)/.52,0,1); q=p.copy(); q[...,0]=p[...,0]/(1-.17*t); q[...,1]=(p[...,1]-.18)/(1-.30*t); return (box(q,(0,0,1.10),(.70,1.05,.30),.08))*.8
    low=lambda p:smax(smin(box(p,(0,0,.60),(.80,2.05,.26),.10),cab(p),.05),-np.minimum(cyl(mx(p),(.78,-1.28,.33),.36,.20,0,rotm(ry=90)),cyl(mx(p),(.78,1.28,.33),.36,.20,0,rotm(ry=90))),.02)
    a,b=mesh(low,(-1.0,-2.3,0),(1.0,2.3,1.6),.02); add(P,'carp',dict(V=a,F=b))
    def gl(p): z=p[...,2]; d=np.maximum(cab(p)-.006,np.abs(z-1.12)-.17); s=np.maximum(np.abs(p[...,0])-.50,-9); si=np.minimum(np.abs(np.abs(p[...,1]-.18)-.46)-.36,9); return np.maximum(d,np.where(np.abs(p[...,0])>.56,si,s))
    a,b=mesh(gl,(-1.0,-1.6,.8),(1.0,1.8,1.6),.015); add(P,'glassd',dict(V=a,F=b))
    for sx in(-1,1):
        for y in(-1.28,1.28): a=np.linspace(0,2*np.pi,40); add(P,'rubber',geo.tube(np.stack([0*a+sx*.70,y+.23*np.cos(a),.32+.23*np.sin(a)],1),.085,12)); add(P,'chrome',geo.xf(geo.lathe([(.01,.0),(.17,.0),(.18,-.03)],24),rotm(ry=90*sx),(sx*.76,y,.32)))
        add(P,'tail',bx((sx*.62,2.045,.70),(.13,.012,.065))); add(P,'chrome',bx((sx*.62,2.04,.70),(.145,.010,.08)))
    add(P,'chrome',bx((0,2.07,.44),(.80,.05,.05))); add(P,'plate',bx((0,2.055,.62),(.23,.008,.055))); return done(P)
def vessel(R=.30,H=.36):
    """hammered copper water vessel, open top. waterline at .80H"""
    return dict(copperv=geo.lathe([(.01,0),(R*.62,0),(R*.86,H*.12),(R*1.02,H*.38),(R*1.0,H*.62),(R*.86,H*.86),(R*.88,H*.93),(R*1.0,H*1.0),(R*1.0,H*1.02),(R*.95,H*1.0),(R*.83,H*.92),(R*.81,H*.85),(R*.95,H*.62),(R*.96,H*.38),(R*.80,H*.14),(.01,H*.04)],140))
def water(r,z,n=160): t=np.linspace(0,2*np.pi,n); u=np.linspace(.001,1,40); X=np.stack([np.outer(u*r,np.cos(t)),np.outer(u*r,np.sin(t)),z+.0*np.outer(u,t)+.0016*np.sin(np.outer(u,0*t+1)*46)],-1); return dict(water=geo.sheet(X))
def scribble(x0,x1,y0,y1,rows,z,seed=0,frag=.7,th=.0008,cols=1,head=False):
    """printed-text texture: clusters of tiny strokes (body) or random loops (headline). Reads as text, says nothing"""
    rs=np.random.RandomState(seed); G=[]; cw=(x1-x0)/cols; rh=(y1-y0)/rows
    for c in range(cols):
        a0=x0+c*cw+.03*cw; a1=x0+(c+1)*cw-.05*cw
        for r in range(rows):
            y=y1-(r+.5)*rh; x=a0; end=a1 if (r%7)!=6 else a0+(a1-a0)*rs.uniform(.3,.8)
            while x<end:
                n=rs.randint(2,8); step=rh*(.62 if head else .30)
                for i in range(n):
                    if x>end: break
                    if head:
                        t=np.linspace(0,rs.uniform(4.2,6.6),16)+rs.uniform(0,6); s=rh*.26; P_=np.stack([x+step*.4+s*.9*np.cos(t),y+s*1.05*np.sin(t),0*t+z],1); G.append(geo.tube(P_,rh*.055,5,.4)); 
                        if rs.rand()<.6: a=rs.uniform(-1,1); G.append(geo.tube([(x+step*.4+s*a,y-s*.2,z),(x+step*.4+s*a*.6,y+s*1.7,z)],rh*.05,5,.4))
                    else:
                        h=rh*rs.uniform(.16,.30); G.append(bx((x,y+rs.uniform(-.06,.06)*rh,z),(step*.22,h,.00012))); 
                        if rs.rand()<.7: G.append(bx((x+step*.4,y+rs.choice([-1,1])*h*.8,z),(step*.45,rh*.045,.00012)))
                    x+=step
                x+=step*1.6
    return geo.join(G)
def sheetp(w,h,c=(0,0),rot=0,z=0,curl=.004,seed=0,n=30):
    U,W=np.meshgrid(np.linspace(-w/2,w/2,n),np.linspace(-h/2,h/2,n),indexing='ij'); zz=z+curl*np.sin(U/w*3+seed)*np.sin(W/h*2.4+seed*2)+curl*2.0*np.clip(np.abs(U/w)*2-.75,0,1)**2; R=rotm(rz=rot); X=np.stack([U,W,zz],-1)@R.T.astype(F)+np.array([c[0],c[1],0]); return geo.sheet(X)
def deed(c=(0,0),rot=0,z=0,seed=0):
    P={}; f=lambda m:geo.xf(m,rotm(rz=rot),(c[0],c[1],0)); add(P,'paper',sheetp(.215,.33,c,rot,z,.002,seed)); add(P,'ink',f(scribble(-.09,.09,-.135,.045,22,z+.0052,seed)))
    a=np.linspace(0,2*np.pi,80); [add(P,'stampg',f(geo.tube(np.stack([r*np.cos(a),.105+r*.9*np.sin(a),0*a+z+.0052],1),.0011,5))) for r in(.034,.029,.015)]; add(P,'stampg',f(geo.join([bx((x,.105,z+.005),(.0012,.032,.0003)) for x in(-.095,.095)]+[bx((0,y,z+.005),(.095,.0012,.0003)) for y in(.150,.060)]))); t=np.linspace(0,1,60); add(P,'inkb',f(geo.tube(np.stack([.02+.06*t,-.150+.006*np.sin(t*24)*(1-t)+.004*np.sin(t*9),0*t+z+.0053],1),.0008,5))); return done(P)
def pen(): return dict(blackg=geo.lathe([(.001,0),(.004,.004),(.0055,.03),(.006,.08),(.0062,.081),(.0066,.09),(.0066,.135),(.004,.142),(.001,.143)],24),gold=geo.lathe([(.0002,-.022),(.0018,-.012),(.0032,0),(.0062,.0805),(.0066,.0815),(.0066,.0835),(.0062,.0845)],24))
def cowrie(s=.012,up=True):
    f=lambda p:smax(smax(ell(p,(0,0,.42),(.62,1.0,.55)),-(p[...,2]+0),.10),-chain(p,[(.05,-.95,.0),(.02,0,-.05),(.05,.95,0)],[.10,.075,.10],.05),.05)+.022*np.maximum(np.sin(p[...,1]*34),0)*np.exp(-(p[...,0]/.22)**2)*(p[...,2]<.12); a,b=mesh(f,(-.8,-1.2,-.3),(.8,1.2,1.2),.035); m=dict(V=a,F=b); return geo.xf(m,rotm(ry=180) if up else None,(0,0,.97*s if up else 0),s)
def calendar(w=.32,h=.46):
    """picture calendar: abstract lamp picture, ticks for dates"""
    P={}; add(P,'paper',bx((0,0,0),(w/2,.004,h/2))); add(P,'red',bx((0,-.002,h/2-.012),(w/2+.004,.006,.014))); add(P,'cbg',bx((0,-.005,h*.22),(w*.42,.001,h*.20))); add(P,'goldp',geo.xf(geo.lathe([(.05,0),(.05,.01),(.012,.02),(.01,.07),(.045,.09),(.048,.10),(.01,.10)],24),None,(0,-.006,h*.10),1.0)); add(P,'marigold',geo.balls([(0,-.012,h*.10+.125)],.014,2,(.8,.3,1.7)))
    for i in range(7):
        for j in range(5): add(P,'red' if i==0 else 'ink',bx((-w*.36+i*w*.12,-.0055,-h*.08-j*h*.075),(.0055,.0006,.0050)))
    add(P,'ink',geo.tube([(-w*.3,0,h/2),(0,0,h/2+.05),(w*.3,0,h/2)],.0015,5)); return done(P)
def newspaper(flip=0.0):
    """broadsheet on a table (lies in xy). picture panel gets the goddess plate. flip 0..1 rolls the upper sheet over"""
    P={}; W,H_=.36,.52; add(P,'news',sheetp(W*2,H_,(0,0),0,.001,.0015,1,60)); add(P,'inkn',scribble(.02,W-.01,-.24,.06,44,.0046,5,cols=3,th=.0011)); add(P,'inkn',scribble(-W+.01,-.02,-.24,.24,64,.0046,6,cols=4,th=.0011))
    add(P,'inkh',scribble(.02,W-.01,.195,.245,2,.0046,8,head=True)); 
    U,W2=np.meshgrid(np.linspace(0,1,40),np.linspace(0,1,40),indexing='ij'); m=geo.sheet(np.stack([.05+U*.26,.072+W2*.118,0*U+.0052],-1)); 
    return P,m
def coach(L=20.0,people=True):
    """Indian Railways style blue coach, side faces -Y"""
    P={}; f=lambda p:smax(box(p,(0,0,2.55),(L/2,1.45,1.40),.30),-(p[...,2]-1.2),.02); W=[]
    n=9; xs=(np.arange(n)-(n-1)/2)*(L-4.2)/(n-1)
    def g(p):
        d=f(p); q=np.min(np.stack([np.maximum(np.abs(p[...,0]-x)-.62,np.abs(p[...,2]-2.62)-.40) for x in xs]),0); dr=np.minimum(np.abs(p[...,0]-L/2+1.0),np.abs(p[...,0]+L/2-1.0)); dr=np.maximum(dr-.42,np.abs(p[...,2]-2.25)-1.0); return np.maximum(np.maximum(d,-(f(p)+.10)),-np.maximum(np.minimum(q,dr)-.03,p[...,1]+1.0))
    a,b=mesh(g,(-L/2-.2,-1.6,1.0),(L/2+.2,1.6,4.1),.045); z=a[:,2]; add(P,'coach',dict(V=a,F=b,col=np.stack([((z>2.02)&(z<2.12)|(z>3.10)&(z<3.20)).astype(F),0*z,0*z],1)))
    for x in xs:
        for k in range(5): add(P,'iron2',bx((x,-1.43,2.28+.15*k),(.62,.012,.010)))
        add(P,'steel',geo.join([bx((x,-1.46,2.17),(.70,.03,.03)),bx((x,-1.46,3.06),(.70,.03,.03))])); 
    add(P,'lampw',bx((0,1.0,3.62),(L/2-.8,.10,.03))); add(P,'coachin',bx((0,1.30,2.5),(L/2-.1,.03,1.3))); add(P,'dark',bx((0,0,.95),(L/2-.3,1.1,.22)))
    for s in(-1,1):
        for x in(-.9,.9): y=-1.05; add(P,'iron2',geo.xf(geo.lathe([(.01,-.05),(.40,-.05),(.44,-.07),(.44,.04),(.01,.05)],32),rotm(rx=90),(s*(L/2-3)+x*1.0,y,.55)))
        add(P,'dark',bx((s*(L/2-3),-1.12,.62),(1.5,.06,.16)))
    for x in np.arange(-L/2+1,L/2,1.6): add(P,'steel',geo.lathe([(.18,3.93),(.18,4.05),(.24,4.08),(.02,4.12)],16)|{}) if False else None
    return done(P)
def bogie():
    """two-axle truck, near side visible: wheels stand on a rail whose head is at z .17"""
    P={}; r=.46; z=.17+r
    for x in(-.95,.95):
        for y in(-.85,.85): add(P,'iron2',geo.xf(geo.lathe([(.01,-.07),(.10,-.07),(.12,-.03),(.34,-.02),(.37,-.055),(r,-.055),(r,.03),(r+.03,.04),(r+.03,.06),(.01,.06)],48),rotm(rx=90),(x,y,z)))
        add(P,'steel',geo.xf(geo.lathe([(r-.055,-.055),(r-.05,-.066),(r-.006,-.066),(r,-.055)],64),rotm(rx=90),(x,-.85,z)))
        add(P,'steel',geo.xf(geo.lathe([(.01,-.10),(.085,-.09),(.10,-.05),(.10,.02),(.01,.02)],24),rotm(rx=90),(x,-.98,z))); add(P,'dark',bx((x,-1.02,z),(.15,.05,.13)))
        for k in range(6): add(P,'steel',geo.xf(geo.lathe([(.055,-.012),(.075,0),(.055,.012)],16),None,(x,-1.05,z+.15+.033*k)))
    add(P,'dark',bx((0,-1.02,z+.02),(1.15,.045,.065))); add(P,'dark',bx((0,-1.02,z+.10),(.42,.05,.10))); add(P,'dark',bx((0,-1.0,z+.40),(1.5,.08,.05)))
    for k in range(6): add(P,'steel',geo.xf(geo.lathe([(.075,-.015),(.10,0),(.075,.015)],16),None,(0,-1.09,z-.02+.045*k)))
    return done(P)
def scaffold(w,h,y,n=6,m=4,seed=0):
    rs=np.random.RandomState(seed); G=[]
    for i in range(n): x=-w/2+w*i/(n-1); G.append(geo.tube([(x+rs.normal(0,.03),y,0),(x+rs.normal(0,.06),y+rs.normal(0,.05),h*rs.uniform(.95,1.12))],.045,8))
    for j in range(1,m+1): z=h*j/(m+.3); G.append(geo.tube([(-w/2-.4,y-.05,z+rs.normal(0,.05)),(w/2+.4,y-.05,z+rs.normal(0,.05))],.038,8))
    for k in range(3): G.append(geo.tube([(-w/2+w*k/3,y-.08,.2),(-w/2+w*(k+1)/3,y-.08,h*.9)],.03,6))
    P=dict(bamboo=geo.join(G)); P['woodl']=geo.join([bx((rs.uniform(-.2,.2)*w,y-.35,h*j/(m+.3)+.08),(w*.30,.30,.025)) for j in range(1,m)]); return P
def arch(w=1.5,h=2.6,d=.10):
    """prabhavali: brass arch behind the deity"""
    P={}; t=np.linspace(-.075*np.pi,1.075*np.pi,90); r=w
    L=np.stack([-r*np.cos(t),0*t,h*.52+h*.48*np.sin(t)],1); add(P,'brass',geo.tube(L,.055,10)); add(P,'brass',geo.tube(L*np.array([.86,1,.92])+np.array([0,-.03,.0]),.028,8)); q=geo.resample(L*np.array([.93,1,.965])+np.array([0,-.02,0]),.105); add(P,'brass',geo.balls(q,.040,2))
    T=geo.resample(L,.17); c=np.array([0,0,h*.5]); 
    for p in T[1:-1]:
        o=geo.norm((p-c)*np.array([1,0,1.])); s=np.array([-o[2],0,o[0]]); add(P,'brass',geo.tube(geo.spline([p,p+o*.10+s*.03,p+o*.21-s*.02],10),np.linspace(.040,.004,10),8,.6))
    for s in(-1,1): add(P,'brass',geo.lathe([(.14,0),(.14,.06),(.09,.10),(.075,.5),(.10,.55),(.08,.60),(.075,h*.36),(.12,h*.39),(.12,h*.42)],32)|{}) if False else add(P,'brass',geo.xf(geo.lathe([(.14,0),(.14,.06),(.09,.10),(.075,.5),(.10,.55),(.08,.60),(.075,h*.30),(.12,h*.34),(.12,h*.38)],32),None,(s*w*.86,0,0)))
    return done(P)
def coconut(c,s=.07): return dict(coir=geo.balls([c],s,3,(1,1,1.2)))
def tulsi(): 
    P={}; add(P,'whitew',bx((0,0,.10),(.34,.34,.10))); add(P,'terra',bx((0,0,.24),(.27,.27,.05))); add(P,'whitew',bx((0,0,.55),(.20,.20,.28))); add(P,'terra',bx((0,0,.86),(.27,.27,.04))); add(P,'leaf',bush((0,0,.95),.30,900,.055,3)); return done(P)
def rooftiles(x0,x1,y0,y1,z0,z1,nx=34,ny=11):
    G=[]; 
    for j in range(ny):
        t0,t1=j/ny,(j+1.25)/ny; 
        for i in range(nx): x=x0+(x1-x0)*(i+.5)/nx; w=(x1-x0)/nx*.52; a=np.linspace(0,np.pi,7); A=np.array([x,y0+(y1-y0)*t0,z0+(z1-z0)*t0+.03]); B=np.array([x,y0+(y1-y0)*t1,z0+(z1-z0)*t1]); L=np.stack([-w*np.cos(a),0*a,w*.55*np.sin(a)],1); G.append(geo.sheet(np.stack([A+L,B+L*.92],0)))
    return geo.join(G)
def skyline(seed=0,n=46,w=90,y=150):
    rs=np.random.RandomState(seed); P={}
    for i in range(n):
        x=-w/2+w*(i+rs.uniform(-.4,.4))/n; h=rs.uniform(5,13)*(1+1.1*np.exp(-((x-8)/14)**2)); bw=rs.uniform(1.0,2.2); yy=y+rs.uniform(-8,8); add(P,'bld',bx((x,yy,h/2),(bw,1.5,h/2)))
        for a in range(int(bw*2.2)):
            for b in range(int(h*1.1)):
                if rs.rand()<.34: add(P,'winlit',bx((x-bw+.3+a*.80,yy-1.52,.8+b*.86),(.16,.01,.20)))
        if rs.rand()<.25: add(P,'bld',bx((x,yy,h+.8),(.05,.05,.9)))
    return done(P)
def coversilk(t=(0,0,0),h=.40,r=.17,seed=0):
    """idol wrapped in red silk with a tie"""
    f=lambda p:(lambda z,an,rr:smax((rr-(r*(1.05-.62*np.clip(z/h,0,1)**2.2)+.030*np.exp(-((z-h*.80)/.03)**2)*-1+.045*np.clip((z-h*.84)/(h*.16),0,1))-(.008+.012*np.clip(z/h,0,1))*np.sin(an*13+3*noise(p*8)+z*8))*.7,np.maximum(-z,z-h-.012*np.sin(an*5)),.015))(p[...,2],np.arctan2(p[...,0],-p[...,1]),np.sqrt(p[...,0]**2+p[...,1]**2)); a,b=mesh(f,(-.3,-.3,-.02),(.3,.3,h+.05),.005); z=((a[:,2]<.035)|(a[:,2]>h*.95)).astype(F); c=np.linspace(0,2*np.pi,40); rr=r*.50
    return {'silkc':dict(V=(a+np.array(t)).astype(F),F=b,col=np.stack([z]*3,1)),'goldthread':geo.xf(geo.tube(np.stack([rr*np.cos(c),rr*np.sin(c),0*c+h*.80],1),.007,8),None,t)}
