import sys; sys.path.insert(0,'/home/user/claude-chats/pratyangira-reel/src')
import numpy as np,cv2
S='/tmp/claude-0/s/792872091202/scratchpad/'
def L(n):
    z=np.load(S+f'plates/{n}.npz',allow_pickle=True); return sum(z['g_'+g].astype(np.float32)*w for g,w in(('amb',1.5),('lampL',1.3),('lampR',1.3),('key',1.6),('rim',1.0),('emit',1))),z['alpha'].astype(np.float32)[...,None]
b,_=L('s11f_back'); g,a=L('s11f_god'); c=b*.55*(1-a)+g; c=np.clip(1-np.exp(-1.5*c),0,1)**(1/2.0); i=(c[...,::-1]*255).astype(np.uint8); h,w=i.shape[:2]; H=int(w*1.27); y=int(.02*h); i=i[y:y+H]; cv2.imwrite(S+'hsrc.png',i)
import sets3; sets3.halftone(S+'hsrc.png',S+'half_new.png')
f=lambda p:cv2.resize(cv2.imread(S+p),(700,889),interpolation=cv2.INTER_AREA); cv2.imwrite(S+'w.png',np.hstack([f('half.png'),f('hsrc.png'),f('half_new.png')]))
