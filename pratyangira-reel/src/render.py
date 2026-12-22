"""render.py [jobs] [shot ...]   one lossless-ish segment per shot, resumable; delete seg/<shot>.mp4 to redo a shot.
render.py mux out.mp4            join the segments with the mix"""
import sys,os,subprocess,timeline as TL
from concurrent.futures import ThreadPoolExecutor
S=TL.S; G=S+'seg/'; os.makedirs(G,exist_ok=True); here=os.path.dirname(os.path.abspath(__file__))
def one(k):
    n,a,b=TL.SHOTS[k]; b=TL.DUR if k==len(TL.SHOTS)-1 else TL.SHOTS[k+1][1]; o=G+n+'.mp4'
    if os.path.exists(o): return
    r=subprocess.run([sys.executable,here+'/film.py','range',str(a),str(b),G+n+'.part.mp4'],capture_output=True,text=True)
    if r.returncode==0: os.rename(G+n+'.part.mp4',o)
    print(n,f'{a:.2f}-{b:.2f}','ok' if r.returncode==0 else 'FAIL '+r.stderr[-400:],flush=True)
if sys.argv[1:2]==['mux']:
    open(G+'list.txt','w').write(''.join(f"file '{G}{n}.mp4'\n" for n,_,_ in TL.SHOTS))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',G+'list.txt','-i',here+'/../audio/mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','17','-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-r','60','-g','120','-c:a','aac','-b:a','256k','-ar','48000','-t',str(TL.DUR),'-movflags','+faststart',sys.argv[2]],check=True)
else:
    j=int(sys.argv[1]) if len(sys.argv)>1 else 3; w=sys.argv[2:]
    with ThreadPoolExecutor(j) as p: list(p.map(one,[k for k,(n,_,_) in enumerate(TL.SHOTS) if not w or n in w]))
