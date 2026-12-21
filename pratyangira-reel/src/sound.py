"""Score, ambience and effects, synthesised from scratch in numpy (only the voice is a recording: ElevenLabs). -> audio/mix.wav"""
import numpy as np,subprocess,sys,os
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,lfilter
import timeline as TL
SR=48000; N=int(TL.DUR*SR); HERE=os.path.dirname(os.path.abspath(__file__)); A=HERE+'/../audio/'; rs=np.random.RandomState(8); F=np.float64
tt=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,min(hi,SR*.49)],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
nz=lambda n:rs.normal(0,1,int(n))
def env(n,a,r,p=1.0): e=np.ones(int(n)); a=max(int(a*SR),1); r=max(int(r*SR),1); a=min(a,len(e)); r=min(r,len(e)); e[:a]*=.5-.5*np.cos(np.linspace(0,np.pi,a)); e[-r:]*=(.5+.5*np.cos(np.linspace(0,np.pi,r)))**p; return e
def ph(f): return 2*np.pi*np.cumsum(f)/SR
class Bus:
    def __init__(s): s.b=np.zeros((N,2),F)
    def add(s,x,t,g=1.0,pan=0.0):
        i=int(t*SR); x=np.asarray(x,F); 
        if x.ndim==1: a=(pan+1)*np.pi/4; x=np.stack([x*np.cos(a),x*np.sin(a)],1)*1.2
        o=max(-i,0); i=max(i,0); n=min(len(x)-o,N-i)
        if n>0: s.b[i:i+n]+=x[o:o+n]*g
def IR(d,damp=5200,pre=.012,seed=1,lo=140):
    r=np.random.RandomState(seed); n=int(d*SR); t=np.arange(n)/SR; o=[]
    for c in range(2):
        w=r.normal(0,1,n); a=lp(w,damp)*np.exp(-t*6.9/d); b=lp(w,1400)*np.exp(-t*6.9/(d*1.5)); x=hp(a+b*.8,lo); x=np.r_[np.zeros(int(pre*SR)),x]
        for k in range(9): i=int((.008+.055*r.rand())*SR); x[i]+=r.uniform(-1,1)*6
        o.append(x/np.sqrt((x**2).sum()))
    return np.stack(o,1)
def rev(x,ir): x=x if x.ndim==2 else np.stack([x,x],1); return np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
# ---------------- pitched instruments
SA=146.83/1.0   # D3
R=dict(S=1,R1=16/15,R2=9/8,G2=6/5,G3=5/4,M1=4/3,M2=45/32,P=3/2,D1=8/5,D2=5/3,N2=9/5,N3=15/8)
def hz(n): 
    o=0
    while n[-1] in "+-": o+=1 if n[-1]=='+' else -1; n=n[:-1]
    return SA*R[n]*2.0**o
def tanpura(f,d=5.0,seed=0):
    """plucked drone string: the buzzing jawari comes from harmonics that bloom one after another"""
    t=tt(d); x=0*t; r=np.random.RandomState(seed)
    for k in range(1,34):
        fk=f*k*(1+.00004*k*k); 
        if fk>9000: break
        pk=.10+.035*k; bl=np.exp(-((np.log(t+.02)-np.log(pk+.02))/.75)**2); x+=(np.exp(-t*(.55+.045*k))*(.25/k**.8+.9*bl/k**.75))*np.sin(2*np.pi*fk*t+r.uniform(0,6.28))*(1+.10*np.sin(2*np.pi*(.7+.13*k)*t+k))
    return x*env(len(t),.006,.8)*.30
def veena(ns,d=1.6,g0=None,vib=.012,br=1.0):
    """plucked lute note; ns: start pitch(es) with gamaka glide [(t,f),..] or f"""
    t=tt(d); f=np.interp(t,[a for a,_ in ns],[b for _,b in ns]) if isinstance(ns,list) else np.full(len(t),float(ns)); f=f*(1+vib*np.sin(2*np.pi*5.4*t)*np.clip((t-.25)*2.5,0,1)); p=ph(f); x=0
    for k in range(1,17): x=x+np.exp(-t*(1.1+.42*k))*np.sin(k*p+.3*k)*(1/k**.95)*br**k*abs(np.sin(np.pi*k*.13))*1.4
    n=bp(nz(len(t)),1500,6000)*np.exp(-t*180)*.10; return (x+n)*env(len(t),.002,.25)
def pad(fs,d,a=1.2,r=1.5,cut=1100,mv=.3,air=.03):
    t=tt(d); L=0*t; Rr=0*t
    for f in fs:
        for j,dt in enumerate((-.0065,-.0025,.0012,.0058)):
            p=ph(f*(1+dt+.0018*np.sin(2*np.pi*(.17+.05*j)*t+j))); s=0
            for k in range(1,15):
                if f*k<7500: s=s+np.sin(k*p+j*1.7*k)/k*np.exp(-(f*k/cut)**1.3)
            (L if j%2 else Rr)[:]+=s
    L+=air*bp(nz(len(t)),300,2600); Rr+=air*bp(nz(len(t)),300,2600); e=env(len(t),a,r)*(1+mv*.4*np.sin(2*np.pi*.11*t)); return np.stack([L*.8+Rr*.3,Rr*.8+L*.3],1)*e[:,None]*.16
