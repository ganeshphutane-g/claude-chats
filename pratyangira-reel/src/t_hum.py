import numpy as np,bl,human as H,npr
S='/tmp/claude-0/s/792872091202/scratchpad/'
bl.reset(); b=H.base_pose
g=H.person(b(1.72),'shirt','short',bag=True,seed=2); H.put(bl,g,H.mats(bl,None,'g'),bl.M((-2.1,0,0),H.rotm(rz=165)),30)
m=H.person(b(1.60),'saree','bun',fem=1,seed=3); H.put(bl,m,H.mats(bl,None,'m',skin='#a56a42',c2='#0f6a5a',c2b='#0a4f46',c3='#8a1226'),bl.M((-1.25,0,0),H.rotm(rz=200)),50)
o=H.person(b(1.62,hed=(0,-.07,1.50),nek=(0,-.03,1.38),che=(0,.0,1.21)),'dhoti','old',face=.4,old=1,seed=4); H.put(bl,o,H.mats(bl,None,'o',skin='#8a5432',hair='#d9d6cf',c1='#efe7d6',c2='#f2ecdf'),bl.M((-.35,0,0),H.rotm(rz=30)),70)
J=b(1.68); J.update(pel=np.array([0,0,.16]),che=np.array([0,-.0,.50]),nek=np.array([0,-.0,.69]),hed=np.array([0,-.02,.83]),shR=np.array([-.19,0,.63]),shL=np.array([.19,0,.63]),elR=np.array([-.30,-.08,.36]),elL=np.array([.30,-.08,.36]),wrR=np.array([-.27,-.34,.24]),wrL=np.array([.27,-.34,.24]),hiR=np.array([-.10,0,.13]),hiL=np.array([.10,0,.13]),knR=np.array([-.42,-.26,.13]),knL=np.array([.42,-.26,.13]),anR=np.array([.10,-.40,.07]),anL=np.array([-.10,-.44,.10]))
s=H.person(J,'sage','sage',face=.6,old=1,sit=True,seed=5,pR=(0,0,1),pL=(0,0,1)); H.put(bl,s,H.mats(bl,None,'s',skin='#a06a44',hair='#eceae4',c1='#e8862a',c1b='#d8701a',c2='#f0e6d0'),bl.M((.75,0,0)),90)
H.put(bl,s,H.mats(bl,None,'s'),bl.M((1.05,-2.2,.62),None,.62) if 0 else bl.M((2.0,-.6,-.75),None,2.0),110)
bl.light('AREA',(-3,-4,3.4),260,'#ffe0bb',1.2,(0,0,1),'key'); bl.light('AREA',(3,3,2.6),260,'#ffb070',1,(0,0,1),'rim'); bl.world('#4a5c90','#ffd9a8',strength=.7,ground='#5a4030')
bl.cam((0,-9,1.2),(0,0,1.0),92); bl.render(S+'hum.exr',1920,1080,32); npr.preview(npr.paint(S+'hum.exr',kuw=3),S+'v.png')
