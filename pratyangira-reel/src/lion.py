"""Lion head used by Pratyangira and Narasimha. Unit = head radius. Face looks to -Y, X right, Z up."""
import numpy as np, geo
from sdf import *
def head_sdf(open_=1.0,calm=0.0):
    J=-0.19*open_
    def f(p):
        q=mx(p)
        d=ell(q,(0,.12,.28),(.80,.86,.80))
        d=smin(d,ell(q,(.46,-.30,-.10),(.40,.44,.40)),.35)                       # cheek
        d=smin(d,ell(q,(.0,-.52,.62),(.50,.36,.30)),.30)                          # forehead
        # nose bridge: broad flat wedge
        d=smin(d,box(q,(0,-.84,.15),(.235,.44,.17),.14,rotm(rx=19)),.17)
        # brow ridge, dropped at centre for ferocity
        d=smin(d,chain(q,[(.11,-.95,.47+.10*calm),(.34,-.91,.62+.05*calm),(.68,-.58,.73-.10*calm)],[.10,.135,.08]),.13)
        # muzzle block + whisker pads
        d=smin(d,ell(q,(0,-.84,-.17),(.47,.47,.28)),.18)
        d=smin(d,ell(q,(.225,-1.10,-.215),(.29,.27,.225)),.09)
        # lower jaw
        d=smin(d,ell(q,(0,-.34,-.50+J*.5),(.42,.36,.34)),.12)
        d=smin(d,ell(q,(0,-.72,-.58+J),(.40,.48,.165)),.12)
        d=smin(d,ell(q,(0,-1.04,-.60+J),(.26,.19,.16)),.12)                       # chin
        d=smin(d,cap(q,(.46,-.40,-.34),(.36,-.70,-.55+J),.17,.12),.18)            # jaw muscle
        # philtrum groove & whisker rows
        d=smax(d,-cap(q,(0,-1.40,-.10),(0,-1.30,-.36),.022),.05)
        for i,(x,z) in enumerate([(.24,-.17),(.34,-.16),(.27,-.25),(.38,-.24)]):
            d=smax(d,-sph(q,(x,-1.375+.75*max(x-.2,0),z),.012),.02)
        # mouth cavity : snarl, corners pulled up and back
        if open_>0:
            c=ell(q,(0,-1.05,-.455+J*.45),(.31,.42,.085+.12*open_)); c=smin(c,cap(q,(.18,-1.06,-.44+J*.4),(.37,-.80,-.37+J*.3),.075*open_+.02,.03),.08)
            d=smax(d,-c,.045)
        if calm<.5:
            d=smax(d,-chain(q,[(.20,-1.10,.06),(.34,-.98,.0),(.45,-.84,-.14)],[.012,.03,.012]),.07)
            d=smax(d,-chain(q,[(.17,-.98,.22),(.27,-.93,.14),(.36,-.86,.08)],[.01,.022,.01]),.05)
        else: d=smax(d,-chain(q,[(0,-1.42,-.36),(.16,-1.33,-.44),(.40,-1.02,-.38),(.50,-.80,-.30)],[.016,.016,.014,.008]),.03)
        # frown creases between the brows
        d=smax(d,-cap(q,(.055,-1.0,.46),(.08,-.88,.66),.02,.01),.05)
        # eye socket
        d=smax(d,-ell(q,(.355,-.90,.36),(.185,.17,.105),rotm(ry=-17)),.07)
        # ears
        Re=rotm(ry=48,rz=-10); e=ell(q,(.97,.06,.72),(.20,.11,.29),Re); e=smax(e,-ell(q,(.985,-.06,.73),(.13,.10,.21),Re),.05); d=smin(d,e,.12)
        # fur-direction relief : soft tufts on cheeks and chin
        if True:
            r=np.sqrt(q[...,0]**2+(q[...,2]-.1)**2); a=np.arctan2(q[...,2]-.1,q[...,0])
            w=np.clip((r-.42)*3,0,1)*np.clip((-.2-q[...,1])*4,0,1); d=d-w*.012*np.sin(a*46+7*noise(q*3)+r*9)
        return d
    return f
def lids_sdf(calm=0.0):
    E=v(.355,-.80,.36)
    def f(p):
        q=mx(p); R=rotm(ry=-17); l=loc(q,E,R); s=length(l)-.178; shell=np.abs(s)-.020
        slit=np.maximum(l[...,2]-(.062-.085*calm-.55*l[...,0]**2*4*(1-.9*calm)+.03*(1-calm)*l[...,0]/.17),-(l[...,2]+.058-.45*l[...,0]**2*4)); slit=np.maximum(slit,np.abs(l[...,0])-.150)
        d=smax(shell,-slit*.8,.016); return np.maximum(d,l[...,1]-.03)
    return f
