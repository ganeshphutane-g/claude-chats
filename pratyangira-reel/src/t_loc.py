import numpy as np,bl,props as P,pmats,npr,sys
S='/tmp/claude-0/s/792872091202/scratchpad/'
bl.reset(); M=pmats.all_(); pu=lambda p,t=(0,0,0),r=0,s=1,**k:pmats.put(p,M,bl.M(t,P.rotm(rz=r),s),**k)
pu({'soilr':P.terrain(-30,30,-12,40,lambda x,y:.05*np.sin(x)*np.cos(y*.7))})
pu(P.gopuram(),(-6,14,0)); t=P.tree(6.5,3,1); j=P.merge(t); pu(j,(1.0,6,0)); pu(P.shrineM(),(1.0,4.2,.3)); pu(P.shrineC(),(-2.6,3.0,0)); pu(P.banana(seed=1),(4.6,5,0)); pu(P.palm(seed=2),(6.5,9,0)); pu(P.scooter(),(3.2,.6,0),150); pu(P.car(),(5.6,1.5,0),40); pu(P.busstand(),(-7,3,0),25); pu(P.homa(),(-.6,.3,0)); pu(P.chillies(260),(-.6,-1.0,0)); pu(P.cloth_bag(1.0),(.6,-.9,0),0,1.3); pu(P.kuthu()[0],(1.5,-.4,0)); pu(P.basket(),(2.2,-.9,0)); pu(P.pillar(),(-4.3,1.0,0)); pu(P.cloth_bag(0.0),(.0,-1.2,0),0,1)
bl.light('SUN',(0,0,10),4.5,'#ffe2b8',.02,(6,9,0),'key'); bl.world('#4f86d8','#ffe6c0',strength=.9,ground='#6a5038')
bl.cam((0,-9,2.4),(0,3,2.2),42); bl.render(S+'loc.exr',1920,1080,32); npr.preview(npr.paint(S+'loc.exr',kuw=3),S+'v.png',exp=.8)
