"""motionqc.py seg.mp4 sheet.png [n]  contact sheet + frame-to-frame jump detector"""
import sys,cv2,numpy as np
c=cv2.VideoCapture(sys.argv[1]); F=[]; D=[]; p=None; n=int(sys.argv[3]) if len(sys.argv)>3 else 16
while 1:
    ok,f=c.read()
    if not ok: break
    g=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA); F.append(g); q=cv2.GaussianBlur(g[60:].astype(np.float32),(0,0),1.5)
    if p is not None: D.append(np.abs(q-p).mean())
    p=q
D=np.array(D); med=np.array([np.median(D[max(0,i-9):i+10]) for i in range(len(D))]); bad=np.where((D>med*2.2+.35))[0]
print(sys.argv[1].split('/')[-1],len(F),'frames  mean diff %.2f max %.2f'%(D.mean(),D.max()),' jumps at', [(int(i)+1,round(float(D[i]),2),round(float(med[i]),2)) for i in bad], ' freezes', int((D<.02).sum()))
ix=np.linspace(0,len(F)-1,n).astype(int); W=8; R=[F[i] for i in ix]; 
while len(R)%W: R.append(R[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+W]) for i in range(0,len(R),W)]))