def nose_sdf(p):
    q=mx(p); d=ell(q,(0,-1.29,.045),(.235,.13,.115)); d=smin(d,ell(q,(.15,-1.26,.03),(.115,.12,.085)),.06); d=smin(d,cap(q,(0,-1.36,.0),(0,-1.36,-.12),.05,.02),.05)
    d=smax(d,-ell(q,(.13,-1.39,.0),(.062,.075,.030),rotm(ry=25)),.03); return d
def tongue(open_):
    J=-0.19*open_
    P=geo.spline([(0,-.55,-.47+J),(0,-.95,-.45+J),(0,-1.24,-.47+J),(0,-1.40,-.60+J),(0,-1.42,-.82+J)],40); t=np.linspace(0,1,40); r=.165*np.sqrt(np.clip(1-((t-.45)/.56)**4,0,1))+.004
    m=geo.tube(P,r,24,.24,up=(0,-.5,.85)); V=m['V']; V[:,2]-=.035*np.exp(-(V[:,0]/.03)**2)*(V[:,1]<-.6); return m
def tooth(base,tip,r,bend=(0,0,0)):
    b=np.array(base,float);t=np.array(tip,float); P=geo.spline([b,(b+t)/2+np.array(bend),t],14); return geo.tube(P,r*np.sqrt(np.clip(1-np.linspace(0,1,14)**1.6,0,1))+.002,12)
def teeth(open_):
    J=-0.19*open_; T=[]
    for s in(-1,1):
        T.append(tooth((s*.225,-1.20,-.355),(s*.235,-1.24,-.60),.062,(s*.012,-.035,0)))
        T.append(tooth((s*.165,-1.13,-.545+J),(s*.175,-1.17,-.35+J*.6),.048,(s*.01,-.02,0)))
        for i in range(3): x=.03+.048*i; T.append(tooth((s*x,-1.225+.02*i,-.37),(s*x,-1.235+.02*i,-.425-.01*i),.024))
        for i in range(2): x=.03+.045*i; T.append(tooth((s*x,-1.16,-.525+J),(s*x,-1.17,-.475+J),.020))
        for i in range(3): y=-1.0+.12*i; T.append(tooth((s*(.265+.02*i),y,-.36),(s*(.265+.02*i),y-.01,-.45),.042))
        for i in range(3): y=-1.0+.12*i; T.append(tooth((s*(.245+.02*i),y,-.545+J),(s*(.245+.02*i),y-.01,-.46+J),.038))
    return geo.join(T)
def eyes():
    b=[];ir=[];pu=[];hl=[]
    R=rotm(ry=0)
    for s in(-1,1):
        c=np.array((s*.355,-.80,.36)); b.append(geo.balls([c],.168,4))
        d=np.array((s*-.03,-1,-.04)); d/=np.linalg.norm(d)
        def disc(r,off,z=0):
            n=40; a=np.linspace(0,2*np.pi,n,endpoint=False); rr=np.linspace(0,r,12); A,Rr=np.meshgrid(a,rr,indexing='ij'); X=np.stack([Rr*np.cos(A),0*A,Rr*np.sin(A)],-1); y=-np.sqrt(np.maximum((.168+off)**2-Rr**2,0)); X[...,1]=y
            m=geo.sheet(X.reshape(n,12,3)); m['F']=geo.grid_faces(n,12,True); return geo.xf(m,None,c+np.array((s*-.012,0,-.004)))
        ir.append(disc(.105,.002)); pu.append(disc(.034,.0045))
        hl.append(geo.balls([c+np.array((-.03,-.172,.042))],.013,2)); 
    return dict(eye=geo.join(b),iris=geo.join(ir),pupil=geo.join(pu),glint=geo.join(hl))
def lock(p0,dirs,L,w,curl,seed,n=34,flat=.42):
    """one flame shaped lock of mane"""
    rs=np.random.RandomState(seed); d=geo.norm(np.array(dirs,float)); side=geo.norm(np.cross(d,(0,-1,0.001))); t=np.linspace(0,1,n)
    ph=rs.uniform(-.5,.5); P=np.array(p0)+d*(t*L)[:,None]+side*(curl*L*(np.sin(t*4.6+ph)-np.sin(ph))*t**.8*.32)[:,None]+np.array([0,-1,0])*(.10*L*np.sin(t*3.0))[:,None]+np.array([0,0,-1])*(L*.25*t**2)[:,None]
    r=w*np.clip(np.sin(np.pi*(t*.86+.14))**.8,0,1)*(1-t)**.35+.002
    return geo.tube(P,r,20,flat,up=(0,-1,0),groove=6,gd=.10)
