"""Every shot of the film: camera moves, relighting, flames, atmosphere. Runs identically for preview and final."""
import os,math,numpy as np,comp,sys
from comp import flick,ease,eio,out,ramp
S='/tmp/claude-0/s/792872091202/scratchpad/'; D=S+os.environ.get('PL','plates')+'/'
lerp=lambda a,b,u:a+(b-a)*u
def L3(a,b,u): return tuple(a[i]+(b[i]-a[i])*u for i in range(len(a)))
class X:
    """per-shot helper around the compositor"""
    def __init__(s,c): s.c=c; s.pt={}
    def p(s,k): return s.c.load(D+k+'.npz')
    def pts(s,n):
        if n not in s.pt: s.pt[n]={k:v for k,v in np.load(D+n+'_pts.npz').items()}
        return s.pt[n]
    def seq(s,name,pre,n,x,w,t,fmt='{}',path=None,**k):
        x=min(max(x,0),n-1); i=int(x); f=x-i; N=[f'{name}_{pre}{fmt.format(q)}' for q in(i,min(i+1,n-1))]
        if f<.02 or i+1>=n: s.c.layer(s.p(N[0]),w,t,**k)
        else: s.c.morph(s.p(N[0]),s.p(N[1]),D+N[0]+'.npz',D+N[1]+'.npz',f,w,t,pos=None if path is None else (path[i],path[i+1]),**k)
RS=np.random.RandomState(7); PR=RS.rand(600,8)
def motes(c,t,n=60,col=(1,.8,.5),I=.35,size=(.002,.007),v=(.01,.012),area=(-1,1,-1,1),kind=0,soft=.5,seed=0,tw=1.0):
    """floating dust / embers / fireflies in screen space"""
    q=np.roll(PR,seed*37,0)[:n]; x=area[0]+(area[1]-area[0])*((q[:,0]+t*v[0]*(.4+q[:,2])+.02*np.sin(t*(.5+q[:,3])+q[:,4]*6))%1); y=area[2]+(area[3]-area[2])*((q[:,1]+t*v[1]*(.4+q[:,5]))%1)
    ed=np.clip(np.minimum((y-area[2])/(area[3]-area[2]),(area[3]-y)/(area[3]-area[2]))*8,0,1); a=I*(1-tw*.6+tw*.6*np.sin(t*(1.2+3*q[:,3])+q[:,4]*6.3))*ed; sz=size[0]+(size[1]-size[0])*q[:,6]**2.5; c.sprites(np.stack([x,y,sz],1),np.c_[np.tile(col,(n,1)),np.maximum(a,0)],np.tile([soft,kind,0,1],(n,1)))
def bokeh(c,t,n=26,cols=((1,.62,.22),(1,.8,.5),(.9,.35,.15)),I=.10,size=(.02,.06),area=(-1,1,-.2,1),seed=1,v=(.004,.006)):
    q=np.roll(PR,seed*53,0)[:n]; x=area[0]+(area[1]-area[0])*((q[:,0]+t*v[0]*(q[:,2]-.5))%1); y=area[2]+(area[3]-area[2])*((q[:,1]+t*v[1]*q[:,3])%1); col=np.array(cols)[(q[:,4]*len(cols)).astype(int)]; c.sprites(np.stack([x,y,size[0]+(size[1]-size[0])*q[:,5]],1),np.c_[col,I*(.6+.4*np.sin(t*(.6+q[:,6]*1.5)+q[:,7]*6))*(.5+q[:,6])],np.tile([.18,1,0,1],(n,1)))
def leaves(c,t,n=14,col=((.75,.42,.10),(.55,.30,.08),(.80,.62,.18)),size=(.007,.016),v=(.10,-.13),area=(-1.2,1.2,-1.1,1.1),I=.95,seed=2,petal=False):
    q=np.roll(PR,seed*41,0)[:n]; x=area[0]+(area[1]-area[0])*((q[:,0]+t*v[0]*(.5+q[:,2])+.03*np.sin(t*(1.5+2*q[:,3])+q[:,4]*6))%1); y=area[2]+(area[3]-area[2])*((q[:,1]+t*v[1]*(.5+q[:,5]))%1); r=q[:,6]*6+t*(1.5+3*q[:,7])*np.sign(q[:,3]-.5); asp=np.abs(np.cos(t*(2+3*q[:,2])+q[:,4]*6))*.8+.2; co=np.array(col)[(q[:,7]*len(col)).astype(int)]*(.5+.5*asp[:,None]); c.sprites(np.stack([x,y,size[0]+(size[1]-size[0])*q[:,5]],1),np.c_[co,np.full(n,I)],np.stack([np.full(n,.5),np.full(n,2.),r,asp],1))
def embers(c,t,P0,n=70,I=2.2,h=1.6,w=.30,col=(1,.42,.10),size=.0032,seed=3):
    """sparks rising from a 3-D point"""
    q=np.roll(PR,seed*29,0)[:n]; life=(t*(.28+.5*q[:,0])+q[:,1])%1; z=life*h*(.5+q[:,2]); r=w*(.25+life*1.2); P=np.array(P0,float)[None]+np.stack([r*(q[:,3]-.5)*2+.10*np.sin(t*2.2+q[:,4]*9+z*4),r*(q[:,5]-.5),z],1); s=c.proj(P); a=I*np.clip((1-life)*2.2,0,1)*np.clip(life*9,0,1)*(.55+.45*np.sin(t*(9+9*q[:,6])+q[:,7]*6)); c.sprites(np.stack([s[:,0],s[:,1],size*(.5+q[:,6]*1.1)*np.clip(3.5/s[:,2],.5,3)],1),np.c_[np.tile(col,(n,1)),a],np.tile([.5,0,0,1],(n,1)))
def smoke(c,t,x,y,col=(.55,.55,.62),den=.35,w=.12,h=.9,seed=0,n=90):
    """incense: a wavering ribbon of soft puffs"""
    k=np.arange(n)/n; k=(k+t*.10)%1; xx=x+.05*np.sin(k*7-t*1.1+seed)*k*1.6+.03*np.sin(k*17-t*1.9+seed)*k; c.sprites(np.stack([xx,y+k*h,w*(.12+.9*k)],1),np.c_[np.tile(col,(n,1)),den*.045*np.sin(np.pi*k)**.8],np.tile([.5,0,0,1],(n,1)))
def lamps(c,P,h,t,seed=0,I=1.35,g=.5):
    P=np.atleast_2d(P); q=c.proj(P)
    for i,p in enumerate(P):
        if q[i,2]<.05 or abs(q[i,0])>1.4: continue
        f=flick(t,seed+i*1.3,.16); c.glow([p+np.array([0,0,h*.45])],h*3.6,(1,.50,.16),g*.42*f); c.flame([p],h*(.92+.12*f),t+i*.37,seed+i,False,I)
def firerow(c,t,h=.75,I=.6,n=9,base=-1.18,seed=0,w=.30,tint=(1,1,1)):
    """wall of fire along the bottom of the frame (screen space, bases always below the frame)"""
    if I<.01: return
    for i in range(n):
        x=-1.15+2.3*(i+.5)/n+.05*math.sin(i*5.1+seed); hh=h*(.72+.42*abs(math.sin(i*2.3+seed*1.7)))*(1+.08*math.sin(t*2.1+i)); c.cur.use(); c.over(); c.u('fl',box=(x,base,w*(1+.25*math.sin(i*3.3)),hh),asp=c.asp,t=float(t+i*2.3),seed=float(seed+i*1.9),big=1.0,I=float(I),tint=tint,rr=(1.,0.)); c.V['fl'].render(5)