def bansuri(seq,g=1.0):
    """bamboo flute phrase: [(note,beats)] with slides"""
    B=seq[0]; ns=seq[1]; D=sum(b for _,b in ns)*B+.6; t=tt(D); f=np.zeros(len(t)); a=np.zeros(len(t)); T0=0
    for n,b in ns:
        i,j=int(T0*SR),int((T0+b*B)*SR)
        if n: f[i:j]=hz(n); a[i:j]=1
        T0+=b*B
    f[f==0]=np.nan; idx=np.arange(len(f)); ok=~np.isnan(f); f=np.interp(idx,idx[ok],f[ok]); f=np.exp(lp(np.log(np.r_[np.full(4000,f[0]),f]),9,1)[4000:]); a=lp(np.r_[np.zeros(2000),a],7,1)[2000:]; vb=1+.007*np.sin(2*np.pi*5.1*t)*np.clip(a*1.4-.4,0,1); p=ph(f*vb); br=bp(nz(len(t)),900,5200); x=np.sin(p)+.30*np.sin(2*p+.4)+.10*np.sin(3*p)+.035*np.sin(4*p)+br*.10; return x*a*(1+.10*np.sin(2*np.pi*4.7*t))*.35*g
def omchoir(f,d,a=1.5,r=2.0,lvl=1.0):
    """wordless men's hum, vowel o to m. no words"""
    t=tt(d); o=np.zeros((len(t),2)); v=np.clip(np.interp(t,[0,d*.35,d*.8,d],[1,1,.1,0]),0,1)
    for j in range(7):
        ff=f*(1+rs.normal(0,.0035))*(1+.004*np.sin(2*np.pi*(4.2+.4*rs.rand())*t+j)); p=ph(ff); s=0
        for k in range(1,26):
            fk=f*k; A1=np.exp(-((fk-430)/130)**2)+.55*np.exp(-((fk-780)/140)**2)+.10*np.exp(-((fk-2500)/420)**2); A2=np.exp(-((fk-250)/90)**2)+.10*np.exp(-((fk-1000)/300)**2); s=s+np.sin(k*p+j*k)*(A1*v+A2*(1-v)+.05/k)
        pn=(j-3)/4; o+=np.stack([s*(1-pn),s*(1+pn)],1)
    return o*env(len(t),a,r)[:,None]*.055*lvl
# ---------------- percussion, bells
def bell(f=440,d=6.0,br=1.0,strike=.35):
    t=tt(d); x=0
    for r_,a,q in ((.5,.45,.9),(1,1,.62),(1.183,.62,.85),(1.506,.5,1.1),(2.0,.75,1.25),(2.514,.42,1.7),(2.662,.32,1.9),(3.011,.35,2.3),(4.166,.28,3.2),(5.433,.20,4.4),(6.79,.13,6.0),(8.21,.08,8.5)): x=x+a*(br**np.log2(r_+1))*np.exp(-t*q*6.0/d)*(np.sin(2*np.pi*f*r_*t)+.6*np.sin(2*np.pi*f*r_*1.0021*t+1))
    return (x+strike*bp(nz(len(t)),2500,9000)*np.exp(-t*130))*env(len(t),.0008,.4)*.17
def ghanti(d,f=1650,rate=7.4):
    """hand bell shaken in aarti"""
    o=np.zeros(int((d+1.2)*SR)); t=0
    while t<d: s=bell(f*(1+.004*rs.normal()),1.0,.9,.5)*rs.uniform(.6,1); i=int(t*SR); o[i:i+len(s)]+=s[:len(o)-i]; t+=1/rate*(1+.10*rs.normal())
    return o*np.interp(np.arange(len(o))/SR,[0,.3,d*.8,d+1.2],[.5,1,.8,0])
def boom(f=46,d=2.6,g=1.0): t=tt(d); p=ph(f*(1+2.2*np.exp(-t*26))); return (np.sin(p)*np.exp(-t*2.0)+.4*np.sin(2*p)*np.exp(-t*4)+lp(nz(len(t)),260)*np.exp(-t*14)*2.2)*env(len(t),.001,.6)*g*.9
def drum(f=72,d=1.1,sl=.5,dec=5.5): t=tt(d); p=ph(f*(1+1.1*np.exp(-t*38))); return (np.sin(p)*np.exp(-t*dec)+.35*np.sin(1.59*p)*np.exp(-t*dec*1.7)+sl*bp(nz(len(t)),350,3200)*np.exp(-t*70)*.8)*env(len(t),.0008,.1)*.8
def mrid(kind,g=1.0):
    if kind=='thom': t=tt(.7); f=92*(1+.55*np.clip(t*3,0,.25)); return np.sin(ph(f))*np.exp(-t*6)*g*.8+lp(nz(len(t)),700)*np.exp(-t*90)*.4*g
    if kind=='dhin': t=tt(.55); return (np.sin(2*np.pi*294*t)+.5*np.sin(2*np.pi*588*t)+.3*np.sin(2*np.pi*882*t))*np.exp(-t*9)*.36*g+bp(nz(len(t)),1500,6000)*np.exp(-t*170)*.35*g
    t=tt(.16); return bp(nz(len(t)),900,5200)*np.exp(-t*60)*.55*g+np.sin(2*np.pi*410*t)*np.exp(-t*45)*.28*g
