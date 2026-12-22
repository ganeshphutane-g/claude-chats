"""Parametric people in metres (z up, facing -Y). Clothing is separate geometry with folds; hair is sculpted in anime clumps."""
import numpy as np, geo, body
from sdf import *
HU=.121   # head unit
NOSE=1.0  # nose projection; profile shots use a shorter one
def base_pose(h=1.70,**kw):
    k=h/1.70; J=dict(pel=(0,0,.95),che=(0,.0,1.28),nek=(0,.02,1.46),hed=(0,-.01,1.615),shR=(-.165,.01,1.395),shL=(.165,.01,1.395),elR=(-.25,.03,1.13),elL=(.25,.03,1.13),wrR=(-.26,-.06,.88),wrL=(.26,-.06,.88),hiR=(-.09,0,.92),hiL=(.09,0,.92),knR=(-.10,-.02,.50),knL=(.10,-.02,.50),anR=(-.10,.03,.08),anL=(.10,.03,.08))
    J={a:np.array(b,float)*k for a,b in J.items()}
    for a,b in kw.items():
        if a in J: J[a]=np.array(b,float)
    return J
def head_core(face=None,old=0.0,fem=0.0):
    """unit head SDF (radius~1), face None = simplified"""
    def f(p):
        q=mx(p); d=ell(q,(0,.12,.22),(.76,.90,.88)); d=smin(d,ell(q,(0,-.28,-.42),(.52-.05*fem,.56,.52)),.30); d=smin(d,ell(q,(0,-.68,-.80),(.17,.16,.13)),.22)
        d=smin(d,ell(q,(.42,-.50,-.18),(.20,.24,.16)),.18)                    # cheekbone
        d=smin(d,cap(q,(0,.15,-.6),(0,.28,-1.7),.42-.07*fem,.46-.08*fem),.14)
        d=smin(d,smax(ell(q,(.80,.10,.0),(.07,.17,.26),rotm(rz=-20)),-ell(q,(.87,.06,.02),(.05,.10,.17),rotm(rz=-20)),.03),.04)   # ear
        N=NOSE; d=smin(d,chain(q,[(0,-.80,.16),(0,-.80-.15*N,-.05),(0,-.80-.28*N,-.24)],[.085,.10,.115],.04),.10); d=smin(d,ell(q,(.10,-.80-.13*N,-.27),(.085,.10,.07)),.05)
        if N<1: d=smin(d,ell(q,(0,-.76,-.34),(.13,.12,.16)),.06)          # philtrum, closes the step under the nose
        d=smax(d,-ell(q,(.055,-.80-.19*N,-.345),(.035,.05,.02)),.02)
        if face is not None:
            o=face
            d=smin(d,chain(q,[(.09,-.80,.30),(.30,-.80,.36),(.54,-.62,.29)],[.05,.07,.045],.05),.09)
            d=smax(d,-ell(q,(.31,-.86,.12),(.19,.13,.115)),.08); E=v(.31,-.655,.12); l=q-E; s=length(l)-.165
            up=.005+.075*o-.9*l[...,0]**2; lo=-.055+1.0*l[...,0]**2; slit=np.maximum(np.maximum(l[...,2]-up,lo-l[...,2]),np.abs(l[...,0])-.145)
            lid=np.abs(s)-.017; lid=smax(lid,-slit,.012) if o>0 else smax(s-.017,-(np.abs(l[...,2]-lo-.01)-.010),.012); d=smin(d,np.maximum(lid,l[...,1]-.05),.035)
            d=smax(d,-np.maximum(np.abs(length(q-v(.31,-.69,.12))-.235)-.008,-(q[...,2]-.20)),.03)       # lid crease
            lp=smin(ell(q,(.0,-.845,-.50),(.20,.09,.045)),ell(q,(0,-.835,-.60),(.17,.09,.055)),.02); d=smin(d,lp,.05); d=smax(d,-chain(q,[(0,-.945,-.545),(.12,-.915,-.55),(.24,-.82,-.54)],[.012,.012,.008]),.02)
            if old: 
                d=smax(d,-chain(q,[(.17,-.92,-.24),(.30,-.80,-.42),(.33,-.70,-.60)],[.012,.022,.010]),.07)
                for z in(.52,.64,.75): d=smax(d,-chain(q,[(0,-.86+.35*(z-.52),z),(.38,-.66+.25*(z-.52),z+.02)],[.013,.006]),.05)
                for a in(-.10,.0,.10): d=smax(d,-cap(q,(.50,-.62,.12+a*.3),(.66,-.47,.12+a*1.4),.010,.004),.03)
        return d
    return f
def clump(P,w,flat=.45,g=5): 
    n=len(P); t=np.linspace(0,1,n); return geo.tube(P,w*np.clip(np.sin(np.pi*(t*.80+.18)),0,1)**.7*(1-t**3)**.6+.004,16,flat,groove=g,gd=.09)