FK=lambda t,s=0,a=.12:flick(t,s,a)
NIGHT=dict(top=(.006,.012,.04),mid=(.03,.045,.10),bot=(.02,.03,.06),cl1=(.10,.13,.24),cl2=(.02,.03,.07))
DAY=dict(top=(.10,.26,.62),mid=(.62,.72,.80),bot=(.80,.78,.66),cl1=(1.25,1.12,.95),cl2=(.50,.60,.76))
GOLD=dict(top=(.14,.24,.52),mid=(1.25,.62,.26),bot=(1.0,.55,.28),cl1=(1.6,.85,.42),cl2=(.42,.32,.46))
DUSK=dict(top=(.025,.04,.15),mid=(.62,.22,.16),bot=(.35,.14,.12),cl1=(.85,.32,.20),cl2=(.10,.08,.20))
# =====================================================================  1
def s1a(x,t,u,d):
    c=x.c; p=x.p('s1a_mid'); z=-1.05*eio(u*.96)-.10*u; k=.010*math.sin(t*1.7)*(1-u); c.setcam(p,(-.18*ease(u)+k*.3,.02*math.sin(t*2.1)-.10*ease(u),z),(1.2*ease(u),-1.0*ease(u),0),1.0+.18*eio(u)); fk=FK(t,1,.10)*(1 if not(1.55<t<1.63 or 1.72<t<1.77) else .35)
    c.sky(t,**NIGHT,hor=.46,cloud=.85,stars=1.1,moon=(.235,.905,.028,0),moonc=(.62,.68,.85)); fog=(.030,.042,.085,.88); w=dict(amb=1.1,moon=1.2,lamp=fk,head=1,rim=0,emit=.5)
    c.layer(p,w,t,sway=(.0035,1.1,1),fog=fog,fogr=(9,26)); c.glow([(1.70,7.2,4.80)],.9,(1,.55,.18),.55*fk); c.glow([(1.70,7.2,4.75)],2.6,(1,.45,.12),.10*fk)
    vis=1-ramp(t,1.35,2.35); bl=9*ramp(t,1.4,2.3)
    if vis>0: c.layer(x.p('s1a_old'),dict(amb=1,moon=1,lamp=fk,head=.9),t,op=vis**1.4,blur=bl,fog=fog,fogr=(9,26),off=(0,.05*ramp(t,1.3,2.4),0))
    m=ramp(t,1.25,1.9)*(1-ramp(t,2.3,3.2))
    if m>0:       # the old man dissolves into lamp-lit mist
        q=PR[:260]; g=ramp(t,1.3,3.1); P=np.stack([-.35+(q[:,0]-.5)*(.5+1.6*g*q[:,3]),np.full(260,9.),.1+1.5*q[:,1]+1.1*g*q[:,2]],1); s=c.proj(P); c.sprites(np.stack([s[:,0],s[:,1],( .0011+.0030*q[:,4]**2)],1),np.c_[np.tile((1,.70,.36),(260,1)),.60*m*(.5+.5*np.sin(t*6+q[:,5]*9))],np.tile([.5,0,0,1],(260,1)))
    c.fog(t,(.055,.062,.095),.50+.35*m,(.30,.38,.44,.60),2.2,.05)
    c.layer(x.p('s1a_bag'),dict(amb=1,moon=1.1,lamp=fk,head=.62,magic=.10+.55*ramp(t,2.0,3.2)),t); c.layer(x.p('s1a_hero'),dict(amb=1.1,moon=1.1,lamp=fk,head=1,rim=1.1,emit=.7),t,blur=5*ramp(t,2.1,3.1)); c.layer(x.p('s1a_fg'),dict(amb=1,moon=1,lamp=1,rim=.6),t,blur=13,sway=(.012,1.3,1)); motes(c,t,30,(.7,.8,1),.10,(.0015,.004)); return dict(vig=.62,bloom=.5,fade=.42+.58*ease(t/.35),sat=1.02)
def s1b(x,t,u,d):
    c=x.c; p=x.p('s1b_gr'); c.setcam(p,(.03*(1-u),-.02*u,-.05-.24*eio(u)),(-1.0*u,0,.8*(1-u)),1.06); c.sky(t,**NIGHT,hor=.80,cloud=.5); o=eio(min(t/1.45,1)); g=ramp(t,.25,1.7); fk=FK(t,3,.10); fog=(.030,.042,.085,.8)
    c.layer(p,dict(amb=1.2,moon=1.2,lamp=1.1,front=.8,inner=.8*g),t,blur=6,fog=fog,fogr=(4,9)); c.glow([(0,.1,.28)],.55,(1,.55,.18),.16*g*fk)
    x.seq('s1b','b',14,o*13,dict(amb=1.2,moon=1.1,lamp=1,front=1.0,inner=1.35*g*fk),t,fmt='{:02d}')
    c.rays(t,(.5,.60),(0,-1),(1,.62,.24),.55*g,1.1,9,.42,3) if 0 else c.rays(t,(.5,.50),(0,1),(1,.60,.22),.24*g,.75,11,.40,3); c.glow([(0,.10,.30)],.24,(1,.60,.24),.13*g*fk); motes(c,t,70,(1,.72,.34),.95*g,(.0015,.0055),(.01,.10),(-.6,.6,-.35,.9)); return dict(bloom=.65+.2*g,vig=.68)
def eyes(c,P,I,t,r=.05,col=(1,.06,.02)):
    for i,p in enumerate(P): c.glow([p],r,col,I*(.9+.1*math.sin(t*9+i))); c.glow([p],r*.35,(1,.5,.25),I*.8)
def s1c(x,t,u,d):
    c=x.c; p=x.p('s1c_idol'); c.setcam(p,(.012*(1-u),.004,-.055*out(u)),(0,0,0),1.12); g=ramp(t,.05,.55); fk=FK(t,5,.08); c.sky(t,top=(.012,.014,.035),mid=(.035,.03,.05),bot=(.10,.05,.03),hor=.2,cloud=0); bokeh(c,t,18,I=.08); c.layer(x.p('s1c_bag'),dict(key=.55,inner=1.6*g,rim=.6,rim2=.8,amb=.8),t,blur=10); c.layer(p,dict(key=.55+.55*g,inner=1.5*g*fk,rim=1.3,rim2=1.5,amb=.55),t); E=[(-.0128,-.0345,.2768),(.0128,-.0345,.2768)]; eyes(c,E,.8*ramp(t,.30,.55),t,.0060); motes(c,t,40,(1,.72,.34),.8,(.002,.007),(.02,.10)); return dict(bloom=.7,vig=.6,flash=.20*math.exp(-((t-.42)/.07)**2),flashc=(1,.75,.4))
# =====================================================================  2
def s2a(x,t,u,d):
    c=x.c; p=x.p('s2a_temple'); e=eio(u); q=x.pts('s2a'); c.setcam(p,(-.22+.22*e,-.62+1.55*e,.10-.55*e),(-15.6+6.0*e,-1.2*(1-e),0),1.12-.07*e); fk=FK(t,2,.14); c.sky(t,**DUSK,hor=.05+.25*e,cloud=.8,stars=.5,scale=1.8,speed=.012); fog=(.22,.09,.085,.55); c.layer(p,dict(amb=1.15,dusk=1.0,lamp=.78,gate=.70*FK(t,8,.06),fire=.5*fk),t,fog=fog,fogr=(14,40),sway=(.002,1,1))
    B=c.proj(q['bulbs']); n=len(B); tw=.75+.25*np.sin(t*2.2+np.arange(n)*1.9); c.sprites(np.stack([B[:,0],B[:,1],np.full(n,.0085)],1),np.c_[np.tile((1,.70,.32),(n,1)),.85*tw],np.tile([.5,0,0,1],(n,1))); c.glow([(0,.4,1.9)],1.9,(1,.55,.20),.35)
    c.fog(t,(.16,.09,.08),.35,(.28,.36,.44,.60),2.0,.04); c.layer(x.p('s2a_people'),dict(amb=1.1,dusk=1.1,lamp=.8,gate=1.3,fire=1.2*fk),t); c.layer(x.p('s2a_homa'),dict(amb=1,dusk=1,lamp=.6,gate=.8,fire=1.15*fk,emit=.8*fk),t); f=q['homa'][0]; c.glow([f+np.array([0,0,.5])],1.5,(1,.40,.10),.34*fk); 
    for i,(dx,h) in enumerate(((-.12,.66),(.12,.72),(0,.98))): c.flame([f+np.array([dx,0,-.03])],h*(.9+.15*fk),t+i*3.1,i*2.7,True,.62)
    lamps(c,q['diya'],.06,t,4); embers(c,t,f+np.array([0,0,.35]),90,2.0,2.6,.34); smoke(c,t,c.proj([f+np.array([0,0,1.1])])[0,0],c.proj([f+np.array([0,0,1.1])])[0,1],(.26,.18,.17),.42,.30,.9)
    c.layer(x.p('s2a_fg'),dict(amb=1.1,dusk=1.2,lamp=.5,fire=1.35*fk),t,blur=3+9*ramp(u,.35,.9)); lamps(c,q['kuthu'],.055,t,9); return dict(bloom=.6,vig=.55,sat=1.05)