def conch(d=3.2,f=292):
    t=tt(d); fr=f*np.interp(t,[0,.25,.6,d-.5,d],[.80,.97,1,1.006,.94])*(1+.005*np.sin(2*np.pi*4.6*t)); p=ph(fr); x=0
    for k in range(1,16): x=x+np.sin(k*p)*(1/k**.7)*np.exp(-((f*k-520)/620)**2)
    return (x+bp(nz(len(t)),400,2200)*.10)*env(len(t),.35,.7)*.35
def whoosh(d=1.0,lo=250,hi=2600,pk=.6): 
    n=int(d*SR); x=nz(n); u=np.linspace(0,1,n); e=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.6); a=bp(x,lo,lo*3); b=bp(x,hi*.5,hi*1.6); w=np.clip(e*1.2,0,1); return (a*(1-w*.5)+b*w*.9)*e*.6
def riser(d,f0=110): t=tt(d); u=t/d; x=sum(np.sin(ph(f0*r_*2**(u*1.6))) for r_ in(1,1.5,2.01,3.02))*.12+bp(nz(len(t)),700,5200)*u*.35; return x*u**2.2*env(len(t),.05,.04)
def thunder(d=4.5,seed=0,crack=1.0): r=np.random.RandomState(seed); t=tt(d); e=np.exp(-t*1.1)*(.5+.5*np.abs(lp(r.normal(0,1,len(t)),4,1)*40).clip(0,1.6)); x=lp(r.normal(0,1,len(t)),190)*3.0*e+bp(r.normal(0,1,len(t)),250,2600)*np.exp(-t*9)*crack*(1+np.sin(2*np.pi*31*t)*.5); return x*env(len(t),.004,1.2)*.8
def roar(d=2.6,f=78,seed=0):
    """lion voice: rough low source through a moving throat, softened"""
    r=np.random.RandomState(seed); t=tt(d); u=t/d; f0=f*np.interp(u,[0,.12,.35,.7,1],[.80,1.45,1.55,1.05,.62])*(1+.035*lp(r.normal(0,1,len(t)),30,1)*18); p=ph(f0); src=np.tanh(3.2*(np.sin(p)+.6*np.sin(.5*p+.4)+.35*np.sin(2*p)))+.55*r.normal(0,1,len(t)); src=src*(1+.55*np.sin(ph(f0*.5)))*(1+.5*lp(r.normal(0,1,len(t)),45,1)*9); o=0
    for a,b,g in((180,420,1.4),(420,900,1.2),(950,1700,.55),(2100,3400,.20)): o=o+bp(src,a,b)*g
    return lp(o,3600)*np.interp(u,[0,.10,.45,1],[0,1,.9,0])**1.2*.62
# ---------------- ambience
def fire(d,rate=16,seed=3):
    r=np.random.RandomState(seed); n=int(d*SR); x=lp(r.normal(0,1,n),380)*1.0*(1+.5*lp(r.normal(0,1,n),3,1)*60)+bp(r.normal(0,1,n),500,2600)*.06
    for _ in range(int(d*rate)): i=r.randint(0,max(n-3000,1)); m=r.randint(120,1800); g=r.rand()**3*2.6; x[i:i+m]+=bp(r.normal(0,1,m),900,8000 if g>.6 else 4200)*np.exp(-np.arange(m)/m*7)*g
    return x*env(n,.5,.7)*.33
def birds(d,seed=5,k=2.2):
    r=np.random.RandomState(seed); o=np.zeros((int(d*SR),2)); t0=.1
    def put(y,at,pn):
        i=int(at*SR); m=min(len(y),len(o)-i)
        if m>0: o[i:i+m]+=np.stack([y*(1-pn),y*(1+pn)],1)[:m]*.5
    while t0<d-.6:
        ty=r.randint(0,4); pn=r.uniform(-.9,.9); g=r.uniform(.15,.6)
        if ty==0:   # koel: rising whistle
            for q in range(r.randint(2,4)): t=tt(.34); f=1150*(1+.05*q)*np.interp(t,[0,.08,.34],[.86,1.0,1.30]); put(np.sin(ph(f))*env(len(t),.03,.10)*.6*g,t0+q*.46,pn)
        else:
            f0=r.uniform(2400,5200)
            for q in range(r.randint(2,8)): t=tt(r.uniform(.04,.11)); f=f0*(1+r.uniform(-.2,.25)*np.sin(np.pi*t/t[-1]))*(1+.06*np.sin(2*np.pi*42*t)*(ty==2)); put(np.sin(ph(f))*env(len(t),.008,.03)*g*.45,t0+q*r.uniform(.09,.14),pn)
        t0+=r.exponential(1/k)+.1
    return o