def hair(style,seed=0):
    rs=np.random.RandomState(seed); G=[]; O=[]
    def cap_(z0=-.05,off=.05,front=.55):
        f=lambda p:smax(ell(p,(0,.14,.24),(.80+off,.95+off,.92+off))-.012*np.sin(np.arctan2(p[...,0],p[...,1])*40+4*noise(p*2)),np.maximum(-(p[...,2]-(z0+np.clip(-p[...,1],0,1)*front*1.1)),-(p[...,1]+.62)*.8),.05); a,b=mesh(f,(-1.1,-1.1,-.9),(1.1,1.3,1.4),.02); return dict(V=a,F=b)
    if style=='short':          # young man, layered anime clumps from crown
        G.append(cap_(-.02,.03,1.0)); cr=np.array([.05,.25,1.12])
        for ring,(n,el0,el1,L) in enumerate(((34,.35,1.62,1.0),(26,.2,1.4,.9),(16,.1,1.0,.8))):
            for i in range(n):
                a=(i+rs.uniform(-.3,.3))/n*2*np.pi; e1=el1*(1 if np.cos(a)<.2 else .72); t=np.linspace(0,1,16); e=el0+(e1-el0)*t*L; R=1.06+.05*ring+.09*np.sin(t*np.pi)+.10*t**2*(1 if ring else .5); aa=a+.35*t*np.sin(a*2+1)+rs.uniform(-.1,.1)*t
                P=np.stack([.80*R*np.sin(e)*np.sin(aa),.14-.94*R*np.sin(e)*np.cos(aa),.24+.92*R*np.cos(e)],1); G.append(clump(P,rs.uniform(.13,.19)))
        for ring,(n,z0,z1,w) in enumerate(((17,.55,-.62,.10),(15,.80,-.30,.12),(13,.95,.05,.13))):   # tapered nape and sideburn layers
            for i in range(n):
                a=np.pi*(.42+1.16*(i+rs.uniform(-.3,.3))/(n-1)); t=np.linspace(0,1,16); z=z0+(z1*(1-.35*abs(np.sin(a)))-z0)*t; k=np.sqrt(np.clip(1-((z-.22)/.92)**2,.05,1)); tp=1.0-.16*np.clip((-z-.05)/.6,0,1); R=1.045+.035*ring+.02*np.sin(t*np.pi)
                G.append(clump(np.stack([.77*R*k*tp*np.sin(a+.10*t*np.sin(i*3)),.14-.92*R*k*tp*np.cos(a+.10*t*np.sin(i*3)),z],1),w*rs.uniform(.85,1.15)))
    if style in('bun','bunwhite'):   # combed back, soft centre parting, low bun
        Cn=np.array([0,.12,.22]); Rx=np.array([.76,.90,.88]); th=lambda P,w,g=3,nu=10: geo.tube(P,w*np.clip(np.sin(np.pi*(np.linspace(0,1,len(P))*.86+.10)),0,1)**.55+.002,nu,.55,groove=g,gd=.13)
        HL=lambda a: np.interp(np.abs(a),[0,.25,.55,.90,1.25,1.52,1.80,2.3,np.pi],[.74,.79,.93,1.14,1.36,1.46,1.98,2.20,2.25]); un=lambda a,e: np.stack([np.sin(e)*np.sin(a),-np.sin(e)*np.cos(a),np.cos(e)],-1)
        def f(p):
            q=(p-Cn.astype(F))/Rx.astype(F); r=np.sqrt((q**2).sum(-1))+1e-6; an=np.arctan2(q[...,0],-q[...,1]); e=np.arccos(np.clip(q[...,2]/r,-1,1)); return smax((r-1.035)*.80,(e-HL(an).astype(F)-.03)*.7,.02)
        A_,B_=mesh(f,(-1.0,-1.0,-.9),(1.0,1.2,1.3),.016); G.append(dict(V=A_,F=B_)); eb=un(np.pi,1.62)
        for lay,(n,w,k1) in enumerate(((130,.055,1.055),(110,.042,1.080),(60,.028,1.095))):
            for i in range(n):
                a0=((i+rs.uniform(-.4,.4)+.5)/n*2-1)*2.75; sg=np.sign(a0) or 1; s0=un(a0,HL(a0)+.03-.10*lay*rs.uniform(.2,1)); m=s0+eb*.55+np.array([sg*(.95*np.exp(-(a0/.8)**2)+.12),0,.42*np.exp(-(a0/1.2)**2)]); m/=np.linalg.norm(m); e1=eb+np.array([.22*np.sin(a0),0,.20*np.cos(a0)]); P=geo.spline([s0,m,e1/np.linalg.norm(e1)],22); P=P/np.linalg.norm(P,axis=1,keepdims=True); t=np.linspace(0,1,22)[:,None]; G.append(th(Cn+P*Rx*(1.0+(k1-1)*np.clip(t*6,0,1)+.022*np.sin(t*np.pi)+rs.uniform(-.008,.008)),w*rs.uniform(.8,1.2)))
        G.append(geo.balls([(0,1.12,-.05)],.255,3,(1,.95,1)))      # coiled bun: strands wind up to a closed centre
        for i in range(34): a=i/34*2*np.pi; t=np.linspace(0,1,30); r=.285*(1-t*.97); h_=a+t*rs.uniform(2.3,2.9); G.append(th(np.stack([r*np.cos(h_),1.10+.275*np.sqrt(np.clip(1-(r/.30)**2,0,1)),-.05+r*np.sin(h_)],1),.062))
        if style=='bun':        # jasmine garland
            for k in range(3):
                a=np.linspace(0,2*np.pi,30,endpoint=False)+k*.1; c=np.stack([(.34+.06*k)*np.cos(a),1.10+.05*k+0*a+rs.uniform(-.02,.02,30),-.05+(.34+.06*k)*np.sin(a)],1); O.append(geo.balls(c,.055,1))
            for s in(-.1,.1):
                P=geo.spline([(s,1.36,-.35),(s*1.4,1.30,-.9),(s*1.8,1.22,-1.45)],20); q=geo.resample(P,.06); O.append(geo.balls(q+rs.uniform(-.04,.04,q.shape),.055,1))
    if style=='sage':           # fine white hair combed back to a topknot, long locks over the shoulders
        SK=lambda a,e,k=1.0: np.stack([.76*k*np.sin(e)*np.sin(a),.12-.90*k*np.sin(e)*np.cos(a),.22+.88*k*np.cos(e)],-1)
        HL=lambda a: np.interp(np.abs(a),[0,.30,.62,.95,1.30,1.55,1.80,np.pi],[.80,.77,.74,.98,1.30,1.42,1.95,2.15])      # hairline, receding at the temples
        th=lambda P,w,g=3,nu=10: geo.tube(P,w*np.clip(np.sin(np.pi*(np.linspace(0,1,len(P))*.86+.10)),0,1)**.55*np.sqrt(1-np.linspace(0,1,len(P))**5*.97)+.002,nu,.55,groove=g,gd=.13)
        def f(p):
            q=(p-np.array([0,.12,.22],F))/np.array([.76,.90,.88],F); r=np.sqrt((q**2).sum(-1))+1e-6; an=np.arctan2(q[...,0],-q[...,1]); e=np.arccos(np.clip(q[...,2]/r,-1,1)); return smax((r-1.028)*.80,(e-HL(an).astype(F)-.035)*.7,.02)
        A_,B_=mesh(f,(-1.0,-1.0,-.9),(1.0,1.2,1.3),.016); G.append(dict(V=A_,F=B_)); kt=np.array([0,.46,1.06])
        for lay,(n,w,k1) in enumerate(((118,.052,1.045),(96,.040,1.068),(60,.026,1.085))):
            for i in range(n):
                a0=((i+rs.uniform(-.4,.4)+.5)/n*2-1)*2.0; e0=HL(a0)+.03-.10*lay*rs.uniform(.2,1); p0=SK(a0,e0,1.0); t=np.linspace(0,1,20)[:,None]; P=p0*(1-t)+(kt+np.array([.10*np.sin(a0),-.10*np.cos(a0),0]))*t; q=P-np.array([0,.12,.22]); r=np.sqrt(((q/np.array([.76,.90,.88]))**2).sum(-1,keepdims=True)); P=q/r*(1.0+(k1-1.0)*np.clip(t*7,0,1)+.018*np.sin(t*np.pi)+rs.uniform(-.008,.008))+np.array([0,.12,.22]); G.append(th(P,w*rs.uniform(.8,1.2)))
        for i in range(84):         # locks: behind the ears, some fall forward over the shawl
            sg=1 if i%2 else -1; v=rs.uniform(0,1); fw=v<.40; a0=sg*(1.72+.35*v if fw else 1.95+1.15*v); e0=1.05+.75*rs.uniform(0,1); s0=SK(a0,e0,1.02); j_=rs.normal(0,.045,3)
            if fw: d=v/.40; P=[s0,[sg*(.80+.05*d),.34-.10*d,-.15],[sg*(.74+.10*d),.22-.16*d,-.80],[sg*(.80+.16*d),-.28-.10*d,-1.36],[sg*(.76+.22*d),-.92-.06*d,-2.0],[sg*(.62+.30*d)+j_[0],-1.20-.03*d,-2.45-.95*rs.uniform(0,1)**1.3]]
            else: P=[s0,SK(a0,2.0,1.12),[.78*np.sin(a0),.45-.35*np.cos(a0),-.95],[.98*np.sin(a0),.62-.42*np.cos(a0),-1.7],[1.0*np.sin(a0)+j_[0],.70-.45*np.cos(a0),-2.6]]
            P=geo.spline([np.asarray(p,float)+j_*(k>0) for k,p in enumerate(P)],30); t=np.linspace(0,1,30); P[:,0]+=.030*np.sin(t*9+i)*t; P[:,1]+=.022*np.cos(t*8+2*i)*t; G.append(th(P,rs.uniform(.050,.085),4,12))
        for i in range(20): a=i/20*2*np.pi+rs.uniform(-.1,.1); t=np.linspace(0,1,26); h_=a+t*rs.uniform(2.2,3.2); rr=.225+.02*rs.normal(); G.append(th(np.stack([rr*np.cos(h_)*(1-t*.62),.46+rr*np.sin(h_)*(1-t*.62),1.06+.34*np.sin(t*np.pi*.62)+.012*(i%3)],1),.066))
        t=np.linspace(0,2*np.pi,40); [G.append(geo.tube(np.stack([.215*np.cos(t),.46+.215*np.sin(t),1.085+.035*k+0*t],1),.030,8)) for k in range(2)]
        # beard: dense base, then fine strands; jaw and sideburns joined
        for i in range(26):
            x=(i-12.5)/12.5; l_=i%2; G.append(th(geo.spline([(x*.48,-.68+.45*abs(x)**1.5-.02*l_,-.64+.44*abs(x)**2),(x*.50,-.82+.4*abs(x)**1.5,-1.0),(x*.42,-.80+.3*abs(x),-1.7+.25*abs(x)),(x*.24,-.76,-2.25+.6*abs(x))],20),.115,5,14))
        for i in range(110):
            x=rs.uniform(-1,1); d=rs.uniform(0,.07); z0=-.60+.50*abs(x)**2-.10*rs.uniform(0,1); G.append(th(geo.spline([(x*.47,-.71+.44*abs(x)**1.5,z0),(x*.52,-.87+.40*abs(x)**1.5-d,-1.0),(x*.44+.05*np.sin(i*1.7),-.88+.3*abs(x)-d,-1.70+.3*abs(x)),(x*.22+.09*np.sin(i*2.3),-.80-d*.5,-2.05-.42*rs.uniform(0,1)+.75*abs(x))],22),rs.uniform(.026,.048),2,8))
        for sg in(-1,1):
            for i in range(26): u=rs.uniform(0,1); G.append(th(geo.spline([(sg*(.735-.05*u),-.06-.24*u,.06-.10*u),(sg*(.66-.04*u),-.20-.24*u,-.30),(sg*(.55-.03*u),-.36-.22*u,-.72),(sg*(.46-.06*u),-.52-.16*u,-1.22-.3*u)],16),rs.uniform(.040,.060),2,8))
            for i in range(26): u=rs.uniform(0,1); G.append(th(geo.spline([(sg*(.02+.05*u),-1.00+.01*u,-.375-.05*u),(sg*(.18+.02*u),-.985,-.43-.07*u),(sg*(.36+.04*u),-.83,-.60-.09*u),(sg*(.45+.05*u),-.735,-.86-.14*u)],16),rs.uniform(.022,.036),0,7))
            for i in range(44):     # brows, hair by hair
                u=np.clip((i+rs.uniform(-.4,.4))/43,0,1); x=.11+.46*u; z=.325+.115*np.sin(u*2.35)-.05*u+rs.uniform(-.022,.022); y=-.900+.27*u**1.8; L=.085+.05*u; G.append(th(geo.spline([(sg*x,y,z),(sg*(x+L*.55),y-.030+.05*u,z+.030-.035*u),(sg*(x+L),y-.008+.11*u,z+.022-.085*u)],7),rs.uniform(.009,.014),0,6))
    if style=='old':  # beard + moustache
        L=1.0 if style=='sage' else .55
        for i in range(26):
            x=(i-12.5)/12.5; lay=i%2; P=geo.spline([(x*.50,-.70+.45*abs(x)**1.5-.04*lay,-.62+.42*abs(x)**2),(x*.50,-.86+.4*abs(x)**1.5,-1.0-.1*lay),(x*.40+.05*np.sin(i),-.82+.3*abs(x),-1.0-L*(.95-.35*abs(x))),(x*.22+.08*np.sin(i*2.),-.74,-1.0-L*(1.45-.6*abs(x))*(1+.1*np.sin(i*3)))],22); G.append(clump(P,.125))
        for s in(-1,1):
            for k in range(3): G.append(clump(geo.spline([(s*.03,-.99,-.40-.02*k),(s*.20,-.97,-.45-.03*k),(s*(.38+.03*k),-.78,-.62-.05*k),(s*(.44+.03*k),-.72,-.88-.08*k)],16),.065))
            for k in range(5): t0=.10+.09*k; G.append(clump(np.array(geo.spline([(s*t0,-.86-.02*(1-abs(k-2)/2),.32+.05*np.sin(k*.8)),(s*(t0+.10),-.84+.05*k*.5,.37+.03*np.sin(k*.8)),(s*(t0+.2),-.76+.06*k*.5,.33)],10)),.035,.6,0))
    if style=='old':
        G.append(cap_(-.30,.02,1.40))
        for i in range(26): a=np.pi*(.35+1.3*i/25); t=np.linspace(0,1,12); P=np.stack([.82*np.sin(a)*(1+.05*t),.14-.95*np.cos(a)*(1+.05*t),.45-.75*t],1); G.append(clump(P,.13))
    return geo.join(G),(geo.join(O) if O else None)