def sanct(x,n,t,cam,rot,zoom,k=1.0,dev=0,blurb=0,godw=1.0,fgblur=0,key=1.0,off=None,dop=1.0,lit=1.0):
    c=x.c; p=x.p(n+'_back'); q=x.pts(n); c.setcam(p,cam,rot,zoom); fl,fr=FK(t,1,.12)*lit,FK(t,6,.12)*lit; W=dict(amb=1.1,lampL=1.1*fl,lampR=1.1*fr,key=.9*key,rim=.9*lit); c.layer(p,W,t,blur=blurb); c.fog(t,(.12,.065,.035),.32*lit,(.1,.3,.7,.95),1.8,.03); c.layer(x.p(n+'_god'),dict(amb=1.3,lampL=1.25*fl*godw,lampR=1.25*fr*godw,key=1.15*godw*key,rim=1.35*lit),t); c.layer(x.p(n+'_fg'),dict(amb=1,lampL=1.1*fl,lampR=1.1*fr,key=.9*key,rim=lit),t,blur=fgblur)
    if lit>.05: lamps(c,q['kuthu'],.075,t,1,1.35*lit,.5*lit); lamps(c,q['hang'],.055,t,20,1.25*lit,.5*lit); lamps(c,q['diya'],.055,t,30,1.3*lit,.5*lit)
    return W,q
def s2b(x,t,u,d):
    c=x.c; e=ease(u); W,q=sanct(x,'s2b',t,(.10-.10*e,.02,-.12-1.15*e),(-.8*e,0,0),1.05); smoke(c,t,.34,-.35,(.40,.32,.28),.6,.10,1.1,1); smoke(c,t,-.30,-.36,(.40,.32,.28),.5,.10,1.1,4); c.rays(t,(.5,.86),(0,-1),(1,.62,.30),.16,.55,9,.8); motes(c,t,46,(1,.75,.4),.35,(.0015,.005),(.006,.02)); c.layer(x.p('s2b_dev'),dict(amb=.9,lampL=1.2*W['lampL'],lampR=1.2*W['lampR'],key=.5,rim=1.1),t,blur=8+6*e); return dict(bloom=.62,vig=.60)
# =====================================================================  3
def s3a(x,t,u,d):
    c=x.c; p=x.p('s3a_mid'); e=ease(u*.9+.05); c.setcam(p,(.42-.55*e,.05*math.sin(t*.9),.10-1.25*e),(-1.0+1.5*e,1.6-2.2*e,0),1.05); c.sky(t,**DAY,hor=.42,cloud=.75,scale=1.6); sw=(.0055,1.25,1); c.layer(p,dict(amb=1.0,sun=.92+.06*math.sin(t*.7),fill=.9),t,sway=sw,swr=(-.35,1),fog=(.78,.70,.52,.62),fogr=(9,26)); c.fog(t,(.85,.72,.45),.20,(.25,.38,.50,.68),1.6,.03); c.rays(t,(.94,1.06),(-.55,-1),(1,.84,.52),.62,.55,10,1.25,2); leaves(c,t,9,v=(-.05,-.09)); motes(c,t,60,(1,.9,.6),.55,(.0015,.006),(.012,-.01)); c.layer(x.p('s3a_fgL'),dict(amb=.8,sun=.75,fill=.8),t,blur=9,sway=(.010,1.5,1),off=(-.55*e,0,0)); c.layer(x.p('s3a_fgR'),dict(amb=.9,sun=.85,fill=.9),t,blur=4+7*e,sway=(.012,1.7,1),off=(.42*e,.10*e,0)); return dict(bloom=.45,vig=.42,sat=1.04,expo=.95)
def s3b(x,t,u,d):
    c=x.c; p=x.p('s3b_mid'); e=ease(u); q=x.pts('s3b'); c.setcam(p,(-.28+.36*e,.22-.18*e,-.05-.75*e),(-1.5+.5*e,-1.2+1.6*e,0),1.06); c.sky(t,**DAY,hor=.40,cloud=.6); fog=(.78,.70,.50,.60); c.layer(p,dict(amb=1,sun=.85,fill=.8),t,blur=4,sway=(.004,1.2,1),swr=(-.2,1),fog=fog,fogr=(8,22)); c.layer(x.p('s3b_tree'),dict(amb=1.1,sun=.95,fill=1.0,lamp=1),t,sway=(.0045,1.15,1),swr=(.15,1.2)); c.rays(t,(.12,1.05),(.45,-1),(1,.84,.50),.62,.5,11,1.2,4); f=FK(t,2); c.layer(x.p('s3b_shr'),dict(amb=1.1,sun=.95,fill=1.05,lamp=1.2*f),t); lamps(c,q['diya']+np.array([0,-.056,.022]),.055,t,3); smoke(c,t,.12,-.28,(.7,.68,.6),.5,.09,.8,2); leaves(c,t,7,v=(.04,-.10),seed=5); motes(c,t,50,(1,.9,.6),.5,(.0015,.006),(.010,-.012)); c.layer(x.p('s3b_fg'),dict(amb=.9,sun=.8,fill=.8),t,blur=11,sway=(.012,1.6,1),off=(-.18*e,0,0)); return dict(bloom=.45,vig=.48,expo=.95)
def s3c(x,t,u,d):
    c=x.c; p=x.p('s3c_mid'); e=ease(u); q=x.pts('s3c'); c.setcam(p,(-.50+.62*e,.03,.02-.42*e),(-.4,1.2-1.9*e,0),1.07); c.sky(t,**DAY,hor=.42,cloud=.7); c.layer(p,dict(amb=1,sun=.88,fill=.85),t,blur=4,sway=(.004,1.2,1),swr=(-.2,1),fog=(.78,.70,.50,.60),fogr=(8,22)); f=FK(t,2); c.layer(x.p('s3c_shr'),dict(amb=1,sun=.92,fill=1,lamp=1.3*f),t); lamps(c,q['diya']+np.array([0,-.056,.03]),.05,t,3); c.rays(t,(.05,1.05),(.5,-1),(1,.84,.50),.45,.5,11,1.2,6); w=dict(amb=1,sun=.92,fill=1.0,lamp=1); c.layer(x.p('s3c_lady'),w,t,sway=(.0012,1.1,.5)); c.layer(x.p('s3c_sell'),w,t); c.layer(x.p('s3c_ppl'),w,t,sway=(.0014,1.0,.5)); leaves(c,t,8,v=(-.05,-.10),seed=6); motes(c,t,50,(1,.9,.6),.45,(.0015,.006),(.010,-.012)); return dict(bloom=.42,vig=.45,expo=.95)
# =====================================================================  4
def s4a(x,t,u,d):
    c=x.c; p=x.p('s4a_t'); e=ease(u); c.setcam(p,(-.05+.06*e,.03-.03*e,-.02-.10*e),(0,0,2.2-2.6*e),1.06); dm=1-.42*ramp(u,.55,1); c.begin(c.H.index(c.cur)); W=dict(amb=1.1,sun=.80*dm,fill=1.2); c.layer(p,W,t); c.layer(x.p('s4a_p'),W,t); c.rays(t,(.78,1.05),(-.3,-1),(1,.72,.40),.20*dm,.45,8,1.1,3); motes(c,t,46,(1,.8,.5),.35*dm,(.0015,.006),(.012,-.008)); return dict(bloom=.4,vig=.68,sat=.94)
def s4b(x,t,u,d):
    c=x.c; p=x.p('s4b_mid'); e=ease(u); q=x.pts('s4b'); c.setcam(p,(-.35+.15*e,.05+.12*e,-1.05+1.10*e),(-.5,.9-.6*e,0),1.06); dk=1-.30*e; c.sky(t,top=(.05,.08,.18),mid=(.52,.36,.32),bot=(.3,.22,.2),cl1=(.55,.42,.38),cl2=(.13,.14,.22),hor=.42,cloud=1.0,speed=.03,scale=1.7); fog=(.30,.24,.24,.72); c.layer(p,dict(amb=1.05*dk,sun=.95*dk,fill=.8*dk,lamp=(1.25-.95*e)*FK(t,2,.35)),t,sway=(.010,1.9,1),swr=(-.4,1),fog=fog,fogr=(7,20)); lamps(c,q['diya']+np.array([0,-.056,.03]),.05*(1-.6*e),t,3,1.2*(1-.75*e),.5*(1-.7*e)); g=ease(max(t-.2,0)/3.4)**1.3; off=(1.0*g*.55,0,-15*g); c.layer(x.p('s4b_car'),dict(amb=1.1,sun=1,fill=1,emit=1.1),t,off=off,fog=fog,fogr=(7,20)); T=q['tail'].copy(); M=np.linalg.inv(c.M)[:3,:3]; T=T+(M@np.array(off)); T[:,1]-=4.12; c.glow(T,.30,(1,.10,.04),.85); c.fog(t,(.34,.24,.20),.35+.25*(1-e),(.24,.33,.42,.60),2.4,.16); leaves(c,t,22,v=(.30,-.10),size=(.006,.014)); motes(c,t,60,(.8,.7,.6),.25,(.001,.004),(.12,.004)); c.layer(x.p('s4b_fg'),dict(amb=.8,sun=.7,fill=.7),t,blur=10,sway=(.03,2.3,1)); return dict(bloom=.45,vig=.60,sat=.80,con=1.05)