def crickets(d,seed=2): 
    t=tt(d); o=[]
    for c in range(2): x=sum(np.sin(2*np.pi*f*t)*(np.clip(np.sin(2*np.pi*rt*t+q),0,1)**3)*np.clip(np.sin(2*np.pi*s*t+q*2)*3+1.2,0,1) for f,rt,s,q in((4150+90*c,31,1.2,0+c),(4620-70*c,27,.8,2+c),(3580,22,.55,4-c))); o.append(x*.035)
    return np.stack(o,1)*env(len(t),.6,.6)[:,None]
def wind(d,lo=220,hi=900,seed=4): r=np.random.RandomState(seed); n=int(d*SR); m=np.clip(.55+lp(r.normal(0,1,n),.7,1)*170,0.05,1.5); return np.stack([bp(r.normal(0,1,n),lo,hi)*m+bp(r.normal(0,1,n),1500,4200)*m**2*.12 for _ in(0,1)],1)*env(n,.7,.9)[:,None]*.42
def rustle(d,seed=6): r=np.random.RandomState(seed); n=int(d*SR); m=np.clip(lp(r.normal(0,1,n),2.2,1)*90+.4,0,1.5)**1.6; return np.stack([bp(r.normal(0,1,n),2200,8800)*m for _ in(0,1)],1)*env(n,.5,.5)[:,None]*.09
def engine(d,rpm,seed=0,cyl=1,lpf=900):
    """rpm envelope: [(t,hz)] firing frequency"""
    t=tt(d); f=np.interp(t,[a for a,_ in rpm],[b for _,b in rpm])*(1+.02*np.sin(2*np.pi*7*t)); p=ph(f); pu=np.maximum(np.sin(p),0)**6+.5*np.maximum(np.sin(p+2.2),0)**9; x=bp(pu+.10*nz(len(t))*(pu+.12),45,lpf)+.35*bp(pu*nz(len(t)),500,2200); return x*.9
def drop(f=700,d=.35): t=tt(d); return np.sin(ph(f*(1+1.0*np.clip(t*9,0,1))))*np.exp(-t*19)*env(len(t),.002,.05)*.6
def page(d=.75): n=int(d*SR); u=np.linspace(0,1,n); x=bp(nz(n),1100,7500); return x*(np.exp(-((u-.22)/.10)**2)*.7+np.exp(-((u-.58)/.13)**2)+.12)*env(n,.03,.12)*(1+.5*np.sign(np.sin(u*170+3*np.sin(u*13))))*.30
def train(d): 
    n=int(d*SR); r=np.random.RandomState(4); x=lp(r.normal(0,1,n),160)*1.4+bp(r.normal(0,1,n),300,1200)*.10; t0=.05
    while t0<d-.4:
        for q,g in((0,1),(.115,.8),(.40,.55),(.50,.45)):
            t=tt(.22); y=(np.sin(ph(120*(1+.8*np.exp(-t*60))))*np.exp(-t*26)+bp(r.normal(0,1,len(t)),700,3000)*np.exp(-t*60)*.45)*g; i=int((t0+q)*SR); m=min(len(y),n-i)
            if m>0: x[i:i+m]+=y[:m]
        t0+=.86
    return x*env(n,.12,.25)*.55
def shells(seed=1):
    r=np.random.RandomState(seed); o=np.zeros(int(1.6*SR))
    for q in range(46):
        t=tt(.05); f=r.uniform(2100,5200); a=min(r.exponential(.28),1.3); s=(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.7*t))*np.exp(-t*140)*r.uniform(.2,1)*np.exp(-a*1.3); i=int(a*SR); o[i:i+len(s)]+=s
    return o*.35
