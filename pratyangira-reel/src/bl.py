"""Blender (Cycles CPU) wrapper: mesh import, coded materials, light groups, pass output"""
import bpy,numpy as np,math,os,time
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.device='CPU'; s.render.threads_mode='FIXED'; s.render.threads=4
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; return s
EMGRP={}
def lin(h):
    if isinstance(h,str):
        h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
    return tuple(h)
class N:
    """tiny node-graph helper"""
    def __init__(s,tree): s.t=tree; s.n=tree.nodes; s.l=tree.links
    def __call__(s,typ,inp=None,**kw):
        x=s.n.new(typ)
        for k,v in kw.items(): setattr(x,k,v)
        for k,v in (inp or {}).items():
            sk=x.inputs[k]
            if isinstance(v,bpy.types.NodeSocket): s.l.new(v,sk)
            else: sk.default_value=v
        return x
    def ramp(s,fac,stops,mode='EASE'):
        r=s('ShaderNodeValToRGB',{'Fac':fac}); r.color_ramp.interpolation=mode; e=r.color_ramp.elements
        while len(e)<len(stops): e.new(0.5)
        for a,(p,c) in zip(e,stops): a.position=p; c=lin(c); a.color=(*c,1) if len(c)==3 else c
        return r.outputs['Color']
def mat(name,color=(.8,.8,.8),rough=.5,metal=0,spec=.5,noise=None,bump=None,sss=0,sssc=None,attr=False,emit=0,emitc=None,coat=0,sheen=0,alpha=None,trans=0,build=None,aniso=0,color2=None,cscale=3,coords='Object',transl=0):
    """noise=(amount,scale) tonal variation ; bump=[(kind,scale,strength,dist)...] ; attr=True multiplies vertex colour"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; g=N(m.node_tree); g.n.clear()
    out=g('ShaderNodeOutputMaterial'); p=g('ShaderNodeBsdfPrincipled'); tc=g('ShaderNodeTexCoord').outputs[coords]
    col=g('ShaderNodeRGB').outputs[0]; col.default_value=(*lin(color),1)
    if color2 is not None:
        nz=g('ShaderNodeTexNoise',{'Vector':tc,'Scale':cscale,'Detail':6.0,'Roughness':.6}).outputs[0]
        nz=g('ShaderNodeMapRange',{'Value':nz,'From Min':.35,'From Max':.65}).outputs[0]
        col=g('ShaderNodeMix',{'Factor':nz,'A':col,'B':(*lin(color2),1)},data_type='RGBA') if False else mixc(g,nz,col,(*lin(color2),1))
    if attr:
        a=g('ShaderNodeVertexColor',layer_name='Col').outputs[0]; col=mixc(g,1.0,col,a,'MULTIPLY')
    if noise:
        nz=g('ShaderNodeTexNoise',{'Vector':tc,'Scale':noise[1],'Detail':8.0,'Roughness':.65}).outputs[0]
        v=g('ShaderNodeMapRange',{'Value':nz,'From Min':.25,'From Max':.75,'To Min':1-noise[0],'To Max':1+noise[0]}).outputs[0]
        col=g('ShaderNodeVectorMath',{0:col,'Scale':v},operation='SCALE').outputs[0]
    g.l.new(col,p.inputs['Base Color'])
    I=p.inputs; I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Specular IOR Level'].default_value=spec
    I['Coat Weight'].default_value=coat; I['Sheen Weight'].default_value=sheen; I['Anisotropic'].default_value=aniso; I['Transmission Weight'].default_value=trans
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=sssc or (.5,.2,.1); I['Subsurface Scale'].default_value=.1
    if emit: I['Emission Color'].default_value=(*lin(emitc or color),1); I['Emission Strength'].default_value=emit
    if alpha is not None: I['Alpha'].default_value=alpha
    nrm=None
    for b in (bump or []):
        kind,sc,st,di=b[:4]
        if kind=='noise': h=g('ShaderNodeTexNoise',{'Vector':tc,'Scale':sc,'Detail':8.0,'Roughness':.6}).outputs[0]
        elif kind=='voronoi': h=g('ShaderNodeTexVoronoi',{'Vector':tc,'Scale':sc}).outputs['Distance']
        elif kind=='strand':
            uv=g('ShaderNodeUVMap',uv_map='UVMap').outputs[0]
            mp=g('ShaderNodeMapping',{'Vector':uv,'Scale':(sc,1.2,1)}).outputs[0]
            h=g('ShaderNodeTexNoise',{'Vector':mp,'Scale':1.0,'Detail':3.0}).outputs[0]
        elif kind=='weave':
            uv=g('ShaderNodeUVMap',uv_map='UVMap').outputs[0]
            h=g('ShaderNodeTexWave',{'Vector':uv,'Scale':sc,'Distortion':.4}).outputs[0]
        x={'Height':h,'Strength':st,'Distance':di}
        if nrm is not None: x['Normal']=nrm
        nrm=g('ShaderNodeBump',x).outputs[0]
    if nrm is not None: g.l.new(nrm,I['Normal'])
    sh=p.outputs[0]
    if transl:
        tr=g('ShaderNodeBsdfTranslucent',{'Color':col}).outputs[0]; sh=g('ShaderNodeMixShader',{0:transl,1:sh,2:tr}).outputs[0]
    if build: sh=build(g,p,col,tc,sh) or sh
    g.l.new(sh,out.inputs['Surface']); return m
def mixc(g,f,a,b,mode='MIX'):
    x=g.n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode
    for k,val in ((0,f),(6,a),(7,b)):
        if isinstance(val,bpy.types.NodeSocket): g.l.new(val,x.inputs[k])
        else: x.inputs[k].default_value=val
    return x.outputs[2]
def add(name,m,material=None,smooth=True,sharp=None,pass_index=0,hide_cam=False,mw=None):
    V=np.asarray(m['V'],np.float32); Fc=np.asarray(m['F'])
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel())
    if Fc.shape[1]==4:
        q=Fc[:,3]>=0; cnt=np.where(q,4,3); idx=Fc.ravel()[Fc.ravel()>=0]
    else: cnt=np.full(len(Fc),3); idx=Fc.ravel()
    st=np.r_[0,np.cumsum(cnt)[:-1]]
    me.loops.add(len(idx)); me.loops.foreach_set('vertex_index',idx.astype(np.int32)); me.polygons.add(len(cnt)); me.polygons.foreach_set('loop_start',st.astype(np.int32))
    if 'uv' in m and m['uv'] is not None:
        u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.asarray(m['uv'],np.float32)[idx].ravel())
    if 'col' in m:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[m['col'],np.ones(len(V))].astype(np.float32).ravel())
    me.update(calc_edges=True); me.validate()
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if sharp and smooth: me.set_sharp_from_angle(angle=math.radians(sharp))
    if material: me.materials.append(material)
    o.pass_index=pass_index
    if hide_cam: o.visible_camera=False
    if material:
        pn=[n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
        if pn and (pn[0].inputs['Emission Strength'].default_value>0 or pn[0].inputs['Emission Strength'].is_linked): g_=EMGRP.get(material.name,'emit'); group(g_); o.lightgroup=g_
    if mw is not None:
        import mathutils; o.matrix_world=mathutils.Matrix(np.asarray(mw).tolist())
    return o
def inst(o,mw,name=None):
    import mathutils
    c=o.copy(); c.matrix_world=mathutils.Matrix(np.asarray(mw).tolist()); bpy.context.scene.collection.objects.link(c); return c
def M(t=(0,0,0),R=None,s=1):
    m=np.eye(4); R=np.eye(3) if R is None else np.asarray(R); m[:3,:3]=R*np.array(s) if np.ndim(s) else R*s; m[:3,3]=t; return m
def look(o,t,roll=0):
    import mathutils; d=mathutils.Vector(t)-o.location; q=d.to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@mathutils.Matrix.Rotation(roll,3,'Z')).to_euler()
def cam(pos,target,lens=50,fstop=None,focus=None,roll=0,shift=(0,0)):
    c=bpy.data.cameras.new('C'); o=bpy.data.objects.new('C',c); bpy.context.scene.collection.objects.link(o); o.location=pos; look(o,target,roll)
    c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=lens; c.clip_end=5000; c.shift_x,c.shift_y=shift
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus
    bpy.context.scene.camera=o; return o
def group(name):
    vl=bpy.context.view_layer
    if name not in [g.name for g in vl.lightgroups]: vl.lightgroups.add(name=name)
def light(kind,pos,energy,color=(1,1,1),size=.5,target=None,grp='key',angle=60,sizey=None,blend=.5):
    l=bpy.data.lights.new(kind,kind); l.energy=energy; l.color=lin(color); o=bpy.data.objects.new(kind,l); bpy.context.scene.collection.objects.link(o); o.location=pos
    if kind=='AREA':
        l.size=size
        if sizey: l.shape='RECTANGLE'; l.size_y=sizey
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=math.radians(angle); l.spot_blend=blend
    if target is not None: look(o,target)
    group(grp); o.lightgroup=grp; return o
def world(top,horizon=None,strength=1,grp='amb',ground=None):
    w=bpy.context.scene.world; g=N(w.node_tree); g.n.clear(); out=g('ShaderNodeOutputWorld')
    if horizon is None: c=(*lin(top),1)
    else:
        tc=g('ShaderNodeTexCoord').outputs['Generated']; z=g('ShaderNodeSeparateXYZ',{0:tc}).outputs[2]
        z=g('ShaderNodeMapRange',{'Value':z,'From Min':-1,'From Max':1}).outputs[0]
        c=g.ramp(z,[(0,ground or horizon),(.49,ground or horizon),(.52,horizon),(.95,top)])
    b=g('ShaderNodeBackground',{'Color':c,'Strength':strength}); g.l.new(b.outputs[0],out.inputs[0]); group(grp); w.lightgroup=grp
def render(path,w=1080,h=1920,spp=48,bounces=4,transparent=True,percent=100,extra=()):
    s=bpy.context.scene; r=s.render; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=percent; r.film_transparent=transparent; r.use_persistent_data=False
    c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=False; c.max_bounces=bounces; c.diffuse_bounces=min(3,bounces); c.glossy_bounces=3; c.transparent_max_bounces=12; c.transmission_bounces=4
    c.sample_clamp_indirect=3; c.sample_clamp_direct=0; c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=1; c.film_exposure=1
    vl=bpy.context.view_layer; vl.use_pass_z=True; vl.use_pass_normal=True; vl.use_pass_diffuse_color=True; vl.use_pass_glossy_color=True; vl.use_pass_object_index=True; vl.use_pass_emit=True
    vl.use_pass_transmission_color=True
    s.view_settings.view_transform='Raw' if 'Raw' in [v.identifier for v in type(s.view_settings).bl_rna.properties['view_transform'].enum_items] else s.view_settings.view_transform
    im=r.image_settings
    try: im.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIPS'
    r.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); print(f'[render] {os.path.basename(path)} {time.time()-t:.1f}s',flush=True)
