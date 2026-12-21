import sys,numpy as np,bl,geo,lion,gold,npr,bpy
S='/tmp/claude-0/s/792872091202/scratchpad/'
bl.reset(); m=lion.build(1.0); 
skin=bl.mat('skin','#141a2c',.42,attr=False,noise=(.25,6),bump=[('noise',60,.12,.02)],spec=.6,coat=.15)
def mouth(g,p,col,tc,sh):
    a=g('ShaderNodeVertexColor',layer_name='Col').outputs[0]; s=g('ShaderNodeSeparateColor',{0:a}); inv=g('ShaderNodeMath',{0:1.0,1:s.outputs[1]},operation='SUBTRACT').outputs[0]
    mk=g('ShaderNodeMath',{0:s.outputs[1],1:s.outputs[2]},operation='SUBTRACT').outputs[0]; c1=bl.mixc(g,mk,col,(*bl.lin('#4a5f94'),1)); g.l.new(bl.mixc(g,inv,c1,(*bl.lin('#5a0a10'),1)),p.inputs['Base Color'])
skinm=bl.mat('skinm','#1f2c50',.42,noise=(.25,6),bump=[('noise',60,.12,.02)],spec=.6,coat=.2,build=mouth)
G=bl.mat('gold','#e8a83a',.24,1,noise=(.15,9),bump=[('noise',40,.08,.02)])
mane=bl.mat('mane','#7a1f0c',.5,noise=(.3,3),color2='#c8611a',cscale=1.2,bump=[('strand',26,.6,.05)],spec=.5)
bl.add('head',m['head'],skinm,pass_index=1); bl.add('lids',m['lids'],bl.mat('lid','#0b0d16',.4),pass_index=2)
bl.add('nose',m['nose'],bl.mat('nose','#07070b',.25,coat=.5),pass_index=3); bl.add('teeth',m['teeth'],bl.mat('teeth','#f3e6c8',.25,coat=.4),pass_index=4)
bl.add('tongue',m['tongue'],bl.mat('tongue','#b01522',.3,coat=.4,bump=[('noise',50,.2,.02)]),pass_index=5)
bl.add('eye',m['eye'],bl.mat('eye','#e8c9a0',.1,coat=1),pass_index=6); bl.add('iris',m['iris'],bl.mat('iris','#ff2a08',.2,emit=5,emitc='#ff1a04'),pass_index=7); bl.add('pupil',m['pupil'],bl.mat('pupil','#000000',.1),pass_index=8); bl.add('glint',m['glint'],bl.mat('gl','#ffffff',.1,emit=8,emitc='#ffffff'))
bl.add('whisk',m['whisk'],bl.mat('wh','#f4d9a0',.3),pass_index=12); bl.add('mane',m['mane'],mane,pass_index=9)
c,g=gold.crown(); cz=(0,.10,.86); R=None
bl.add('crown',geo.xf(c,None,cz),G,pass_index=10,sharp=50); bl.add('gems',geo.xf(gold.gems_mesh(g),None,cz),bl.mat('ruby','#c00018',.05,coat=1,spec=.8,emit=.15),pass_index=11)
bl.light('AREA',(-3.5,-5,4),800,'#ffd2a0',1.6,(0,0,.3),'key'); bl.light('AREA',(4,3,2.5),700,'#ff7a30',1.2,(0,0,.5),'rim'); bl.light('AREA',(-4,3.5,1.5),500,'#5a8cff',1.2,(0,0,.5),'rim2'); bl.world('#2c3c70','#ff9a50',strength=.9,ground='#3a1408'); bl.light('AREA',(1.5,-6,.5),160,'#ffb070',3,(0,0,.3),'fill')
y=float(sys.argv[1]) if len(sys.argv)>1 else 0; a=np.radians(y); D=11
bl.cam((D*np.sin(a),-D*np.cos(a),.9),(0,0,.75),70)
bl.render(S+'head.exr',720,1080,40)
r=npr.paint(S+'head.exr',kuw=3); npr.preview(r,S+'head.png')