def scrape(d=.5): n=int(d*SR); return bp(nz(n),900,4200)*env(n,.08,.2)*.12
def hammer(): t=tt(.4); return (np.sin(2*np.pi*1380*t)*np.exp(-t*24)*.35+np.sin(2*np.pi*2210*t)*np.exp(-t*34)*.25+bp(nz(len(t)),600,5000)*np.exp(-t*90)*.6)*.5
def sizzle(d): n=int(d*SR); r=np.random.RandomState(2); return hp(r.normal(0,1,n),3800)*(.4+np.clip(lp(r.normal(0,1,n),14,1)*30,0,1.5))*env(n,.15,.5)*.10
# ================================================================= arrangement
def build():
    MU,AM,FX,WET,WR=Bus(),Bus(),Bus(),Bus(),Bus()    # music, ambience, effects, big-hall send, small-room send
    sn=lambda bus,x,t,g=1.0,pan=0.0,wet=.0,room=.0: (bus.add(x,t,g,pan),wet and WET.add(x,t,g*wet,pan),room and WR.add(x,t,g*room,pan))
    B=.5                                              # 120 bpm grid
    # tanpura through the film, with rests where silence is the point
    P={n:tanpura(hz(n),5.2,i) for i,n in enumerate(('P-','S','S-','M1-','N3-'))}; on=lambda t:not(23.9<t<33.8 or 49.7<t<51.8 or 78.3<t<80.8 or 90.6<t<92.6 or t>114.2)
    t=.2; k=0
    while t<115: 
        n=('P-','S','S','S-')[k%4]
        if on(t): sn(MU,P[n],t,(.30 if t<81 or t>92 else .20)*(1.0 if n!='S-' else 1.15),(-.35,.25,-.1,.1)[k%4],.30)
        t+=.92 if k%4!=3 else 1.35; k+=1
    # 1 hook: heartbeat, vanish, ignition
    for t in(.25,1.25,2.25,3.35,4.25,4.95): sn(MU,boom(50,.7),t,.42); sn(MU,boom(46,.6),t+.24,.28)
    sn(MU,pad([hz('S--'),hz('P--'),hz('G2-')],6.6,1.2,1.0,520),0,.62,0,.3); sn(FX,whoosh(1.5,300,3400,.55),1.25,.55,-.2,.6); sn(FX,riser(2.35),3.30,.42,0,.3); sn(FX,boom(41,3.2),5.63,.85,0,.4); sn(FX,bell(311,6.5),5.63,.62,0,.8); sn(FX,scrape(.6),3.5,.8,.1,0,.4); sn(FX,scrape(.5),4.3,.8,-.1,0,.4); sn(AM,crickets(5.6),0,.55); sn(AM,engine(3.4,[(0,17),(3.4,16)]),0,.10,.35)
    # 2 temple today
    sn(FX,conch(3.6),6.55,.42,-.15,.9); sn(FX,bell(523,4.5),6.5,.32,.3,.8); sn(FX,bell(392,5),8.9,.26,-.3,.8); sn(AM,fire(8.8),6.2,.62,.1); sn(FX,ghanti(2.6),11.2,.10,.35,.7); sn(MU,pad([hz('S-'),hz('P-'),hz('S')],9.4,1.2,1.6,900),6.0,.62,0,.3)
    def tala(t0,t1,g=1.0,dense=1):
        t=t0; i=0; pat=['thom',None,'ta','dhin',None,'ta','thom','ta','dhin',None,'ta','ta','thom',None,'dhin','ta']
        while t<t1-.02:
            q=pat[i%16]
            if q and (dense>.6 or i%2==0): sn(MU,mrid(q),t+rs.normal(0,.004),g*(1.15 if i%8==0 else .72+.2*rs.rand()),(-.2 if q=='thom' else .2),.22)
            t+=B/2; i+=1
    tala(7.0,14.5,.30)
    # 3 orchard: birds, leaves, veena in bright mode
    sn(AM,birds(10.4,5),14.7,.50,0,.18); sn(AM,rustle(10.6),14.7,1.0); sn(AM,wind(10.6,200,700),14.7,.16); sn(FX,bell(587,5),18.5,.15,.5,1.2); sn(FX,bell(587,5),21.6,.11,-.5,1.2); sn(MU,pad([hz('S-'),hz('G3-'),hz('P-')],10.6,1.5,1.6,1000),14.7,.52,0,.3)
    def tune(t0,seq,g=.5,d=1.8,pan=.1,wet=.35):
        t=t0; prev=None
        for n,b in seq:
            if n: f=hz(n); sn(MU,veena([(0,(prev or f)),(.07,f),(d,f)] if prev and abs(np.log2(prev/f))<.35 else f,max(d,b*B+.5)),t,g*rs.uniform(.88,1.05),pan,wet); prev=f
            t+=b*B
    tune(15.1,[('G3',1.5),('P',.5),('D2',1),('P',1),('G3',1),('R2',1),('S',2),('R2',1),('G3',1),('P',2),('G3',1),('R2',1),('S',3)],.34); sn(MU,bansuri((B,[('P',1.5),('D2',.5),('S+',2),('D2',.5),('P',1.5),('G3',2)])),20.4,.20,.3,.7)
    # 4 loss: music drops, wind, engine leaving
    sn(FX,boom(44,3),25.2,.36,0,.5); sn(AM,wind(7.6,180,620,9),25.0,.62); sn(MU,pad([hz('S--'),hz('G2-'),hz('D1-')],9.6,2.0,2.0,430),25.3,.58,0,.35); sn(AM,rustle(4,8),28.2,.7); e=engine(4.4,[(0,19),(.6,26),(2,38),(3,30),(4.4,42)],lpf=600)*np.interp(tt(4.4),[0,.4,1.6,4.4],[.7,1,.35,.02]); sn(AM,e,28.2,.42,.2,.25); sn(AM,crickets(3.2),31.7,.55); sn(FX,scrape(.45),26.7,.6,.2,0,.3); tune(29.0,[('P-',3),('D1-',2),('M1-',3),('G2-',4)],.24,2.6,-.1,.6)
    # 5 answer: shells, lamp, wordless chant, flowers
    sn(FX,shells(),34.38,.62,.05,.1,.5); sn(MU,omchoir(hz('S-'),6.2),34.6,.75,0,.5); sn(MU,omchoir(hz('P-')*.5,6.0),37.4,.55,0,.5); sn(FX,bell(466,5),36.78,.26,0,.8); sn(MU,pad([hz('S-'),hz('M1-'),hz('P-')],6.4,1.6,1.4,800),34.3,.40,0,.3); sn(FX,bell(698,3.5),39.35,.20,.2,.8); sn(AM,birds(3.2,9,2.6),40.5,.38,0,.2); sn(AM,rustle(3.2,4),40.5,.7); tune(40.55,[('S',1),('R2',1),('G3',1),('P',1),('D2',2)],.32); tala(38.4,43.4,.16,.5)
    # 6 the bag
    e=engine(3.2,[(0,44),(1.0,36),(1.5,20),(3.2,17)])*np.interp(tt(3.2),[0,.9,1.4,3.2],[1.0,1.0,.55,.45]); sn(AM,e,43.5,.34,-.2,.1); e=engine(3.5,[(0,18),(1.0,20),(1.6,40),(2.6,50),(3.5,48)])*np.interp(tt(3.5),[0,1.2,2.0,3.42,3.5],[.45,.6,.55,.10,.0]); sn(AM,e,46.6,.34,-.1,.15); sn(AM,birds(6,12,1.4),43.6,.26,0,.2); sn(MU,pad([hz('S-'),hz('G2-'),hz('P-')],6.6,1.2,.35,760),43.5,.45,0,.3); tune(43.7,[('P-',1),('S',1),('G2',2),('R1',1),('S',2),('N3-',2),('S',3)],.25,1.8,.1,.4)
    sn(FX,scrape(.55),50.3,.7,-.2,0,.5); sn(FX,scrape(.55),51.1,.7,.2,0,.5); sn(FX,riser(1.6,147),50.75,.18,0,.4); sn(FX,bell(311,6),52.35,.40,0,.8); sn(FX,bell(622,5),53.68,.42,.1,.9); sn(FX,boom(43,2.6),53.68,.42,0,.4); sn(MU,pad([hz('S--'),hz('P--'),hz('R1')],4.8,.8,1.4,620),51.9,.50,0,.45); sn(MU,omchoir(hz('S-'),4.4,1.0,1.4),52.2,.50,0,.6)
    # 7 search, water, news, train
    for i,t in enumerate(np.arange(56.3,59.2,.54)): sn(FX,(lp(nz(4000),420)*np.exp(-np.arange(4000)/700))*.8,t,.30,-.2+.4*(i%2),.7)
    sn(FX,bell(440,4.5),57.1,.20,.5,1.2); sn(FX,ghanti(1.6,1480),57.6,.055,.5,1.0); [sn(FX,drop(rs.uniform(480,980)),59.5+q,rs.uniform(.25,.6),rs.uniform(-.6,.6),.7) for q in(.08,.42,.77,1.0,1.4,1.72,2.05,2.3)]; w=bp(nz(int(2.7*SR)),350,1500)*np.clip(np.sin(2*np.pi*.8*tt(2.7))+.7,0,2)*env(int(2.7*SR),.4,.5)*.07; sn(AM,w,59.4,1.0,0,.3); sn(FX,page(),62.1,.75,.2,0,.3); sn(FX,page(.6),62.75,.55,-.2,0,.3); tune(59.6,[('S+',1),('N3',1),('P',1),('M2',1),('P',2)],.22,1.8,.2,.7); sn(MU,pad([hz('S-'),hz('P-'),hz('M2-')],9.4,1.4,1.2,700),56.2,.42,0,.35); tune(62.4,[('P',1),('D2',1),('S+',1.5),('D2',.5),('P',2)],.28); sn(AM,train(2.35),65.72,.62,0,.05); sn(MU,bansuri((B,[('G3',1),('P',1),('D2',1),('S+',1.6)])),65.9,.22,-.2,.6); tala(62.5,67.9,.18)
    # 8 the reading
    sn(FX,bell(294,7),68.0,.40,0,.9); sn(MU,pad([hz('S--'),hz('P--'),hz('S-')],8.6,2.4,1.2,560),67.8,.62,0,.4); d=3.6; t_=tt(d); dr=sum(np.sin(ph(hz('S--')*k_*2**(t_/d*.0)*(1+.10*(t_/d)**3)))/k_ for k_ in(1,2,3,4,5,7))*(t_/d)**2*.30; sn(MU,dr*env(len(t_),.1,.03),68.0,.55,0,.3)
    for i,(t,f) in enumerate(((71.6,41),(72.9,44),(74.1,39))): sn(FX,whoosh(.6,300,3600,.82),t-.48,.55,(-.4,.4,0)[i],.4); sn(FX,boom(f,2.4),t,.80,0,.45); sn(FX,bell((233,262,220)[i],3.4,1.0,.6),t,.34,(.3,-.3,0)[i],.7); sn(FX,roar(1.1,70,i)*.35,t+.02,.25,0,.6)
    [sn(MU,drum(70,1.0),t,.42*g,p,.4) for t,g,p in((71.6,1,0),(71.95,.5,-.3),(72.25,.6,.3),(72.9,1,0),(73.25,.5,.3),(73.55,.6,-.3),(74.1,1,0),(74.45,.5,-.2),(74.75,.6,.2),(75.05,.7,0))]
    sn(MU,omchoir(hz('S-'),4.4,.8,1.6),75.4,.70,0,.6); sn(FX,bell(392,5.5),75.6,.26,0,.9); sn(MU,pad([hz('S-'),hz('P-'),hz('S')],4.0,.8,1.4,800),75.3,.45,0,.4)
    # 9 the myth
    sn(FX,thunder(4.5,1),79.50,.75,-.3,.4); sn(FX,thunder(4.0,2,.7),80.30,.60,.35,.4); sn(MU,pad([hz('S--')*.5,hz('S--'),hz('P--')],14,1.6,.6,420),78.7,.85,0,.3)
    t=81.05; i=0
    while t<89.35:   # war drums, building
        k=i%8; u=(t-81)/8.4; g=(1,0,.45,.62,0,.8,.35,.55)[k]
        if g: sn(MU,drum((58,0,92,70,0,64,104,84)[k],1.0,.5),t,(.46+.30*u)*g,(-.3,0,.35,-.15,0,.2,-.4,.4)[k],.35)
        if u>.45 and k%2==1: sn(MU,mrid('ta'),t,.20,.4,.3)
        t+=B/2; i+=1
    for c,(t,ch) in enumerate(((81.0,('S-','G2-','P-')),(83.1,('S-','M2-','D1-')),(85.2,('S-','P-','N3-')),(87.2,('P-','S','G2')))): sn(MU,pad([hz(x) for x in ch],2.5,.25,.5,1500+300*c),t,.46+.06*c,0,.35)
    sn(FX,roar(1.9,84,5),82.15,.42,-.1,.6); sn(FX,fire(8.6,22,9),81.0,.50); sn(FX,whoosh(.9,180,1300,.5),84.45,.75,-.5,.5); sn(FX,whoosh(.9,180,1200,.5),84.95,.6,.5,.5); sn(FX,thunder(2.6,4,1.2),84.48,.50,0,.4); sn(FX,whoosh(.8,240,2600,.5),85.75,.7,.2,.5); sn(FX,boom(44,2),85.82,.55,0,.4); sn(FX,boom(40,2.6),86.82,.60,0,.4); sn(FX,bell(247,4,1,.5),86.82,.30,0,.8); sn(FX,riser(1.9,98),87.62,.50,0,.3)
    T=89.52; [sn(FX,roar(2.3,72+9*q,20+q),T-.06+.03*q,.62-.12*q,(-.35,.35,0)[q],.75) for q in range(3)]; sn(FX,boom(36,3.6),T,1.0,0,.5); sn(FX,thunder(3.4,7,.8),T+.05,.70,.1,.5); sn(FX,whoosh(1.3,120,900,.12),T,.8,0,.5)
    # silence, then one bell
    sn(FX,bell(311,7.5),92.02,.60,0,1.0); sn(MU,pad([hz('S-'),hz('G3-'),hz('P-'),hz('S')],5.4,1.6,1.6,900),92.3,.52,0,.45); sn(MU,bansuri((B,[('P',1),('G3',1),('R2',1),('S',2.5)])),93.0,.22,.2,.8)
    # 10 land, temple, homa
    sn(AM,birds(3.4,21,2.0),94.7,.34,0,.2); [sn(FX,hammer(),t,.17*g,p,.5) for t,g,p in((95.3,1,-.4),(95.85,.8,-.4),(96.4,1,-.35),(96.62,.7,.4),(97.1,.9,-.4),(97.35,.6,.4))]; tune(94.9,[('S',1),('G3',1),('P',1),('D2',1),('S+',2)],.36); sn(MU,pad([hz('S-'),hz('G3-'),hz('P-')],7.4,1.2,1.4,1100),94.4,.55,0,.35)
    sn(FX,conch(3.2,294),97.95,.40,.15,.9); sn(FX,ghanti(3.0),98.1,.11,-.35,.7); sn(FX,bell(440,6),97.85,.40,0,.8); sn(FX,bell(587,5),99.35,.26,.3,.8); tala(97.8,106.8,.34); tune(98.4,[('S',1),('R2',1),('G3',1),('P',1.5),('D2',.5),('P',1),('G3',2)],.36)
    sn(AM,fire(6.2,24,6),101.2,.95,0,.1); sn(FX,sizzle(2.8),101.7,1.0,0,.1); sn(MU,pad([hz('S-'),hz('P-'),hz('D2-'),hz('S')],6.4,1.0,1.8,1000),101.0,.52,0,.35); sn(MU,omchoir(hz('S-'),5.2,1.0,1.6),101.8,.45,0,.5); tune(102.6,[('P',1),('D2',1),('S+',1),('D2',1),('P',1),('G3',1),('R2',1),('S',2)],.33); sn(FX,bell(311,6),104.5,.34,0,.9); sn(FX,boom(42,2.4),104.5,.38,0,.4)
    # 11 stillness, end bell
    sn(AM,crickets(4.6),106.9,.60); sn(AM,wind(3,200,600,12),106.8,.22); sn(MU,pad([hz('S-'),hz('M1-'),hz('P-')],3.6,1.0,1.2,640),106.7,.42,0,.4); tune(107.4,[('P-',1.5),('S',2.5)],.26,2.4,0,.7); sn(FX,bell(392,6),109.2,.34,0,.9); sn(MU,pad([hz('S--'),hz('S-'),hz('G3-'),hz('P-'),hz('S')],8.0,1.2,2.6,1100),109.1,.55,0,.4); tune(111.4,[('S',1),('R2',1),('G3',1),('P',2),('D2',1),('S+',3)],.34,2.4); sn(MU,bansuri((B,[('S+',1),('D2',1),('P',1),('G3',2)])),113.0,.16,-.2,.8); sn(FX,bell(294,8.5),115.12,.62,0,1.0); sn(FX,boom(36,2.8),115.12,.40,0,.4)
    return MU,AM,FX,WET,WR
