import sys,numpy as np,bl,geo,body,mats,npr,pickle,os,time
S='/tmp/claude-0/s/792872091202/scratchpad/'; kind=sys.argv[1]
t=time.time(); m=body.goddess(kind); pickle.dump(m,open(S+f'g_{kind}.pkl','wb')); print('build',time.time()-t,sum(len(x['F']) for x in m.values()))
bl.reset(); mats.put(m,mats.goddess(kind))
bl.light('AREA',(-6,-9,5),2600,'#ffd9b0',2.5,(0,0,-2),'key'); bl.light('AREA',(7,5,3),2600,'#ffa860',2,(0,0,-2),'rim'); bl.light('AREA',(-7,6,2),1800,'#5a8cff',2,(0,0,-2),'rim2'); bl.world('#2c3c70','#ffd9a8',strength=.8,ground='#5a4030')
bl.cam((3.5,-26,-1),(0,0,-2.2),66 if kind=='idol' else 50); bl.render(S+f'i_{kind}.exr',1080,1350,32,percent=80)
r=npr.paint(S+f'i_{kind}.exr',kuw=3); npr.preview(r,S+'v.png')