def s4c(x,t,u,d):
    c=x.c; p=x.p('s4c_house'); e=ease(u); q=x.pts('s4c'); c.setcam(p,(.10-.10*e,.0,-.10-1.05*e),(0,-.5+.5*e,0),1.06); c.sky(t,**NIGHT,hor=.5,cloud=.9,stars=.9); f=FK(t,4,.09); c.layer(x.p('s4c_in'),dict(amb=1,room=.62*f),t); c.layer(x.p('s4c_fam'),dict(amb=.7,room=.55*f,moon=.4),t,sway=(.0012,.9,.5)); c.fog(t,(.40,.22,.08),.16,(.2,.4,.6,.8),2,.03); c.layer(p,dict(amb=1.9,moon=2.5,room=f,lamp=1.25*FK(t,7,.2)),t); c.layer(x.p('s4c_por'),dict(amb=1.6,moon=1.9,room=f,lamp=1.5*FK(t,7,.2)),t,blur=2); lamps(c,q['diya'],.055,t,5); c.fog(t,(.05,.065,.11),.45,(-.2,-.05,.12,.34),2.2,.06); leaves(c,t,10,v=(.22,-.10),col=((.10,.10,.12),(.14,.11,.10))); return dict(bloom=.6,vig=.62,sat=.95)
# =====================================================================  5
def s5a(x,t,u,d):
    c=x.c; p=x.p('s5a_t'); q=x.pts('s5a'); e=ease(u); c.setcam(p,(0,0,.03-.12*e),(0,0,-5+9*e),1.12); f,g=FK(t,1,.14),FK(t,9,.14); W=dict(amb=1,lamp=1.15*f,lamp2=1.1*g,key=1.0); st=2.6+5.4*min(t/1.0,1)**.75; c.layer(x.p('s5a_t0'),W,t); c.layer(p,W,t,op=ramp(st,3.5,8)); x.seq('s5a','k',9,st,W,t,path=q['sh'].reshape(9,-1,3)); lamps(c,q['kuthu'],.030,t,2,1.2,.45); lamps(c,q['diya'],.030,t,8,1.2,.45); motes(c,t,30,(1,.8,.5),.35,(.0015,.005),(.01,.01)); return dict(bloom=.5,vig=.66)
def s5b(x,t,u,d):
    c=x.c; p=x.p('s5b_lamp'); q=x.pts('s5b'); e=ease(u); c.sky(t,top=(.012,.010,.018),mid=(.05,.026,.018),bot=(.03,.014,.010),hor=.35,cloud=0); c.setcam(p,(0,0,0),(0,0,0),1.0); bokeh(c,t,22,I=.09); g=ramp(t,2.35,3.4)
    if g>0:    # "build a temple": the tower appears in the lamp glow
        r=x.p('s2a_temple'); c.setcam(r,(0,.9,-4.2+.6*u),(1,0,0),1.0); f=.75*g; c.layer(r,dict(lamp=.9,gate=1.2,amb=.10,dusk=.10),t,op=.55*g,blur=5-3*g,tint=(1,.72,.36)); c.fog(t,(.06,.03,.018),.95,(-.1,0,.34,.62),1.6,.05)
    c.setcam(p,(.02-.03*e,.015-.012*e,.02-.10*e),(-.5-3.6*e,0,0),1.03); f=FK(t,2,.13); c.layer(x.p('s5b_man'),dict(amb=1.2,rim=1.2,rim2=.8),t,blur=13+5*e,op=1-.85*g,off=(-.10*e,0,0)); smoke(c,t,-.38,-.2,(.35,.28,.25),.6,.13,1.1,3); c.layer(p,dict(amb=1,lamp=.85*f,rim=1.2,rim2=1.0),t); lamps(c,q['kuthu'],.070,t,2,1.3,.36); motes(c,t,40,(1,.72,.36),.5,(.0015,.006),(.004,.03)); return dict(bloom=.72,vig=.62)
def s5c(x,t,u,d):
    c=x.c; p=x.p('s5c_mid'); e=ease(u); q=x.pts('s5c'); c.setcam(p,(-.10+.18*e,.03-.04*e,.02-.42*e),(-.3,.7-1.0*e,0),1.07); c.sky(t,**DAY,hor=.60,cloud=.6); c.layer(p,dict(amb=1,sun=.85,fill=.85),t,blur=4,sway=(.004,1.2,1),swr=(-.1,1),fog=(.80,.66,.44,.58),fogr=(7,20)); f=FK(t,2); c.layer(x.p('s5c_shr'),dict(amb=1,sun=.9,fill=1.05,lamp=1.3*f),t); lamps(c,q['diya']+np.array([0,-.056,.022]),.05,t,3); c.rays(t,(.02,1.05),(.55,-1),(1,.82,.48),.40,.5,11,1.2,8); c.layer(x.p('s5c_boy'),dict(amb=1.05,sun=.95,fill=1.0,lamp=1),t,sway=(.0016,1.1,.5)); smoke(c,t,-.22,-.05,(.7,.66,.58),.5,.09,.7,2)
    h=q['hands'][0]; n=26; v=PR[60:60+n]; T0=.7+1.6*v[:,0]; a=np.clip(t-T0,0,1.2); P=h[None]+np.stack([(v[:,1]-.5)*.16-.22*a*(.6+v[:,2]*.6)*.4,.10+.62*a*(.5+v[:,3]*.6),.02-2.0*a*a*.62-.05*a],1); land=P[:,2]<.40; P[land,2]=.40; s=c.proj(P); on=(t>T0); r=v[:,4]*6+a*7*(v[:,5]-.3); co=np.where(v[:,6:7]<.5,np.array([[.80,.02,.05]]),np.array([[1.,.42,.02]])); c.sprites(np.stack([s[:,0],s[:,1],.0105+.006*v[:,7]],1),np.c_[co,on*1.0],np.stack([np.full(n,.5),np.full(n,2.),r,.5+.4*np.abs(np.cos(a*9+v[:,5]*6))],1)); motes(c,t,40,(1,.9,.6),.45,(.0015,.006),(.010,-.012)); return dict(bloom=.48,vig=.50,expo=.95)
# =====================================================================  6
def s6a(x,t,u,d):
    c=x.c; p=x.p('s6a_mid'); e=ease(u); c.setcam(p,(-.18+.22*e,.0,.0-.45*e),(0,.4-.5*e,0),1.10); c.sky(t,**GOLD,hor=.40,cloud=.8,moon=(.42,.52,.045,0),moonc=(3.2,2.2,1.0),scale=1.5); fog=(1.0,.56,.26,.72); c.layer(p,dict(amb=.95,sun=.95,fill=.8),t,sway=(.004,1.2,1),swr=(-.1,1),fog=fog,fogr=(9,26)); c.rays(t,(.42,.60),(0,-1),(1,.66,.30),.35,1.6,12,.8,2); w=dict(amb=1.05,sun=1.05,fill=1.1,emit=.6); h=out(min(t/1.35,1)); c.layer(x.p('s6a_hero'),w,t,off=(-3.6*(1-h),.004*math.sin(t*21)*(1-.7*h),0)); w2=dict(amb=1.05,sun=1.05,fill=1.1); c.layer(x.p('s6a_body'),w2,t,sway=(.0012,1,.5)); x.seq('s6a','a',20,19*ease(ease((t-.25)/.85)),w2,t); c.fog(t,(.95,.55,.28),.30*(1-h)+.10,(.26,.32,.36,.44),3.0,.10); motes(c,t,60,(1,.8,.5),.55,(.0015,.006),(.02,.006)); leaves(c,t,6,v=(.06,-.09),seed=8); return dict(bloom=.55,vig=.46,sat=1.02,expo=.95)
