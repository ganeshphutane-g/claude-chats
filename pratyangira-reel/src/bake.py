"""plate baking helper used by sets/*.py"""
import numpy as np,bl,npr,os,cv2,bpy,time
SC=float(os.environ.get('SC','1')); OUT='/tmp/claude-0/s/792872091202/scratchpad/'+('plates/' if SC==1 else 'lo/'); os.makedirs(OUT,exist_ok=True)
class Set:
    def __init__(s,name,os_=1.18,scale=1.0): s.name=name; bl.reset(); s.layers={}; s.os=os_; s.scale=scale*SC; s.cur=None; s.S=bpy.context.scene
    def L(s,name):
        """objects added after this call belong to layer"""
        s._flush(); s.cur=name; s.layers.setdefault(name,[]); s._seen=set(o.name for o in bpy.data.objects); return s
    def _flush(s):
        if s.cur is not None: s.layers[s.cur]+=[o for o in bpy.data.objects if o.name not in s._seen and o.type=='MESH']
    def noshadow(s,k):
        """layer k moves in the edit: it must not leave a baked shadow on the others"""
        s._flush(); s._seen=set(o.name for o in bpy.data.objects)
        for o in s.layers[k]: o['noshadow']=True
    def pts(s,**k):
        """remember world positions of flames etc for the compositor"""
        s.P=getattr(s,'P',{}); s.P.update({a:np.atleast_2d(np.array(b,float)) for a,b in k.items()}); np.savez(OUT+f'{s.name}_pts.npz',**s.P)
    def cam(s,pos,target,lens=35,roll=0): s.lens=lens; s.co=bl.cam(pos,target,lens/s.os,roll=roll); return s.co
    def bake(s,only=None,spp=48,w=1080,h=1920,paint={},per={},prev=True,q=1.0,bounces=4):
        s._flush(); W=int(w*s.os*s.scale/8)*8; H=int(W*h/w/8)*8; bpy.context.view_layer.update()
        Mx=np.array(s.co.matrix_world); ky=2*s.lens/s.os/36.0; K=np.array([ky*H/W,ky,s.os])
        allm=[o for o in bpy.data.objects if o.type=='MESH']
        for k,obs in s.layers.items():
            if only and k not in only: continue
            names=set(o.name for o in obs); hold=set(o.name for h_ in getattr(s,'hold',{}).get(k,[]) for o in s.layers[h_]); o_=per.get(k,{})
            for o in allm: o.visible_shadow=o.visible_diffuse=o.visible_glossy=not(o.get('noshadow',False) and o.name not in names); o.is_holdout=o.name in hold; o.visible_camera=(o.name in names or o.name in hold) and not o.get('nocam',False)
            p=OUT+f'{s.name}_{k}.exr'; bl.render(p,W,H,int(o_.get('spp',spp)*q*(1 if SC==1 else .35)),bounces=bounces); pk={**dict(kuw=4.0),**paint,**o_.get('paint',{})}; pk['kuw']=pk['kuw']*max(SC*s.scale/max(SC,1e-3),.4) if SC!=1 else pk['kuw']; pk['lw']=1.4*(1 if SC==1 else SC*1.3); t=time.time(); r=npr.paint(p,**pk); os.remove(p)
            Z=r['Z']; a=r['alpha']; Zf=np.where(a>.35,Z,1e6).astype(np.float32); Zf=cv2.erode(Zf,np.ones((7,7))); 
            for _ in range(6): Zf=np.where(Zf>9e5,cv2.erode(Zf,np.ones((9,9))),Zf)
            med=float(np.median(Z[a>.5])) if (a>.5).any() else 10; Zf=np.where(Zf>9e5,med,Zf); Zf=cv2.blur(Zf,(3,3))
            np.savez(OUT+f'{s.name}_{k}.npz',groups=np.array(list(r['groups'])),alpha=a.astype(np.float16),Z=Zf,K=K,M=Mx,**{'g_'+g:v.astype(np.float16) for g,v in r['groups'].items()}); print('  paint',k,round(time.time()-t,1),'groups',list(r['groups']),'cov',round(float(a.mean()),3),flush=True)
