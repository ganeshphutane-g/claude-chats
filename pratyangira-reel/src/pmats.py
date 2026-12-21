import bl
def leafmat(name,a,b,c,rough=.45,transl=.35,bmp=None):
    def bd(g,p,col,tc,sh):
        v=g('ShaderNodeVertexColor',layer_name='Col').outputs[0]; s=g('ShaderNodeSeparateColor',{0:v}); return None
    def ramp(g,p,col,tc,sh):
        v=g('ShaderNodeVertexColor',layer_name='Col').outputs[0]; s=g('ShaderNodeSeparateColor',{0:v}); cc=g.ramp(s.outputs[0],[(0,a),(.55,b),(1,c)]); g.l.new(cc,p.inputs['Base Color']); t=g('ShaderNodeBsdfTranslucent',{'Color':bl.mixc(g,.55,cc,(*bl.lin('#d8f040'),1))}).outputs[0]; return g('ShaderNodeMixShader',{0:transl,1:p.outputs[0],2:t}).outputs[0]
    return bl.mat(name,a,rough,build=ramp,spec=.5)
def all_():
    S=bl.mat; M={}
    def mk(k,*a,**kw): M[k]=S('p_'+k,*a,**kw)
    M['leaf']=leafmat('leaf','#1f4a16','#3f7a1e','#7fae2e'); M['leafd']=leafmat('leafd','#0e2a16','#1c4a24','#3a6a2a',transl=.2); M['leafb']=leafmat('leafb','#2f7a22','#4f9a2c','#8fc03a',rough=.35); M['grass']=leafmat('grassm','#4f8a26','#86b03a','#cfc458',transl=.5); M['dry']=leafmat('dry','#6a3a14','#a8641c','#d8a040',transl=.15)
    mk('bark','#4a3524',.85,color2='#7a6248',cscale=3,bump=[('noise',9,.9,.06),('noise',40,.4,.02)]); mk('stem','#6a8a34',.6,noise=(.2,8)); mk('nut','#5a8a2a',.5,color2='#b88a2a'); mk('jack','#7a8a2a',.65,color2='#a89030',cscale=4,bump=[('voronoi',26,.8,.03)])
    mk('ground','#6a4128',.95,color2='#8f5f38',cscale=1.5,noise=(.25,12),bump=[('noise',5,.6,.08),('noise',45,.5,.02)]); mk('soilr','#84502f',.95,color2='#a06d47',cscale=1.2,noise=(.2,14),bump=[('noise',4,.6,.08),('noise',50,.5,.02)])
    mk('asphalt','#2a2b30',.55,color2='#3a3a40',cscale=2,noise=(.25,30),bump=[('noise',120,.4,.008),('noise',6,.3,.03)],spec=.6); mk('line','#d8d4c4',.7,noise=(.3,20))
    mk('clay','#a8502a',.75,noise=(.15,14)); mk('oil','#c8901c',.08,coat=1); mk('wick','#2a1a10',.9,emit=2,emitc='#ff8a2a'); mk('brass','#d9a441',.28,1,noise=(.18,11),bump=[('noise',30,.08,.01)]); mk('gold','#f2c566',.26,1,noise=(.15,9)); mk('goldp','#e0a030',.35,.7,noise=(.15,6))
    mk('stone','#5a534e',.7,color2='#7a7068',cscale=3,noise=(.2,14),bump=[('noise',26,.4,.02)]); mk('granite','#7a746e',.75,color2='#97908a',cscale=2,noise=(.2,16),bump=[('noise',22,.5,.02)]); mk('dark','#1a1210',.9)
    mk('cream','#ead9b0',.75,noise=(.12,5)); mk('terra','#b8482a',.7,noise=(.15,6)); mk('teal','#2a8a86',.7,noise=(.15,6)); mk('skinA','#3f78b8',.6); mk('skinB','#d8a066',.6); mk('skinC','#c84a5a',.6); mk('whitew','#e6dcc8',.85,noise=(.14,3),bump=[('noise',12,.3,.02)])
    mk('brickr','#a8321e',.85,noise=(.2,10)); mk('brickw','#e8dcc4',.85,noise=(.1,10)); mk('char','#17100c',.9,bump=[('noise',40,.6,.01)]); mk('ember','#ff5a10',.8,emit=14,emitc='#ff4a08')
    def ch(g,p,col,tc,sh): v=g('ShaderNodeSeparateColor',{0:g('ShaderNodeVertexColor',layer_name='Col').outputs[0]}).outputs[0]; g.l.new(g.ramp(v,[(0,'#6a0408'),(.5,'#b80c10'),(1,'#e0301a')]),p.inputs['Base Color'])
    M['chilli']=S('chilli','#b00c10',.22,coat=.5,build=ch,bump=[('noise',60,.35,.004)]); mk('stalk','#8a7a34',.7)
    mk('hibiscus','#d01024',.5,sss=.1); mk('marigold','#ff8c0a',.6,bump=[('voronoi',60,.7,.01)]); mk('jasmine','#fff6e0',.6); mk('lime','#c8d83a',.4); mk('kumk','#c00a18',.8)
    mk('paint','#b9b2a2',.18,coat=1,spec=.6); mk('carp','#16171c',.12,coat=1,spec=.7); mk('glassd','#0a0d14',.05,coat=1); mk('rubber','#121214',.7); mk('chrome','#d8dce4',.10,1); mk('mirror','#a8b8d0',.02,1); mk('orange','#ff7a10',.2,coat=1,emit=.6); mk('seat','#1a1716',.45,bump=[('noise',90,.2,.004)]); mk('tail','#ff1408',.15,coat=1,emit=6,emitc='#ff1808'); mk('head','#fff2d0',.1,emit=10,emitc='#ffe6b0'); mk('plate','#d8d2c0',.6,noise=(.5,18))
    def ju(g,p,col,tc,sh): f=g('ShaderNodeSeparateColor',{0:g('ShaderNodeVertexColor',layer_name='Col').outputs[0]}).outputs[0]; g.l.new(bl.mixc(g,f,col,(*bl.lin('#a01a1a'),1)),p.inputs['Base Color'])
    M['jute']=S('jute','#b88a50',.9,color2='#d0a468',cscale=7,noise=(.18,40),bump=[('noise',220,.5,.004)],build=ju,sheen=.3); mk('strap','#8a5a2c',.85,bump=[('noise',160,.4,.003)])
    mk('pole','#4a4d55',.5,.4); mk('bulb','#ffb050',.3,emit=30,emitc='#ff9a3a'); mk('concr','#9a968e',.9,color2='#7f7b74',cscale=2,noise=(.2,10),bump=[('noise',18,.4,.015)]); mk('wallp','#c8b48a',.9,color2='#a8987a',cscale=1.5,noise=(.2,8)); mk('trimr','#8a2a1c',.7); mk('posterA','#c8783a',.8,noise=(.4,7)); mk('posterB','#3a7a8a',.8,noise=(.4,7)); mk('posterC','#d8c8a0',.8,noise=(.4,7))
    def idm(g,p,col,tc,sh): v=g('ShaderNodeSeparateColor',{0:g('ShaderNodeVertexColor',layer_name='Col').outputs[0]}); c=bl.mixc(g,v.outputs[0],col,(*bl.lin('#e8b018'),1)); g.l.new(bl.mixc(g,v.outputs[1],c,(*bl.lin('#c00a18'),1)),p.inputs['Base Color'])
    M['idolst']=S('idolst','#3a3634',.55,color2='#4a4440',noise=(.15,18),bump=[('noise',30,.4,.01)],build=idm); mk('idolb','#1b1a1e',.35,coat=.4); mk('silkr','#b01020',.4,sheen=.4); mk('eyew','#f4eee0',.3); mk('iron2','#6a6a72',.4,.8); mk('cane','#b8864a',.8,noise=(.2,30)); mk('mango','#e8a020',.35,color2='#c8501c',cscale=5,sss=.1); mk('guava','#a8c050',.45,color2='#d8d070',cscale=5); mk('chikoo','#9a6a3a',.8,noise=(.15,20))
    mk('woodd','#4a2614',.45,color2='#6a3a1e',cscale=2,noise=(.2,10),coat=.25,bump=[('noise',20,.2,.01)]); mk('woodl','#8a5a30',.5,color2='#a87444',cscale=2,noise=(.2,10),coat=.15); mk('floor','#7a2a1a',.25,color2='#8f3a24',cscale=1.5,coat=.4,noise=(.12,9)); mk('wall','#c9a878',.9,color2='#b89464',cscale=1.0,noise=(.08,6),bump=[('noise',14,.2,.01)]); mk('wallg','#7fa08c',.9,color2='#6a8c7a',cscale=1.0,noise=(.08,6),bump=[('noise',14,.2,.01)]); mk('paper','#efe6d0',.8,noise=(.05,10)); mk('ink','#2a2622',.8); mk('copperv','#c8713a',.25,1,noise=(.2,9),bump=[('voronoi',14,.15,.02)]); mk('glass','#cfe4ea',.05,trans=.9)
    mk('shell','#f0e4d0',.18,coat=.8,color2='#d8b890',cscale=8); mk('mat','#b8863c',.85,noise=(.2,20)); mk('water','#0d3a3a',.03,coat=1); mk('blue','#2a58a0',.3,coat=.6); mk('red','#a81c1c',.5)
    mk('stampg','#4a7a5a',.8); mk('inkb','#1a2a6a',.5); mk('blackg','#0c0c10',.12,coat=1); mk('cbg','#7a1a2a',.6,noise=(.2,8)); mk('news','#d8cfb8',.9,noise=(.06,14)); mk('inkn','#3a3632',.9); mk('inkh','#1e1b19',.9)
    def co(g,p,col,tc,sh): f=g('ShaderNodeSeparateColor',{0:g('ShaderNodeVertexColor',layer_name='Col').outputs[0]}).outputs[0]; g.l.new(bl.mixc(g,f,col,(*bl.lin('#e8dcb8'),1)),p.inputs['Base Color'])
    M['coach']=S('coach','#1f4f8f',.35,coat=.4,noise=(.10,3),build=co); mk('steel','#8a96a4',.35,.6); mk('lampw','#ffe2b0',.4,emit=5,emitc='#ffd090'); mk('coachin','#b8a47c',.7); mk('bamboo','#b08a48',.6,noise=(.2,8)); mk('coir','#5a3a1c',.9,noise=(.3,30),bump=[('noise',80,.6,.01)]); mk('bld','#1c2440',.8); mk('winlit','#ffc070',.5,emit=5,emitc='#ffb050'); mk('paddy','#6a9a2a',.9,color2='#9ab83a',cscale=.6,noise=(.2,6)); mk('waterf','#2a4a5a',.04,coat=1,bump=[('noise',3,.10,.02)]); mk('winglow','#ffbe70',.5,emit=3.2,emitc='#ffab50'); mk('goldthread','#e8b040',.3,1); mk('floors','#4a4440',.18,color2='#5c5550',cscale=1.2,coat=.6,noise=(.15,9)); mk('stoned','#3a3431',.6,color2='#544c46',cscale=2.5,noise=(.2,12),bump=[('noise',20,.4,.02)]); mk('ballast','#6a625a',.95,noise=(.35,9),bump=[('noise',14,1,.08)])
    import mats as _mm; M['silkc']=_mm.silk('silkc','#a80f1e','#7a0814')
    return M
def put(P,M,mw=None,base=60,hide=False,map=None):
    r=[]
    for i,(k,m) in enumerate(P.items()): r.append(bl.add(k,m,M[(map or {}).get(k,k)],pass_index=base+i,mw=mw,hide_cam=hide,sharp=40 if k in('stone','granite','cream','terra','teal','concr','wallp','whitew','goldp','brickr','brickw','trimr','woodd','woodl','plate','brass','iron2') else None))
    return r
