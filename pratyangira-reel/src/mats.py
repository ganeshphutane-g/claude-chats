import bl
def lion_skin(name,base,mark,mouth='#5a0a10',rough=.42,coat=.2):
    def mb(g,p,col,tc,sh):
        a=g('ShaderNodeVertexColor',layer_name='Col').outputs[0]; s=g('ShaderNodeSeparateColor',{0:a}); inv=g('ShaderNodeMath',{0:1.0,1:s.outputs[1]},operation='SUBTRACT').outputs[0]
        mk=g('ShaderNodeMath',{0:s.outputs[1],1:s.outputs[2]},operation='SUBTRACT',use_clamp=True).outputs[0]; c1=bl.mixc(g,mk,col,(*bl.lin(mark),1)); g.l.new(bl.mixc(g,inv,c1,(*bl.lin(mouth),1)),p.inputs['Base Color'])
    return bl.mat(name,base,rough,noise=(.25,6),bump=[('noise',60,.12,.02)],spec=.6,coat=coat,build=mb)
def silk(name,base,base2,gold='#e8a83a'):
    def b(g,p,col,tc,sh):
        a=g('ShaderNodeVertexColor',layer_name='Col').outputs[0]; f=g('ShaderNodeSeparateColor',{0:a}).outputs[0]; pw=g('ShaderNodeTexVoronoi',{'Vector':tc,'Scale':9.0}).outputs[0]
        g.l.new(bl.mixc(g,f,col,(*bl.lin(gold),1)),p.inputs['Base Color']); g.l.new(f,p.inputs['Metallic'])
    return bl.mat(name,base,.38,color2=base2,cscale=1.5,bump=[('noise',90,.08,.01)],sheen=.4,spec=.6,build=b)
def goddess(kind='idol',eye=5.0,skin=None,mark=None):
    dark=skin or ('#1f2c50' if kind!='stone' else '#17181d'); mk=mark or ('#4a5f94' if kind!='stone' else '#33363f'); S=bl.mat; n='_'+kind
    return dict(head=lion_skin('head'+n,dark,mk),skin=S('skin'+n,dark,.42,noise=(.2,5),bump=[('noise',60,.10,.02)],spec=.6,coat=.2),lids=S('lid','#0b0d16',.4),nose=S('nose','#07070b',.25,coat=.5),teeth=S('teeth','#f3e6c8',.25,coat=.4),
     tongue=S('tongue','#b01522',.3,coat=.4,bump=[('noise',50,.2,.02)]),eye=S('eye','#e8c9a0',.1,coat=1),iris=S('iris'+n,'#ff2a08',.2,emit=eye,emitc='#ff1a04'),pupil=S('pupil','#000000',.1),glint=S('gl','#ffffff',.1,emit=8,emitc='#ffffff'),
     eye3=S('eye','#e8c9a0'),iris3=S('iris'+n,'#ff2a08'),rim3=S('gold','#f2c566',.26,1,noise=(.15,9),bump=[('noise',40,.08,.02)]),gold=S('gold','#e8a83a'),ruby=S('ruby','#c00018',.05,coat=1,spec=.8,emit=.15),
     whisk=S('wh','#f4d9a0',.3),mane=S('mane'+n,'#4a1a0c' if kind!='gold' else '#8a4a12',.5,noise=(.3,3),color2='#9a4a18' if kind!='gold' else '#e09a30',cscale=1.0,bump=[('strand',26,.6,.05)]),
     silk=silk('silk','#a8071a','#7a0414'),silkB=silk('silkB','#0c5a3a','#083e2a'),iron=S('iron','#b9c4d6',.18,1,bump=[('noise',25,.06,.02)]),wood=S('woodw','#5a2412',.4,noise=(.3,10)),ivory=S('ivory','#e9dcc0',.4),snake=S('snake','#2f6a3a',.3,bump=[('voronoi',22,.6,.03)],coat=.3),kum=S('kum','#b00a18',.6),crimson=S('crim','#7a0a16',.35,coat=.3),
     copper=S('copper','#d9a050',.3,1,noise=(.2,7)),stone=S('stoneb','#1c1a1e',.45,noise=(.2,6),bump=[('noise',30,.2,.03)]))
ORDER=['head','skin','lids','nose','teeth','tongue','eye','iris','pupil','glint','eye3','iris3','rim3','gold','ruby','whisk','mane','silk','silkB','iron','wood','ivory','snake','kum','crimson','copper','stone']
def put(meshes,M,mw=None,base=1,hide=False,sharp=None):
    r={}
    for k,m in meshes.items(): r[k]=bl.add(k,m,M[k],pass_index=base+ORDER.index(k) if k in ORDER else base,mw=mw,hide_cam=hide,sharp=sharp)
    return r