def s6b(x,t,u,d):
    c=x.c; p=x.p('s6b_mid'); e=ease(u); q=x.pts('s6b'); c.setcam(p,(-.30+.42*e,.0,.05-1.25*e),(0,.8-1.2*e,0),1.07); c.sky(t,**GOLD,hor=.36,cloud=.9,scale=1.6); c.layer(p,dict(amb=1,sun=1,fill=.9,bag=.6+.6*e),t,sway=(.003,1.2,1),swr=(.1,1),fog=(.7,.42,.28,.5),fogr=(10,26)); c.layer(x.p('s6b_bag'),dict(amb=1.05,sun=1,fill=1,bag=.8+.7*e),t); c.glow(q['bag'],.42,(1,.62,.28),.12*e); c.layer(x.p('s6b_hero'),dict(amb=1,sun=1.05,fill=1,emit=.7),t,blur=7*ease((u-.35)/.5),off=(-.9*ease((u-.42)/.58),0,.25*e)); leaves(c,t,14,v=(.14,-.10),seed=3); motes(c,t,50,(1,.8,.5),.40,(.0015,.005),(.03,.004)); return dict(bloom=.45,vig=.54)
def s6c(x,t,u,d):
    c=x.c; p=x.p('s6c_mid'); e=ease(u); q=x.pts('s6c'); c.setcam(p,(.03-.03*e,-.030,.0-.16*e),(0,0,0),1.10); f=FK(t,3); o=ease((t-.25)/1.5); W=dict(amb=1.1,key=1.05,rim=1.1,lamp=1.2*f,inner=1.9*o); c.begin(c.H.index(c.cur)); c.layer(p,W,t,blur=8); lamps(c,q['k'],.045,t,3); c.layer(x.p('s6c_mom'),W,t,blur=5); c.layer(x.p('s6c_tab'),W,t); c.glow([(0,.12,.30)],.26,(1,.60,.24),.30*o); c.rays(t,(.5,.42),(0,1),(1,.62,.24),.40*o,.8,10,.42,3); x.seq('s6c','b',22,21*ease(o),{**W,'key':1.05+.55*o,'rim':1.1+.5*o,'inner':2.5*o},t); motes(c,t,46,(1,.74,.4),.7*o,(.0015,.005),(.01,.07),(-.8,.8,-.4,.9)); return dict(bloom=.6,vig=.60)
def s6d(x,t,u,d):
    c=x.c; p=x.p('s6d_mid'); e=ease(u); q=x.pts('s6d'); c.setcam(p,(-.012+.030*e,.010+.034*e,.02-.16*e),(0,-.25+.45*e,0),1.03); f=FK(t,3,.08); g=ramp(t,0,.8); W=dict(amb=1.0,key=.9+.3*g,inner=1.1*g*f,rim=1.2,lamp=.22*f); c.begin(c.H.index(c.cur)); c.layer(p,W,t,blur=12); lamps(c,q['k'],.045,t,3); bokeh(c,t,14,I=.06); c.layer(x.p('s6d_fam'),{**W,'key':.8},t,blur=11-2*e); c.glow([q['head'][0]+np.array([0,.12,0])],.34,(1,.56,.20),.42*g*f); c.rays(t,(.5,.57),(0,1),(1,.62,.24),.30*g,2.2,14,.5,5); c.layer(x.p('s6d_idol'),{**W,'key':1.0+.35*g,'rim':1.5},t); lamps(c,q['diya'],.034,t,7,1.2,.14); eyes(c,q['eyes'],.75*ramp(t,1.3,1.7),t,.010); smoke(c,t,.42,-.55,(.5,.42,.36),.55,.08,1.0,2); motes(c,t,60,(1,.74,.4),.8,(.0015,.006),(.006,.045)); return dict(bloom=.66,vig=.58,flash=.10*math.exp(-((t-1.5)/.12)**2),flashc=(1,.7,.4))
# =====================================================================  7
def s7a0(x,t,u,d):
    c=x.c; p=x.p('s7a0_mid'); e=ease(u); q=x.pts('s7a0'); c.setcam(p,(-.38+.55*e,.02,.0-.62*e),(0,1.4-2.0*e,0),1.07); f=FK(t,3); c.begin(c.H.index(c.cur)); c.layer(p,dict(amb=1.5,gate=.42,lamp=1.2*f,key=1.4,emit=.25),t); lamps(c,q['k'],.075,t,3); c.glow([(0,4.6,1.5)],1.5,(1,.62,.26),.13); c.rays(t,(.5,.60),(0,-1),(1,.66,.30),.34,.9,9,.62,4); c.layer(x.p('s7a0_priest'),dict(amb=1.2,gate=1.0,lamp=1.3*f,key=.7),t,sway=(.004,2.2,.4)); c.fog(t,(.40,.24,.12),.30,(.18,.32,.44,.62),2,.05); c.layer(x.p('s7a0_fam'),dict(amb=1.4,gate=1.2,lamp=1.2*f,key=1.4),t,sway=(.0014,1,.5)); motes(c,t,50,(1,.8,.5),.45,(.0015,.006),(.012,.006)); return dict(bloom=.6,vig=.60)
def s7a(x,t,u,d):
    c=x.c; p=x.p('s7a_room'); q=x.pts('s7a'); e=ease(u); c.setcam(p,(.06-.08*e,.01,.02-.20*e),(0,-.6+.7*e,0),1.06); ph=t/d*3; f=FK(t,2); D_=.5+.5*math.cos(ph*2*math.pi); D_=ease(D_); N_=1-D_; W=dict(amb=.85+.55*D_,day=1.35*D_,night=2.3*N_,lamp=(.4+1.0*N_)*f,rim=.8+.4*N_); c.begin(c.H.index(c.cur)); c.layer(p,W,t); lamps(c,q['k'],.045,t,4,1.3*(.5+.5*N_)); sx=1.35*math.sin(ph*2*math.pi); c.rays(t,(.02,1.0),(.75+.25*sx,-1),(1,.88,.62),.42*D_,.42,9,1.1,2); c.layer(x.p('s7a_bowl'),W,t); w=q['water']; s=c.proj(w); pr=x.p('s7a_water'); 
    M=np.linalg.inv(pr.M); a=(M[:3,:3]@w.T).T+M[:3,3]; uv=np.stack([(a[:,0]*pr.K[0]/-a[:,2]+1)/2,(1-a[:,1]*pr.K[1]/-a[:,2])/2],1); rip=(uv[0,0],(uv[2,1]+uv[3,1])/2,abs(uv[1,0]-uv[0,0]),.030); c.layer(pr,{k:v*1.15 for k,v in W.items()},t,rip=rip,ripp=(0,0,abs(uv[2,1]-uv[3,1])/2/abs(uv[1,0]-uv[0,0])))
    n=26; v=PR[200:200+n]; an=v[:,0]*6.28; r=np.sqrt(v[:,1])*.29; P=np.stack([r*np.cos(an),r*np.sin(an),np.full(n,.169)],1); g=c.proj(P); tw=np.maximum(np.sin(t*(2+3*v[:,2])+v[:,3]*6.3),0)**6; c.sprites(np.stack([g[:,0],g[:,1],.004+.004*v[:,4]],1),np.c_[np.tile((1,.92,.78) if D_>.5 else (.6,.75,1),(n,1)),.9*tw],np.tile([.5,0,0,2.4],(n,1))); c.layer(x.p('s7a_idol'),{**W,'amb':1.35,'day':2.2*D_,'night':3.4*N_,'rim':2.0},t); c.layer(x.p('s7a_pet'),W,t,off=(.004*math.sin(t*1.1),0,.003*math.cos(t*.9))); motes(c,t,34,(1,.9,.7),.35,(.0015,.005),(.008,.006)); return dict(bloom=.5,vig=.56,sat=1.0)
def s7b(x,t,u,d):
    c=x.c; p=x.p('s7b_t'); e=ease((t-1.0)/2.6); c.setcam(p,(.0+.125*e,-.02+.035*e,.02-.34*e),(0,0,-2.5+3.2*e),1.08); c.begin(c.H.index(c.cur)); W=dict(amb=1.05,key=.95-.25*e,fill=1,spot=.25+1.0*e); c.layer(p,W,t); x.seq('s7b','k',18,17*ease((t-.15)/1.15),W,t); c.rays(t,(.05,1.05),(.5,-1),(1,.78,.46),.26,.5,8,1.1,2); motes(c,t,40,(1,.85,.6),.4,(.0015,.006),(.012,-.006)); return dict(bloom=.38,vig=.62)
