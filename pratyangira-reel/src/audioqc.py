import numpy as np,timeline as TL,cv2
m,v=np.load('/tmp/claude-0/s/792872091202/scratchpad/stems.npy'); SR=48000
from scipy.signal import butter,sosfilt,spectrogram
k=butter(2,[300,6000],'band',fs=SR,output='sos'); mm=sosfilt(k,m.mean(1)); vv=sosfilt(k,v.mean(1)); db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for a,b,w in TL.captions():
    i,j=int(w[0][1]*SR),int((b-.25)*SR); r=db(vv[i:j])-db(mm[i:j]*.7/1.12); print(f"{a:6.2f} vo-bed {r:5.1f} dB {'  <<<' if r<9 else ''}  {' '.join(x for x,_ in w)}")
print('bed level per 2s:',[round(db(m[int(t*SR):int((t+2)*SR)].mean(1))) for t in range(0,118,2)])
x=(m*.7+v*1.12).mean(1); f,t,S=spectrogram(x,SR,nperseg=4096,noverlap=2048); y=np.geomspace(40,16000,500); I=np.array([S[np.argmin(abs(f-q))] for q in y]); I=np.clip((10*np.log10(I+1e-12)+100)/70,0,1)[::-1]; cv2.imwrite('/tmp/claude-0/s/792872091202/scratchpad/spec.png',cv2.applyColorMap((cv2.resize(I,(1770,500))*255).astype('u1'),cv2.COLORMAP_INFERNO))