def eyeballs(iris='#3a1c0a'):
    b=[];i=[];g=[]
    for s in(-1,1):
        c=np.array([s*.31,-.655,.12]); b.append(geo.balls([c],.155,3)); i.append(geo.balls([c+[0,-.10,-.01]],.068,3,(1,.95,1))); g.append(geo.balls([c+[-.02,-.160,.025]],.012,1))
    return dict(white=geo.join(b),iris=geo.join(i),glint=geo.join(g))
def fold(p,axis=2,f=28,a=.006,n=5): u=p[...,0]*(1 if axis!=0 else 0)+p[...,1]*(.8 if axis!=1 else 0)+p[...,2]*(.25 if axis==2 else 1); return a*np.sin(u*f+n*noise(p*4)+3)*np.clip(.5+1.2*noise(p*3+5),0,1.4)
def person(J,outfit='shirt',hairs='short',face=None,old=0,fem=0,headR=None,handR='relax',handL='relax',hzR=None,hzL=None,pR=(1,0,0),pL=(-1,0,0),h=.0085,seed=0,bag=False,sit=False,feet=True,beard=False,stout=1.0,skirt_to=.06,shawl=True):
    """returns dict of meshes keyed by role: skin hair flower cloth1(top) cloth2(bottom) trim ..."""
    P={}; put=lambda k,m:P.setdefault(k,[]).append(m); st=stout; j=J; R=np.eye(3) if headR is None else rotm(*headR)
    hm=lambda m:geo.xf(m,R,j['hed'],HU*(1-.04*fem))
    a,b=mesh(head_core(face,old,fem),(-1.0,-1.35,-1.5),(1.0,1.2,1.2),.022 if face is None else .013); put('skin',hm(dict(V=a,F=b)))
    if face: [put('e_'+k,hm(m)) for k,m in eyeballs().items()]
    H,O=hair(hairs,seed); put('hair',hm(H)); 
    if O is not None: put('flower',hm(O))
    if hairs=='sage':           # sandal paste line and kumkum
        t=np.linspace(-1,1,30); ex=.76*1.06; yy=lambda x,z:.12-.90*1.06*np.sqrt(np.clip(1-(x/ex)**2-((z-.22)/(.88*1.06))**2,0,1)); x=t*.20; put('sandal',hm(geo.sheet(np.stack([np.stack([x,yy(x,.60+w)-.004*(1-(w/.034)**2),.60+w*(1-.5*np.abs(t)**4)],1) for w in np.linspace(-.034,.034,7)],1)))); put('kum',hm(geo.balls([(0,yy(0,.515),.515)],.036,3,(1,.45,1))))
    # neck bridge + arms
    def lim(side):
        s,e,w=j['sh'+side],j['el'+side],j['wr'+side]; m=e+(w-e)*.3; k=.92-.14*fem
        z=(w-e) if (hzR if side=='R' else hzL) is None else np.array(hzR if side=='R' else hzL,float); return s,e,w,m,k,z
    for side in 'RL':
        s,e,w,m,k,z=lim(side); ps=handR if side=='R' else handL; pal=pR if side=='R' else pL
        mm,Hf=body.arm(s,e,w,z,pal,ps,side=='L',r=(.046*k,.036*k,.0335*k,.0235*k),hs=.186*(1-.06*fem),h=.0055,thin=.95) if ps else (None,None); P.setdefault('_hand'+side,Hf)
        if mm: put('skin',mm)
        if fem and ps: put('gold',__import__('gold').bangle(w+(e-w)*.10,e-w,.034,.0035,5,2.4)) 
    che,pel,nek=j['che'],j['pel'],j['nek']; up=geo.norm(che-pel)
    def tors(p,o=0.0):
        d=chain(p,[pel,pel+(che-pel)*.5,che],[.125*st,.118*st*(1-.12*fem),.132*st],.05); d=smin(d,ell(p,che+np.array([0,0,.02]),(.170*st,.110*st,.15)),.06)
        d=smin(d,chain(p,[j['shR'],che+np.array([0,.01,.135]),j['shL']],[.047,.070,.047],.03),.05); d=smin(d,cap(p,nek-np.array([0,0,.06]),nek,.062,.05),.04)
        if fem: d=smin(d,ell(p,che+np.array([.075,-.085,.0]),(.075,.06,.07)),.04); d=smin(d,ell(p,che+np.array([-.075,-.085,.0]),(.075,.06,.07)),.04)
        return d-o
    LO=np.min([j[k] for k in j],0)-.30; HI=np.max([j[k] for k in j],0)+.30
    def tl(p,side,o,upto=.62,k=1.0):
        s,e=j['sh'+side],j['el'+side]; return cap(p,s,s+(e-s)*upto,.053*k+o,.055*k+o)
    legs=lambda p,o=0:np.minimum(chain(p,[j['hiR'],j['knR'],j['anR']],[.086*st+o,.066+o,.050+o],.03),chain(p,[j['hiL'],j['knL'],j['anL']],[.086*st+o,.066+o,.050+o],.03))
    if outfit in('shirt','shirtdhoti','kurta'):
        def f(p):
            d=smin(tors(p,.016),np.minimum(tl(p,'R',.012),tl(p,'L',.012)),.03); low=pel+up*(-.10 if outfit!='kurta' else -.32); ps=(p-low.astype(F))@up.astype(F); d=smin(d,ell(p,pel+up*-.05,(.212*st,.158*st,.17)),.07)
            for S in 'RL':                                      # cut sleeve end clean
                s,e=j['sh'+S],j['el'+S]
            d=d-fold(p,2,60,.0045)-fold(p,0,38,.0040,7); return smax(smax(d,-ps,.012),-(ell(p,nek+np.array([0,-.01,.03]),(.066,.070,.055))),.01)
        a,b=mesh(f,LO,HI,h); put('cloth1',dict(V=a,F=b)); t=np.linspace(0,2*np.pi,40); put('cloth1',geo.tube(np.stack([nek[0]+.070*np.sin(t),nek[1]-.004-.074*np.cos(t),nek[2]-.030+.020*np.cos(t)*-1],1),.0135,8,.8))
    if outfit=='shirt':
        f=lambda p:smin(legs(p,.012),ell(p,pel+np.array([0,.01,-.04]),(.145*st,.122*st,.13)),.05)-fold(p,2,36,.0045)-fold(p,0,55,.004); a,b=mesh(f,LO,HI,h); put('cloth2',dict(V=a,F=b))
    if outfit in('shirtdhoti','dhoti','saree','sage'):
        zt=pel[2]+.06; zb=skirt_to; fr=(.17 if outfit!='saree' else .20)*st
        if not sit:
            c0=(j['hiR']+j['hiL'])/2; c1=(j['anR']+j['anL'])/2; wx=abs(j['anR'][0]-j['anL'][0])/2+.09; wy=abs(j['anR'][1]-j['anL'][1])/2+.10
            def f(p):
                t=np.clip((zt-p[...,2])/(zt-zb),0,1); cx=c0[0]+(c1[0]-c0[0])*t; cy=c0[1]+(c1[1]-c0[1])*t; rx=(.150+(max(wx,fr)-.150)*t)*1.0; ry=(.128+(max(wy,fr*.85)-.128)*t); x,y=p[...,0]-cx,p[...,1]-cy; an=np.arctan2(x,-y); rr=np.sqrt((x/rx)**2+(y/ry)**2); amp=(.004+.020*t)
                d=(rr-1)*np.minimum(rx,ry)-amp*np.sin(an*(15 if outfit=='saree' else 11)+2.2*noise(np.stack([an*1.2,t*1.5,0*t+seed],-1))+t*1.2)-.006*np.sin(an*31+5*t); d=smin(d,tors(p,.012),.03) if False else d
                return smax(d*.8,np.maximum(p[...,2]-zt,zb-p[...,2]),.02)
        else: f=lambda p:smin(smin(chain(p,[j['hiR'],j['knR'],j['anR']],[.115*st,.098,.075],.05),chain(p,[j['hiL'],j['knL'],j['anL']],[.115*st,.098,.075],.05),.05),ell(p,pel,(.17*st,.14*st,.13)),.07)-.016*np.sin(np.arctan2(p[...,2]-pel[2]+.1,np.abs(p[...,0])-.05)*16+3*noise(p*5)+np.abs(p[...,0])*30)*np.clip(np.abs(p[...,0])*6,0,1)-fold(p,2,50,.006,4)
        a,b=mesh(f,LO-.1,HI+.1,h*1.15); t=np.clip((zt-a[:,2])/(zt-zb),0,1); z=((t>.90)&(t<.975)|((t>.86)&(t<.875))).astype(F) if not sit else 0*t.astype(F); bt=(((np.abs(((a[:,2]*9)%1)-.5)*2)**2+(np.abs(((np.arctan2(a[:,0],-a[:,1])*3.2+.5*np.floor(a[:,2]*9))%1)-.5)*2)**2)<.10)
        if outfit=='saree': z=np.maximum(z,bt.astype(F))
        put('cloth2',dict(V=a,F=b,col=np.stack([z]*3,1)))
    if outfit in('saree',):
        a,b=mesh(lambda p:np.maximum(tors(p,0),np.abs(p[...,2]-pel[2]-.10)-.14),LO,HI,h); put('skin',dict(V=a,F=b))
        f=lambda p:smax(smin(tors(p,.010),np.minimum(tl(p,'R',.006,.62,.85),tl(p,'L',.006,.62,.85)),.02),np.maximum(-((p-(pel+up*.17).astype(F))@up.astype(F)),-(ell(p,nek+np.array([0,.03,.01]),(.085,.095,.085)))),.01); a,b=mesh(f,LO,HI,h); put('cloth3',dict(V=a,F=b,col=np.zeros((len(a),3),F)))
        def pal(p):       # drape from right hip to left shoulder, falls behind
            q=p-che.astype(F); u=q[...,0]*.78-(q[...,2]+.02)*.62*np.where(q[...,1]<0.02,1,1)*-1*-1; d=tors(p,.022)-.008*np.sin(u*110+4*noise(p*5)); band=np.maximum(u-.075,-.155-u); return smax(d,np.maximum(band,-(p[...,2]-(pel[2]+.02))),.012)
        a,b=mesh(pal,LO,HI,h*.9); q=a-che; u=q[:,0]*.78-(q[:,2]+.02)*.62; z=((u>.045)&(u<.068)|(u<-.135)).astype(F); put('cloth2',dict(V=a,F=b,col=np.stack([z]*3,1)))
        sh=j['shL']; U,W=np.meshgrid(np.linspace(-1,1,90),np.linspace(0,1,60),indexing='ij'); wd=.075+.045*W; zz=sh[2]+.055-(sh[2]-.33)*W**1.05; yb=sh[1]+.02+.105*np.sin(np.clip(W*4,0,1)*np.pi/2)+.055*W+.012*np.sin(U*13+W*2)*(.4+W); X=np.stack([sh[0]-.075+U*wd-.05*W,yb,zz+.012*np.cos(U*1.5)],-1); m=geo.sheet(X); z=((W>.88)&(W<.985)|(W>.83)&(W<.85)|(np.abs(U)>.93)|((((U*2.5+5)%1-.5)**2+((W*8)%1-.5)**2)<.03)).astype(F); m['col']=np.stack([z.ravel()]*3,1); put('cloth2',m)
    if outfit in('dhoti','sage'):
        a,b=mesh(lambda p:tors(p,0),LO,HI,h); put('skin',dict(V=a,F=b))
        if shawl:
            f=lambda p:smax(tors(p,.020)-(.008*np.sin(p[...,0]*70+p[...,2]*18+4*noise(p*4)) if outfit!='sage' else .0085*np.sin(p[...,0]*46+p[...,2]*26+5*noise(p*3.2))+.0038*np.sin(p[...,0]*104-p[...,2]*20+4*noise(p*6))),np.maximum(np.maximum(-(p[...,2]-(pel[2]+.03)),(np.abs(p[...,0]-che[0])-(.185 if outfit!='sage' else .222))),-(ell(p,nek+np.array([0,-.09,.0]),(.075,.16,.17)))),.012); a,b=mesh(f,LO,HI,h*.9); z=0*a[:,2]; put('cloth1',dict(V=a,F=b,col=np.stack([z]*3,1)))
            for s in(-1,1):
                U,W=np.meshgrid(np.linspace(-1,1,60),np.linspace(0,1,40),indexing='ij'); X=np.stack([che[0]+s*(.095+.01*W)+U*.055+.01*np.sin(W*4),che[1]-.115*st-.02*np.sin(W*3)-.008*np.sin(U*14),che[2]+.12-.62*W*(.75 if s<0 else 1)+0*U],-1); m=geo.sheet(X); z=((W>.90)&(W<.97)).astype(F); m['col']=np.stack([z.ravel()]*3,1); 
                if not sit: put('cloth1',m)
    if feet and not sit:
        for S,s in(('R',-1),('L',1)):
            an=j['an'+S]; f=lambda p:smin(cap(p,an,an+np.array([s*.015,-.02,-.035]),.040,.042),chain(p,[an+np.array([0,.03,-.045]),an+np.array([s*.01,-.10,-.052]),an+np.array([s*.015,-.17,-.058])],[.036,.038,.026],.03),.03); a,b=mesh(f,an-.26,an+.12,.006); put('skin' if outfit!='shirt' else 'shoe',dict(V=a,F=b)); put('shoe',geo.box(an+np.array([s*.01,-.07,-.088]),(.045,.135,.010)))
    if bag:                                                      # backpack
        c=che+np.array([0,.205,-.03]); f=lambda p:smin(box(p,c,(.135,.075,.20),.05),box(p,c+np.array([0,.085,-.06]),(.105,.030,.11),.03),.015)-fold(p,2,30,.003); a,b=mesh(f,c-.32,c+.32,.006); put('bag',dict(V=a,F=b))
        for s in(-1,1): put('bag',geo.tube(geo.spline([c+[s*.09,-.06,.17],che+[s*.12,.0,.195],che+[s*.125,-.13,.10],che+[s*.13,-.10,-.08],c+[s*.11,-.06,-.16]],40),.022,10,.35))
        for z in(.02,-.055): put('zip',geo.tube(geo.spline([c+[-.10,.118,z],c+[0,.128,z+.01],c+[.10,.118,z]],16),.0035,6))
    H2={k:P.pop(k) for k in list(P) if k.startswith('_')}; r={k:geo.join(x) for k,x in P.items()}; r['_h']=H2
    if hairs=='sage':           # rudraksha mala laid on chest and shawl
        VV=np.concatenate([r['cloth1']['V'],r['skin']['V']]); VV=VV[(np.abs(VV[:,0]-che[0])<.2)&(VV[:,1]<che[1])]; Bd=[]
        for dp,w in((.26,.072),(.34,.084)):
            t=np.linspace(-1,1,90); X=np.stack([che[0]+w*np.sin(t*np.pi/2)*(1-.10*(1-t**2)),0*t,nek[2]-.035-dp*np.cos(t*np.pi/2)**.75],1)
            for q in X: m=(np.abs(VV[:,0]-q[0])<.012)&(np.abs(VV[:,2]-q[2])<.012); q[1]=VV[m,1].min()-.006 if m.any() else np.nan
            X=X[~np.isnan(X[:,1])]; X[:,1]=np.convolve(np.pad(X[:,1],4,'edge'),np.ones(9)/9,'valid'); X=np.vstack([X[0]+[0,.085,.030],X[0]+[0,.030,.028],X,X[-1]+[0,.030,.028],X[-1]+[0,.085,.030]]); Bd.append(geo.beads(X,.0085,1.85,2))
        r['bead']=geo.join(Bd)
    return r
