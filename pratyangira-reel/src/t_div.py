import sys,numpy as np,bl,geo,body,mats,npr,pickle,divine
S='/tmp/claude-0/s/792872091202/scratchpad/'
for who in sys.argv[1:]:
    m=dict(nara_rage=lambda:divine.narasimha('rage'),nara_calm=lambda:divine.narasimha('calm'),sharabha=divine.sharabha,ganda=divine.gandaberunda)[who](); pickle.dump(m,open(S+f'g_{who}.pkl','wb'))
    bl.reset(); mats.put(m,divine.materials(bl,mats,who))
    bl.light('AREA',(-8,-12,6),4600,'#ffd9b0',2.5,(0,0,-2),'key'); bl.light('AREA',(9,6,4),4600,'#ffa860',2,(0,0,-2),'rim'); bl.light('AREA',(-9,7,3),3000,'#5a8cff',2,(0,0,-2),'rim2'); bl.world('#2c3c70','#ffd9a8',strength=.8,ground='#5a4030')
    W=who in('sharabha','ganda'); bl.cam((3,-30,-1),(0,0,-1.6 if W else -2.6),42 if W else 62); bl.render(S+f'i_{who}.exr',960,1080 ,24,percent=90)
    npr.preview(npr.paint(S+f'i_{who}.exr',kuw=3),S+f'd_{who}.png')