def voice():
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+'vo_a.mp3','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(F); x=hp(x,75); x=x+.35*bp(x,2300,5200)+.18*hp(x,7500)-.18*bp(x,220,420)
    e=np.sqrt(lp(x**2,14,1).clip(1e-12)); g=np.where(e>.045,(e/.045)**(-.38),1.0); g=lp(np.r_[np.ones(2000),g],20,1)[2000:]; x=x*g; s_=np.sqrt(sosfiltfilt(butter(1,1.1,'low',fs=SR,output='sos'),x**2).clip(1e-10)); a_=sosfiltfilt(butter(1,1.1,'low',fs=SR,output='sos'),(np.abs(x)>.006).astype(F)).clip(.05,1); lv=s_/np.sqrt(a_); ref=np.percentile(lv[lv>.01],70); x=x*np.clip((ref/np.maximum(lv,1e-4))**.62,.7,2.1); o=np.zeros(N); B_=[a for a,_ in TL.SEG]+[len(x)/SR]
    for (a,off),b in zip(TL.SEG,B_[1:]): q=x[int(a*SR):int(b*SR)].copy(); f=240; q[:f]*=np.linspace(0,1,f); q[-f:]*=np.linspace(1,0,f); i=int((a+off)*SR); m=min(len(q),N-i); o[i:i+m]+=q[:m]
    return o/np.abs(o).max()*.80
