"""quick contact sheet of raw plates (all light groups on)"""
import sys,numpy as np,cv2,glob,npr,os
D='/tmp/claude-0/s/792872091202/scratchpad/'+os.environ.get('PL','lo')+'/'
R=[]
for a in sys.argv[2:]:
    n,*o=a.split(':'); sel=o[0].split(',') if o else None; fs=[f for f in glob.glob(D+n+'_*.npz') if not f.endswith('_pts.npz')]; L=[]
    for f in fs:
        k=os.path.basename(f)[len(n)+1:-4]
        if sel and k not in sel: continue
        d=np.load(f); L.append((float(np.median(d['Z'][d['alpha']>.5])) if (d['alpha']>.5).any() else 0,d))
    L.sort(key=lambda x:-x[0]); im=None
    if sel: L=[next((float(0),np.load(D+f'{n}_{k}.npz')) for _ in [0]) for k in sel]
    for z,d in L:
        c=sum(d['g_'+str(g)].astype(np.float32) for g in d['groups']); al=d['alpha'].astype(np.float32)[...,None]; im=c if im is None else im*(1-al)+c if im.shape==c.shape else im
        if im is c: im=c+np.array([.05,.06,.10])*(1-al)
    y=npr.tonemap(im); y=cv2.resize(y.astype(np.float32),(405,720),interpolation=cv2.INTER_AREA); R.append(y)
npr.save(sys.argv[1],np.concatenate([np.hstack(R[i:i+4]+[np.zeros_like(R[0])]*(4-len(R[i:i+4]) if len(R)>4 else 0)) for i in range(0,len(R),4)]))