def s7c(x,t,u,d):
    c=x.c; b=x.p('s7d_bg'); p=x.p('s7c_train'); c.setcam(p,(-.25+.5*u,.05+.012*math.sin(t*13)*.5,-.15-.25*u),(0,0,.12*math.sin(t*6.1)),1.05); c.sky(t,**DAY,hor=.52,cloud=.8,speed=.05,scale=1.3); sx=9-8.5*t; c.layer(b,dict(amb=1,sun=.95),t,sway=(.0015,1.5,1),swr=(.0,1),off=(sx,0,0),fog=(.80,.76,.62,.62),fogr=(24,60),blur=1.5); J=.010*math.sin(t*15)+.006*math.sin(t*23+1); c.layer(p,dict(amb=1.05,sun=1.0,**{'in':1.2},emit=.6),t,off=(-.45+.55*t,J,0)); c.rays(t,(.02,1.05),(.55,-1),(1,.88,.56),.16,.5,10,1.2,3)
    for k in range(2): c.layer(x.p('s7d_nr'),dict(amb=.8,sun=.8),t,off=(((11-15*t+k*19)%38)-19,-.25,0),blur=13)
    motes(c,t,30,(1,.92,.7),.35,(.0015,.005),(-.5,.01)); return dict(bloom=.45,vig=.45,expo=.95)
# =====================================================================  8
def guruW(t): f=FK(t,3); return dict(amb=1.15,lamp=1.15*f,key=.95,rim=1.15,magic=1.0*FK(t,8,.2)),f
def s8a(x,t,u,d):
    c=x.c; p=x.p('s8a_back'); q=x.pts('s8a'); e=ease(u); c.setcam(p,(.12-.12*e,.0,.0-.95*e),(0,-.5+.5*e,0),1.06); W,f=guruW(t); c.begin(c.H.index(c.cur)); c.layer(p,W,t); lamps(c,q['k'],.075,t,3); lamps(c,q['h'],.05,t,13); c.layer(x.p('s8a_guru'),{**W,'key':1.15},t,sway=(.0010,.9,.5)); smoke(c,t,.36,-.1,(.42,.34,.28),.55,.09,.9,2); c.glow([(0,-1.02,.28)],.42,(1,.50,.18),.30*W['magic']); c.layer(x.p('s8a_cov'),W,t); c.layer(x.p('s8a_fam'),dict(amb=.42,key=.10,lamp=.55*f,rim=.9,magic=.5),t,blur=6+5*e,sway=(.0012,1,.5)); c.rays(t,(.10,1.05),(.5,-1),(1,.80,.50),.24,.5,8,1.1,2); motes(c,t,44,(1,.8,.5),.4,(.0015,.006),(.01,.006)); return dict(bloom=.56,vig=.60)
def s8b(x,t,u,d):
    c=x.c; p=x.p('s8b_back'); q=x.pts('s8b'); e=ease(u); c.setcam(p,(.02-.03*e,.0+.03*e,-.0-.26*e),(0,0,0),1.05); W,f=guruW(t); c.begin(c.H.index(c.cur)); c.layer(p,W,t,blur=7); lamps(c,q['h'],.05,t,13); c.layer(x.p('s8b_guru'),{**W,'key':1.1,'magic':.6+.6*e},t); x.seq('s8b','a',18,17*ease(ease((t-.05)/.75)),{**W,'key':1.1,'magic':.6+.6*e},t); smoke(c,t,.55,-.7,(.42,.34,.28),.55,.12,1.4,2); motes(c,t,40,(1,.8,.5),.5,(.0015,.006),(.006,.02)); return dict(bloom=.58,vig=.62,flash=ramp(u,.84,1)*.34,flashc=(1,.62,.28))
def vis_sky(c,t,k=1.0): c.sky(t,top=(.012,.006,.03),mid=(.085*k,.016*k,.018),bot=(.20*k,.040*k,.010),cl1=(.62*k,.15*k,.04),cl2=(.05,.012,.03),hor=.25,cloud=1.0,speed=.05,scale=1.5)
GW=lambda f=1:dict(amb=.75,key=.80,rim=.95,rim2=1.0,fire=.8*f,emit=.8)
def s8c1(x,t,u,d):
    c=x.c; p=x.p('s9f_god'); q=x.pts('s9f'); c.setcam(p,(.25-.2*u,.0,-.3-1.4*out(u)),(0,0,1.0-1.0*u),1.04); vis_sky(c,t); c.rays(t,(.5,.45),(0,1),(1,.42,.12),.20,3,14,.7,2); c.layer(p,GW(FK(t,2)),t); eyes(c,q['eyes'],1.1,t,.20); c.fog(t,(.5,.14,.03),.45,(-.2,-.05,.05,.34),2,.12,3); motes(c,t,90,(1,.5,.16),1.1,(.002,.007),(.02,.18)); return dict(bloom=.7,vig=.66,flash=.5*math.exp(-t*12),flashc=(1,.8,.55),shake=(.0022*math.sin(t*61),.0022*math.sin(t*47)))
def s8c2(x,t,u,d):
    c=x.c; p=x.p('s9c_god'); c.setcam(p,(0,-4.1+2.75*out(u),-5.7-.7*u),(0,0,-1.2+1.2*u),1.0); vis_sky(c,t+4); c.rays(t,(.5,.55),(0,1),(1,.42,.12),.20,3,14,.7,5); c.layer(p,{**GW(FK(t,2)),'key':1.0},t); firerow(c,t,.36,.36,seed=2); c.fog(t,(.30,.07,.015),.7,(-.3,-.05,.08,.26),1.7,.12,5); motes(c,t,90,(1,.5,.16),1.1,(.002,.007),(.02,.18)); return dict(bloom=.66,vig=.64,flash=.28*math.exp(-t*13),flashc=(1,.8,.55))
def s8c3(x,t,u,d):
    c=x.c; p=x.p('s9w_god'); c.setcam(p,(-.9+1.5*eio(u),.15*u,-.4),(0,1.5-2.4*eio(u),2-2*u),1.04); vis_sky(c,t+8); c.rays(t,(.75,.35),(-.4,1),(1,.42,.12),.20,2.5,14,.8,7); c.layer(p,{**GW(FK(t,2)),'rim2':1.3},t); c.fog(t,(.5,.14,.03),.55,(-.2,-.05,.05,.34),2,.12,8); motes(c,t,90,(1,.5,.16),1.1,(.002,.007),(.05,.14)); return dict(bloom=.68,vig=.64,flash=.28*math.exp(-t*13),flashc=(1,.8,.55))
def s8d(x,t,u,d):
    c=x.c; p=x.p('s8d_back'); e=ease(u); q=x.pts('s8d'); c.setcam(p,(-.14+.24*e,.0,.02-.42*e),(0,.8-1.2*e,0),1.06); g=.5+.75*ramp(t,.2,1.8); f=FK(t,4,.10); W=dict(amb=.55,key=.10,rim=1.5,magic=.60*g*f); c.begin(c.H.index(c.cur)); c.layer(p,W,t,blur=9); c.layer(x.p('s8d_fam'),{**W,'amb':.40,'key':.05,'magic':.34*g*f,'rim':1.8},t,blur=1.6,sway=(.0012,1.1,.5)); c.glow(q['cov'],.55,(1,.50,.16),.55*g*f); c.rays(t,(.5,.36),(0,1),(1,.60,.24),.16*g,1.5,13,.55,4); c.layer(x.p('s8d_cov'),{**W,'magic':1.5*g*f,'key':.8,'amb':.95},t); motes(c,t,70,(1,.72,.36),.8*g,(.0015,.006),(.006,.05)); return dict(bloom=.64,vig=.62)
# =====================================================================  9
def cosmos(c,t,k=1.0,red=0.0,hor=.18): c.sky(t,top=(.006,.006,.03),mid=L3((.018,.024,.085),(.10,.020,.022),red),bot=L3((.010,.012,.045),(.20,.040,.012),red),cl1=L3((.13,.17,.42),(.70,.17,.045),red),cl2=(.02,.015,.05),hor=hor,cloud=1.0,stars=1.6*(1-.6*red),speed=.035,scale=1.35)
def bolt(t,ts): return sum(ramp(t,a-.05,a+.03)*math.exp(-max(t-a-.03,0)*7) for a in ts)
def s90(x,t,u,d):
    c=x.c; p=x.p('s9c_god'); q=x.pts('s9c'); c.setcam(p,(0,.1,-2.0-2.6*ease(u)),(0,0,0),1.0); b=bolt(t,(.55,1.35)); cosmos(c,t,red=.25); c.rays(t,(.5,.52),(0,1),(.45,.52,1),.12+.35*b,3,11,.7,2); c.layer(p,dict(rim=.16+.5*b,rim2=.55+1.6*b,amb=.03,fire=.12,emit=.10),t); eyes(c,q['eyes'],1.7*ramp(t,.35,.9)*(1 if not .98<t<1.06 else .1),t,.26); c.fog(t,(.030,.034,.085),1.0,(-.4,-.1,.10,.34),1.6,.06,3); motes(c,t,40,(.6,.7,1),.3,(.0015,.005),(.01,.03)); return dict(bloom=.7,vig=.66,flash=.05*b,flashc=(.7,.8,1))