def master():
    MU,AM,FX,WET,WR=build(); v=voice(); hall=rev(WET.b,IR(3.2)); room=rev(WR.b,IR(.55,6500,.004,3)); vo=np.stack([v,v],1); vo=vo+rev(vo,IR(.8,5000,.010,5))*.045
    act=np.clip(lp((np.abs(v)>.012).astype(F),2.6,1),0,1); act=np.clip(sosfiltfilt(butter(1,2.2,'low',fs=SR,output='sos'),(act>.18).astype(F)),0,1)[:,None]
    T=89.52; tt_=np.arange(N)/SR; sil=1-np.interp(tt_,[90.9,91.45,91.95,92.05],[0,.93,.93,0])[:,None]
    m=(MU.b*.62+hall*.62)*(1-.52*act)*sil+(AM.b*.85)*(1-.42*act)*sil+(FX.b*.80+room*.7)*(1-.40*act)*np.maximum(sil,(tt_>=92.0)[:,None])
    b_=np.stack([sosfilt(butter(1,[380,3400],'band',fs=SR,output='sos'),m[:,c]) for c in(0,1)],1); m=(m-.50*act*b_)*(1-.22*act)
    x=m*.80+vo*1.12; x=hp(x.T,28).T; fade=np.interp(tt_,[0,.05,117.0,117.98],[0,1,1,0])[:,None]; x=np.tanh(x*fade*1.0)
    np.save('/tmp/claude-0/s/792872091202/scratchpad/stems.npy',np.stack([m,vo]).astype(np.float32)); return x
if __name__=='__main__':
    import wave; x=master(); w='/tmp/claude-0/s/792872091202/scratchpad/pre.wav'; y=(np.clip(x/np.abs(x).max()*.95,-1,1)*32767).astype(np.int16); f=wave.open(w,'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(y.tobytes()); f.close()
    import json,re; p=subprocess.run(['ffmpeg','-i',w,'-af','loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(p[p.rindex('{'):]); print({k:j[k] for k in('input_i','input_tp','input_lra')})
    subprocess.run(['ffmpeg','-y','-v','error','-i',w,'-af',f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar','48000',A+'mix.wav'],check=True)