def mane(L=1.0,seed=3,rows=((26,.92,-.05,.80,.17),(30,1.0,.22,1.08,.20),(34,1.02,.50,1.35,.23)),drop=1.0,beard=True,top=True,curl=1.0):
    rs=np.random.RandomState(seed); M=[]
    for k,(n,R,y,ln,w) in enumerate(rows):
        for i in range(n):
            a=(i+.5*(k%2)+rs.uniform(-.15,.15))/n*2*np.pi; sx,cz=np.sin(a),np.cos(a)
            if not top and cz>.45: continue
            low=np.clip(-cz,0,1); p=(sx*R*.92,y+.10*cz+.1*low,.16+cz*R*.90-.08*low)
            d=(sx*1.0,.25+.16*k,cz*.85-.25-.35*abs(sx)*drop-.3*low); l=ln*L*rs.uniform(.85,1.18)*(1+.35*low*drop+.15*abs(sx)); M.append(lock(p,d,l,w*rs.uniform(.85,1.15),curl*rs.choice([-1,1])*rs.uniform(.6,1.1)*(1 if sx>=0 else 1),seed*1000+k*100+i))
    if beard:
        for i in range(11):
            x=(i-5)/5; M.append(lock((x*.36,-.78+.18*abs(x),-.80-.02*(1-abs(x))),(x*.55,-.25,-1),(.62-.18*abs(x))*L*rs.uniform(.9,1.15),.115,rs.uniform(-.8,.8),seed*77+i,flat=.55))
    return geo.join(M)
def build(open_=1.0,h=.012,mane_kw={},calm=0.0,eye3=True):
    V,Fc=mesh(head_sdf(open_,calm),(-1.25,-1.6,-1.2),(1.25,1.15,1.4),h); m=dict(head=dict(V=V,F=Fc))
    # region colour : inner mouth dark red, muzzle a touch lighter, eye rims dark
    q=np.abs(V[:,0]); J=-.19*open_; c=np.ones((len(V),3),np.float32)
    inm=ell(np.stack([q,V[:,1],V[:,2]],1),(0,-1.0,-.455+J*.45),(.315,.50,.115+.125*open_)); k=np.clip(-inm/.03,0,1)[:,None]; c=c*(1-k)+np.array([1.0,.0,.0],np.float32)*k*1.0
    fr=np.clip((-V[:,1]-.2)*3,0,1); mz=np.exp(-((q/.42)**2+((V[:,2]+.28)/.24)**2)**1.5)*fr; ue=np.exp(-((q-.36)/.20)**2-((V[:,2]-.13)/.05)**2)*fr; br=np.exp(-((q-.33)/.17)**2-((V[:,2]-.66)/.07)**2)*fr; tk=np.exp(-(q/.035)**2)*np.clip((V[:,2]-.45)*8,0,1)*fr*(V[:,2]<1.0)
    m['head']['mark']=np.stack([np.clip(mz*.9+ue*.8+br*.7,0,1),tk],1)
    c[:,2]*=1-.999*m['head'].pop('mark')[:,0]*(1-k[:,0]); m['head']['col']=c
    a,b=mesh(lids_sdf(calm),(-.6,-1.05,.10),(.6,-.7,.62),.006); m['lids']=dict(V=a,F=b)
    a,b=mesh(nose_sdf,(-.42,-1.55,-.2),(.42,-1.0,.25),.008); m['nose']=dict(V=a,F=b)
    t=np.linspace(0,2*np.pi,40); m['eye3']=geo.balls([(0,-.905,.80)],.115,4,(.62,.55,1.0)); m['iris3']=geo.balls([(0,-.945,.80)],.052,3,(1,.6,1)); m['rim3']=geo.tube(np.stack([.088*np.sin(t)*(1-.25*np.abs(np.cos(t))),-.945-.012*np.cos(t)**2,.80+.15*np.cos(t)],1),.016,8)
    W=[]
    for s in(-1,1):
        for i,(x,z) in enumerate([(.27,-.17),(.36,-.16),(.30,-.25),(.40,-.24),(.34,-.30)]):
            t=np.linspace(0,1,24)[:,None]; P=np.array([s*x,-1.33+.6*(x-.2),z])+t*np.array([s*(.62+.1*(i%2)),-.10,.10-.07*i])+t**2*np.array([s*.15,.25,-.22]); W.append(geo.tube(P,.0085*(1-t[:,0]*.9),6))
    m['whisk']=geo.join(W); 
    if open_>0: m['teeth']=teeth(open_); m['tongue']=tongue(open_)
    m.update(eyes()); m['mane']=mane(**mane_kw)
    if not eye3: [m.pop(k) for k in('eye3','iris3','rim3')]
    if open_==0: m['head']['col'][:,1]=1; m['head']['col'][:,0]=1; m['head']['col'][:,2]=np.maximum(m['head']['col'][:,2],.15)
    return m