def s9a(x,t,u,d):
    c=x.c; p=x.p('s9a_god'); q=x.pts('s9a'); e=ease(u); r=ramp(t,.35,.9)*(1-.35*ramp(t,2.4,3.4)); c.setcam(p,(.12-.22*e,.35+.30*e,.0-1.35*e),(-1.0,.35-.55*e,0),1.03); cosmos(c,t,red=.85,hor=.2); c.rays(t,(.5,.55),(0,1),(1,.40,.10),.16+.12*r,3,15,.75,4); f=FK(t,2,.14); c.fog(t,(.26,.06,.015),.9,(-.2,.0,.18,.5),1.7,.14,2); c.layer(p,dict(amb=.40,key=.40,rim=.80,rim2=1.0,fire=.55*f,emit=.8),t,sway=(.0022,2.2,.7),swr=(-.2,1)); eyes(c,q['eyes'],.55+.3*r,t,.18,(1,.30,.05))
    firerow(c,t,.62+.08*r,.42,seed=1)
    embers(c,t,(0,-1.5,-5.5),130,1.8,6,3.2,size=.004); k=.0028*r; return dict(bloom=.64,vig=.58,shake=(k*math.sin(t*67),k*math.sin(t*53+1)),ca=.0022+.002*r)
def s9b(x,t,u,d):
    c=x.c; p=x.p('s9b_god'); e=out(u); c.setcam(p,(0,-3.3+1.1*e,-11.8+3.0*e),(-2+2*e,0,0),1.0); b=bolt(t,(.05,.75)); cosmos(c,t,red=.35); c.rays(t,(.5,.56),(0,1),(.70,.76,1),.14+.22*b,3,13,.8,6); c.fog(t,(.07,.085,.20),.8,(-.1,.1,.4,.7),1.4,.10,6); c.layer(p,dict(amb=.24,key=.26,rim=.42,rim2=.58,fire=.22,emit=.6),t,sway=(.0045,2.6,.35),swr=(-.4,.8)); c.fog(t,(.12,.14,.32),1.0,(-.3,-.05,.20,.42),1.7,.10,7); c.fog(t+9,(.30,.13,.10),.8,(-.3,-.05,.10,.30),2.1,.14,17); leaves(c,t,20,((.9,.92,1),(1,.55,.15)),(.004,.012),(.04,-.10),seed=9); motes(c,t,60,(.8,.85,1),.6,(.0015,.005),(.02,.06)); return dict(bloom=.55,vig=.52,flash=.13*b,flashc=(.8,.86,1))
def s9g(x,t,u,d):
    c=x.c; p=x.p('s9g_god'); e=out(u); c.setcam(p,(0,3.4-3.6*e,-4.2+2.2*e),(3-3*e,0,2-2*u),1.0); cosmos(c,t+5,red=1.0,hor=.1); c.rays(t,(.5,.35),(0,1),(1,.44,.12),.20,3,15,.8,8); f=FK(t,2,.14); c.layer(p,dict(amb=.26,key=.26,rim=.10,rim2=.10,fire=.64*f,emit=.6),t,sway=(.005,3.2,.35),swr=(-.4,.8)); 
    firerow(c,t,.48,.42,seed=4)
    embers(c,t,(0,-1,-7),130,1.8,14,6,size=.004); return dict(bloom=.6,vig=.54,flash=.3*math.exp(-t*12),flashc=(1,.75,.4))
def s9c(x,t,u,d):
    """she fills the sky. local clock: roar on 'war' at ~3.0, shockwave, silence, stillness"""
    c=x.c; p=x.p('s9c_god'); q=x.pts('s9c'); e=eio(min(t/2.7,1)); R=2.72; r=ramp(t,R-.15,R+.2)*(1-ramp(t,R+.9,R+1.7)); calm=ramp(t,4.2,5.4); pull=ramp(t,.0,2.8); push=ramp(t,3.9,6.2); c.setcam(p,(0,.55-.75*pull+.35*push,-5.4+5.6*pull-2.4*push),(0,0,1.2-1.2*pull),1.0); cosmos(c,t,red=.80-.45*calm,hor=.15); f=FK(t,2,.12); c.rays(t,(.5,.56),(0,1),(1,.48,.16),(.14+.30*r)*(1-.4*calm),3,17,.9,4)
    g=ramp(t,.5,2.4); c.glow([(0,2,.6)],8.5,(1,.38,.10),.30*g*(1+.5*r)); c.layer(x.p('s9c_faces'),dict(faces=1.3*g*f*(1+.5*r)*(1-.35*calm),fire=.35*g,rim=.25*g,emit=.8*g,amb=.25*g),t,op=.10+.80*g,blur=1.4,fog=(.10,.022,.010,.55),fogr=(20,9)); hp=c.proj([(0,1.0,.3)])[0]
    n=64; a=np.arange(n)/n*2*np.pi+t*.16; rr=.60*c.K2[1]/.9*3.1/hp[2]*5.0*.33; [c.fog(t,(.075,.016,.012),1.0*g,(.76,.93,1.4,1.6),1.1,.02,z_) for z_ in(21,33,47)]; c.sprites(np.stack([hp[0]+rr*np.cos(a)/c.asp,hp[1]+rr*np.sin(a),np.full(n,.012+.004*np.sin(a*8))],1),np.c_[np.tile((1,.66,.24),(n,1)),np.full(n,.55*g)],np.tile([.5,0,0,1],(n,1)))
    c.layer(p,dict(amb=.70,key=.85+.35*r,rim=1.05,rim2=1.05,fire=1.0*f+.5*r,emit=.8,faces=0),t,sway=(.0020,2.0+2*r,.6),swr=(0,1)); eyes(c,q['eyes'],.9+.9*r-.4*calm,t,.24); c.glow(q['mouth'],1.1,(1,.36,.08),.75*r)
    fw=1-.80*calm; firerow(c,t,(.50+.20*r)*(.6+.4*fw),.44*fw+.05,n=10,seed=6)
    c.fog(t,L3((.34,.085,.02),(.16,.07,.05),calm),.9,(-.35,-.08,.08,.26),1.7,.13*(1-.6*calm),9); embers(c,t,(0,-1.8,-6),150,1.9*(1-.5*calm),9,4.6,size=.0042); w=t-R; sh=(hp[0]*.5+.5,hp[1]*.5+.5,max(w,0)*1.35,2.0*math.exp(-w*1.6)) if 0<w<1.6 else (0,0,0,0); k=.0065*r; fl=.24*math.exp(-((t-R-.03)/.055)**2); return dict(bloom=.68+.25*r,vig=.56,shock=sh,shake=(k*math.sin(t*71),k*math.sin(t*57+1)),ca=.0022+.006*r,flash=fl,flashc=(1,.86,.62))
def s9e(x,t,u,d):
    c=x.c; p=x.p('s9e_god'); e=ease(u); c.setcam(p,(.15-.15*e,.10,.3-1.1*e),(-9.6,-.4+.4*e,0),1.04); c.sky(t,top=(.03,.06,.20),mid=(.75,.42,.26),bot=(.5,.3,.22),cl1=(1.2,.72,.48),cl2=(.18,.16,.30),hor=.15,cloud=.9,speed=.015,scale=1.4); c.glow([(0,2,.4)],4.2,(1,.72,.36),.42); c.rays(t,(.5,.62),(0,1),(1,.80,.50),.14,3,12,.9,4); c.layer(p,dict(amb=.62,key=.46,rim=.55,rim2=.60,fire=.10,emit=.4),t,sway=(.0010,.8,.6)); c.fog(t,(.95,.68,.50),.95,(-.3,-.05,.10,.30),1.6,.04,4); leaves(c,t,24,((1,.52,.05),(.95,.75,.70),(1,.92,.80)),(.004,.010),(.02,-.07),seed=11); motes(c,t,50,(1,.86,.6),.6,(.0015,.006),(.006,.02)); return dict(bloom=.52,vig=.44)