def mats(bl,M,tag,skin='#a8693f',hair='#14100f',c1='#3f6fa8',c1b=None,c2='#2c2f3a',c2b=None,c3='#7a1020',bag='#a03a20',zari='#d9a441',rough=.75):
    import mats as MM; S=bl.mat
    def cloth(n,a,b):
        return MM.silk(n+tag,a,b or a,zari) if n!='c2t' else None
    def plain(n,a,b): return S(n+tag,a,rough,color2=b or a,cscale=6,noise=(.10,14),sheen=.35,bump=[('noise',260,.12,.002)],spec=.25)
    return dict(skin=S('sk'+tag,skin,.6,noise=(.06,9),sss=.08,sssc=(.6,.25,.12),spec=.4),hair=S('hr'+tag,hair,.42,bump=[('strand',20,.5,.01)],spec=.6,noise=(.2,4)),flower=S('jasm','#fff7e6',.6,sss=.2),sandal=S('sandalp','#ecc98a',.8),kum=S('kumd','#b00a14',.7),bead=S('rudr','#5a2410',.55,noise=(.4,60),bump=[('voronoi',220,.8,.004)]),
     cloth1=plain('c1',c1,c1b),cloth2=cloth('c2',c2,c2b),cloth3=cloth('c3',c3,None),bag=plain('bg',bag,None),zip=S('zip','#c9a24a',.3,1),shoe=S('shoe','#1c1512',.6),gold=S('gold','#f2c566',.26,1,noise=(.15,9)),
     e_white=S('ewh','#efe4d4',.15,coat=1),e_iris=S('eir','#1c0d06',.1,coat=1),e_glint=S('egl','#ffffff',.1,emit=4,emitc='#ffffff'))
def put(bl,P,M,mw=None,base=30,skip=(),hide=False):
    return {k:bl.add(k,m,M[k],pass_index=base+i,mw=mw,hide_cam=hide) for i,(k,m) in enumerate(P.items()) if not k.startswith('_') and k not in skip}
