import sys,time,cv2,numpy as np,comp
S='/tmp/claude-0/s/792872091202/scratchpad/'
c=comp.Comp(); t0=time.time(); P={k:c.load(S+f'plates/s1a_{k}.npz') for k in('mid','old','bag','hero','fg')}; print('load',time.time()-t0)
def fr(t):
    c.begin(); p=P['mid']; c.setcam(p,(0,0,-.6*t),(0,0,0),1.0); a=c.M
    fk=comp.flick(t,1,.1)
    c.sky(t,(.006,.012,.04),(.03,.045,.10),(.02,.03,.06),(.10,.13,.24),(.02,.03,.07),hor=.45,cloud=.8,stars=1.2,moon=(.30,.80,.035,0),moonc=(1.2,1.3,1.6))
    fog=(.035,.05,.10,.85)
    c.layer(p,dict(amb=1,moon=1,lamp=fk,head=1,rim=0,emit=1),t,sway=(.004,1.1,1),fog=fog,fogr=(8,28))
    c.glow([(2.15,13,5.2)],1.6,(1.,.55,.18),.7)
    c.layer(P['old'],dict(amb=1,moon=1,lamp=1,head=1),t,fog=fog,fogr=(8,28))
    c.fog(t,(.05,.06,.10),.55,(.28,.36,.44,.62),2.2,.05)
    c.layer(P['bag'],dict(amb=1,moon=1,lamp=1,head=1,magic=.4),t)
    c.layer(P['hero'],dict(amb=1,moon=1,lamp=1,head=1,rim=1),t)
    c.layer(P['fg'],dict(amb=1,moon=1,lamp=1,rim=.6),t,blur=14,sway=(.01,1.3,1))
    return c.post(t)
t0=time.time(); [fr(i/60) for i in range(10)]; print('s/frame',(time.time()-t0)/10)
cv2.imwrite(S+'c1.png',fr(0.)[...,::-1]); cv2.imwrite(S+'c2.png',fr(2.)[...,::-1])
a=np.hstack([cv2.imread(S+'c1.png'),cv2.imread(S+'c2.png')]); cv2.imwrite(S+'c.png',cv2.resize(a,None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))