# =====================================================================  10
def s10a(x,t,u,d):
    c=x.c; p=x.p('s10a_temple'); e=ease(u); c.setcam(p,(-.05+.07*e,-.10+.14*e,.02-.55*e),(-11+10*e,0,0),1.10); c.sky(t,**{**DAY,'bot':(.42,.40,.26)},hor=.34,cloud=.8,scale=1.6); c.layer(p,dict(amb=1,sun=.95,fill=.8),t,sway=(.002,1,1),fog=(.85,.76,.58,.42),fogr=(14,40)); c.rays(t,(.02,1.05),(.55,-1),(1,.86,.56),.40,.5,10,1.2,3); c.fog(t,(.86,.74,.55),.30,(.24,.33,.42,.60),2.2,.07); c.layer(x.p('s10a_men'),dict(amb=1.05,sun=1,fill=1),t,sway=(.003,2.6,.6)); motes(c,t,70,(1,.9,.65),.5,(.0015,.006),(.02,.006)); g=1.5*math.exp(-((t-.8)/.35)**2); f=x.p('s10a_fg'); c.setcam(f,(-.10+.12*e,-.62+.40*e,.05-.55*e),(-11+10*e,0,0),1.10); c.layer(f,dict(amb=1.0,sun=.95,fill=1.2),t,blur=11*ease((u-.28)/.4)); s=c.proj([(-.22,-10.80,.45),(.07,-10.95,.45),(.14,-10.56,.44)]); c.sprites(np.c_[s[:,:2],[.020,.016,.012]],np.c_[np.tile((1,.9,.6),(3,1)),[g,g*.8*(math.sin(t*5)*.5+.5),g*.5]],np.tile([.5,0,0,1],(3,1))); return dict(bloom=.45,vig=.44,expo=.93)
def s10b(x,t,u,d):
    """installation: lamps come alive one after another, petals fall"""
    c=x.c; e=ease(u); l=.10+.90*ramp(t,.15,1.4); W,q=sanct(x,'s2b',t,(0,.02,-.95-.95*e),(-.6*e,0,0),1.05,lit=l,key=.55+.6*l); c.glow([(0,.6,1.7)],1.7,(1,.62,.26),.12*l); c.rays(t,(.5,.60),(0,1),(1,.66,.30),.14*l,3,13,.7,3); smoke(c,t,.30,-.36,(.40,.32,.28),.6,.10,1.1,1); leaves(c,t,30,((.85,.03,.06),(1,.46,.03),(1,.90,.78)),(.004,.0095),(.015,-.16),(-.75,.75,-1.05,1.1),seed=12); motes(c,t,60,(1,.75,.4),.55,(.0015,.006),(.006,.03)); return dict(bloom=.70,vig=.58)
def s10c(x,t,u,d):
    c=x.c; p=x.p('s10c_back'); q=x.pts('s10c'); e=ease(u); c.setcam(p,(.10-.14*e,.0+.02*e,.02-.48*e),(-5.5+.3*e,0,0),1.06); f=FK(t,2,.16); W=dict(amb=1.1,fire=.72*f,lamp=1.1,key=.9,rim=1.0,emit=.6*f); c.begin(c.H.index(c.cur)); c.layer(p,{**W,'lamp':1.5},t,blur=6); lamps(c,q['k'],.075,t,5); c.fog(t,(.20,.10,.05),.5,(.1,.3,.6,.9),1.8,.05); W['emit']=.09*f; c.layer(x.p('s10c_homa'),W,t); P=q['fire'][0]; c.glow([P+np.array([0,0,.35])],.95,(1,.40,.10),.42*f)
    c.flame([P+np.array([-.14,.10,-.06])],.62*f,t+5,8,True,.5,w=.26); c.flame([P+np.array([.15,.08,-.06])],.66*f,t+9,3,True,.5,w=.26)
    c.flame([P+np.array([0,-.06,-.02])],.80*(.9+.16*f),t,1,True,.62,w=.34); c.layer(x.p('s10c_homa'),W,t,front=-.306)
    c.layer(x.p('s10c_hand'),{**W,'fire':1.0*f},t,off=(.010*math.sin(t*2.4),.012*math.sin(t*3.1),0))
    n=54; v=PR[300:300+n]; per=.95; k=np.floor((t+v[:,0]*per)/per); a=((t+v[:,0]*per)%per); born=k*per-v[:,0]*per; on=(born>.15)&(born<2.6); D0=q['drop'][0]; P2=D0[None]+np.stack([(v[:,1]-.5)*.12+.20*a*(v[:,2]*.5-.15),(v[:,3]-.5)*.12,.0-1.9*a*a-.10*a],1); vis=on&(P2[:,2]>.30); s=c.proj(P2); r=v[:,4]*6+a*9*(v[:,5]-.5)*2; c.sprites(np.stack([s[:,0],s[:,1],np.full(n,.0275)],1),np.c_[np.tile((.66,.025,.018),(n,1))*(.6+.9*v[:,6:7]),vis*1.0],np.stack([np.full(n,.5),np.full(n,3.),r,np.full(n,.40)],1))
    embers(c,t,P+np.array([0,-.05,.2]),120,2.4,1.5,.22,size=.0036); return dict(bloom=.66,vig=.60)
def s10d(x,t,u,d):
    """homa fire to goddess eyes"""
    c=x.c; e=ease(u); W,q=sanct(x,'s11f',t,(-.06+.05*e,.03,.02-.30*e),(-1.1-.3*e,0,0),1.05,blurb=7,fgblur=9,godw=1.0); E=[(-.0588,-.115+.40-.40+.0,1.794),(.0588,-.115,1.794)]; g=x.pts('s11f'); eyes(c,_ey(),.55+.35*math.sin(t*2),t,.030); k=1-ramp(u,.15,.75)
    for i in range(5): c.flame([(-.34+.17*i,-.62,1.10-.42*(1-k))],.62+.10*math.sin(i*2),t+i*2.3,i*1.9,True,.95*(.25+.75*k),w=.19)
    embers(c,t,(0,-.5,1.15),110,2.2,.9,.42,size=.0040); c.fog(t,(.30,.13,.05),.55,(-.2,.0,.12,.32),1.8,.10,3); return dict(bloom=.68,vig=.58)
IDS=.163; _ey=lambda:[(sx*.36*IDS,.40-.95*IDS,.545+(7.42+.25)*IDS) for sx in(-1,1)]
# =====================================================================  11
def s11a(x,t,u,d):
    c=x.c; p=x.p('s11a_mid'); q=x.pts('s11a'); e=ease(u*.85+.1); c.setcam(p,(-.02+.02*e,.0,.02-.30*e),(.3,0,0),1.03+.09*e); c.sky(t,**DUSK,hor=.43,cloud=.9,stars=.7,scale=1.6); fog=(.24,.11,.12,.66); c.layer(x.p('s11a_sky'),dict(amb=1.1,emit=1.0,dusk=.9),t,fog=(.30,.14,.15,.55),fogr=(60,60)); [c.fog(t,(.245,.115,.125),1.6,(.33,.42,.47,.60),1.2,.02,z_) for z_ in(5,17,29,41)]; c.layer(p,dict(amb=1.15,dusk=1.15,lamp=FK(t,1,.05),emit=.5),t,sway=(.0006,1.1,1),fog=fog,fogr=(12,34)); [c.glow([l],.9,(1,.55,.18),.50) for l in q['lamp']]; c.fog(t,(.20,.11,.12),.55,(.28,.36,.44,.58),2.2,.05); leaves(c,t,9,v=(.12,-.09)); return dict(bloom=.52,vig=.58)
def s11b(x,t,u,d):
    c=x.c; e=ease(u); W,q=sanct(x,'s11',t,(-.30+.30*e,-.13+.24*e,-.22-.36*e),(-3+3*e,-2+2*e,0),1.05,fgblur=0); smoke(c,t,.30,-.36,(.40,.32,.28),.6,.10,1.1,1); motes(c,t,50,(1,.75,.4),.5,(.0015,.006),(.006,.025)); return dict(bloom=.66,vig=.60)
def s11c(x,t,u,d):
    c=x.c; e=ease(min(t/3.8,1)); dk=ramp(t,3.55,4.3); W,q=sanct(x,'s11',t,(0,.05,-.20-.12*e),(-.9-2.7*e,0,0),1.17+.10*e,blurb=3+8*dk,godw=1.0-.10*dk,fgblur=8*dk); eyes(c,_ey(),.5*(1-.6*dk),t,.030); c.rays(t,(.5,.62),(0,1),(1,.66,.30),.11,3,13,.7,3); smoke(c,t,.30,-.36,(.40,.32,.28),.6,.10,1.1,1); leaves(c,t,14,((.85,.03,.06),(1,.46,.03),(1,.90,.78)),(.004,.0095),(.012,-.09),seed=12); motes(c,t,60,(1,.75,.4),.55,(.0015,.006),(.006,.025)); return dict(bloom=.66,vig=.60+.08*dk,expo=1-.36*dk,fade=1-ramp(t,6.15,6.62))
