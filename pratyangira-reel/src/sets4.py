"""character sheet: every locked look on a neutral stage.  python sets4.py bake ; python sets4.py compose out.png"""
import sys,os,numpy as np
S='/tmp/claude-0/s/792872091202/scratchpad/'; PLD=S+os.environ.get('PL','plates')+'/'
def rig(k,z,d,leg):
    leg('AREA',(-d*.9,-d*1.2,z+d*.8),k,'#ffe2c0',d*.22,(0,0,z),'key'); leg('AREA',(d*1.0,d*.7,z+d*.5),k*1.3,'#ffa858',d*.2,(0,0,z),'rim'); leg('AREA',(-d*1.0,d*.7,z+d*.4),k*1.0,'#6f94ff',d*.2,(0,0,z),'rim2')
def bakeall():
    from sets3 import god,idol,new,guru,SIT,gourish,oldman,mother,father,grandpa,rider,IDZ,leg,H,P,pu,bl,A,OLDJ
    def one(n,f,cam,k,z,d,w=700,h=1200,amb=.5,spp=56):
        if os.path.exists(PLD+f'cs_{n}.npz'): return
        s=new('cs',os_=1.0); s.L(n); f(); bl.world('#5a6a98','#a08868',strength=amb,ground='#4a3a30'); rig(k,z,d,leg); s.cam(*cam); s.bake(None,spp=spp,w=w,h=h,paint=dict(kuw=3.5))
    gods=lambda kind,cz,dist,lens,k=5200,w=700,h=1200,x=0,**kw: one(kind,lambda:god(kind,(0,0,0),**kw),((x,-dist,cz-.4),(0,0,cz),lens),k,cz,13,w,h)
    one('idolF',lambda:idol((0,0,0),.165),((0,-3.3,1.25),(0,0,.93),50),85,1.1,1.6,1000,1200); one('idolQ',lambda:idol((0,0,0),.165,r=38),((0,-3.3,1.25),(0,0,.93),50),85,1.1,1.6)
    one('idolC',lambda:idol((0,0,0),.165),((.10,-1.55,1.36),(0,0,1.36),60),85,1.3,1.6); one('cosmic',lambda:god('cosmic',(0,0,0)),((0,-30,-3.6),(0,0,-3.0),50),9000,-2,14,1000,1200)
    gods('nara_rage',-3.4,27,50,k=8000,w=1040); gods('nara_calm',-3.4,27,50,k=8000); one('sharabha',lambda:god('sharabha',(0,0,0)),((0,-36,-2),(0,0,-1.2),50),15000,-1,17,1560,1200); one('ganda',lambda:god("ganda",(0,0,0)),((0,-40,-1),(0,0,-1.2),50),15000,-1,18,1600,1200)
    hum=lambda n,f,cz=.88,dist=4.2,lens=56: one(n,f,((0,-dist,cz+.25),(0,0,cz),lens),95,cz+.3,2.2,560,1200)
    hum('gou',lambda:gourish(r=16,face=.85)); hum('gouB',lambda:gourish(r=200,bag=True)); hum('old',lambda:oldman(r=16,face=.85)); hum('oldB',lambda:oldman(r=196)); hum('mot',lambda:mother(r=16,face=.85)); hum('fat',lambda:father(r=-16,face=.85)); hum('gra',lambda:grandpa(r=16,face=.85)); hum('gur',lambda:guru(r=12),.52,3.9,56)
def compose(out):
    import cv2; from PIL import Image,ImageDraw,ImageFont; FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../fonts/')
    W,Ht=3000,3480; y=np.linspace(0,1,Ht)[:,None,None]; x=np.linspace(-1,1,W)[None,:,None]; bg=(np.array([.105,.085,.115])*(1-y)+np.array([.17,.10,.075])*y)*(1.12-.45*x**2); C=np.broadcast_to(bg,(Ht,W,3)).astype(np.float32).copy()
    yy,xx=np.mgrid[:Ht,:W].astype(np.float32)
    def pool(cx,cy,rx,ry,k=.075): C[:]+=k*np.array([1,.62,.36])*np.exp(-((xx-cx)/rx)**2-((yy-cy)/ry)**2)[...,None]
    def T(c): L=c.max(-1,keepdims=True); c=c+(L-c)*.3*np.clip((L-.9)/5,0,1); return np.clip((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0,1)**(1/2.2)
    def put(n,cx,by,w,h,box=None,W_=dict(key=1,rim=.9,rim2=.9,amb=1,emit=.8)):   # crop to the figure, fit in w x h, stand it on by
        d=np.load(PLD+f'cs_{n}.npz',allow_pickle=True); c=sum(d['g_'+str(g)].astype('f4')*W_.get(str(g),1) for g in d['groups']); a=d['alpha'].astype('f4'); c=T(c/np.maximum(a,.02)[...,None])*a[...,None]
        ys,xs=np.where(a>.1); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; c,a=c[y0:y1,x0:x1],a[y0:y1,x0:x1]; k=min(w/a.shape[1],h/a.shape[0]) if box is None else max(w/a.shape[1],h/a.shape[0]); q=lambda m:cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); c,a=q(c),np.clip(q(a),0,1)[...,None]
        if box: o=(a.shape[1]-w)//2; c,a=c[:h,o:o+w],a[:h,o:o+w]
        hh,ww=a.shape[:2]; X,Y=int(cx-ww/2),by-hh; 
        if box: m=np.zeros((hh,ww),np.uint8); r=46; cv2.rectangle(m,(r,0),(ww-r,hh),255,-1); cv2.rectangle(m,(0,r),(ww,hh-r),255,-1); [cv2.circle(m,p_,r,255,-1,cv2.LINE_AA) for p_ in((r,r),(ww-r-1,r),(r,hh-r-1),(ww-r-1,hh-r-1))]; m=(m/255.)[...,None]; g=np.array([.20,.085,.055])*(1.25-.7*np.linspace(0,1,hh)[:,None,None]); C[Y:by,X:X+ww]=C[Y:by,X:X+ww]*(1-m)+m*(g*(1-a)+c); BX.append((X,Y,X+ww,by)); return
        C[Y:by,X:X+ww]=C[Y:by,X:X+ww]*(1-a)+c
    BX=[]; r1,r2,r3=1130,2110,3300
    for cx in(420,1150,2590): pool(cx,760,420,520)
    for cx in(330,890,1580,2500): pool(cx,1800,380,380)
    for i in range(8): pool(205+i*370,2900,210,480,.05)
    put('idolF',420,r1,640,900); put('idolQ',1130,r1,640,900); put('idolC',1810,r1,580,900,1); put('cosmic',2560,r1,740,900)
    put('nara_rage',330,r2,560,640); put('nara_calm',880,r2,480,640); put('sharabha',1640,r2,920,640); put('ganda',2540,r2,780,640)
    for i,n in enumerate(('gou','gouB','old','oldB','mot','fat','gra','gur')): put(n,205+i*370,r3,330,dict(gou=870,gouB=870,fat=860,gur=470).get(n,800))
    im=Image.fromarray((np.clip(C,0,1)*255).astype('u1')); D=ImageDraw.Draw(im); cz=ImageFont.truetype(FD+'Cinzel.ttf',84); cz.set_variation_by_axes([800]); p=lambda s:ImageFont.truetype(FD+'Poppins-Medium.ttf',s); D.text((W/2,118),'CHARACTER SHEET',font=cz,fill=(255,214,140),anchor='mm')
    for b in BX: D.rounded_rectangle(b,46,outline=(214,160,84),width=4)
    for yl in(1262,2242): D.line((120,yl,W-120,yl),fill=(92,66,52),width=2)
    L=lambda cx,yy,a,b='':(D.text((cx,yy),a,font=p(32),fill=(255,226,176),anchor='mm'),D.text((cx,yy+40),b,font=p(24),fill=(190,170,150),anchor='mm'))
    for cx,a,b in((420,'Pratyangira, idol form','lion face, red eyes, gold crown, silk saree'),(1130,'Three quarter view','lotus seat, trident, snake noose'),(1810,'Face lock','never tiger, never human nose'),(2560,'Cosmic form','sixteen armed, weapons, standing')): L(cx,r1+52,a,b)
    for cx,a,b in((330,'Narasimha, rage','no gore'),(880,'Narasimha, calm','eyes closed'),(1640,'Sharabha','one cool wing, one fire wing'),(2540,'Gandaberunda','two headed, gold and fire')): L(cx,r2+52,a,b)
    for i,(a,b) in enumerate((('Gourish','the grandson'),('Gourish','back, school bag'),('The old man','front'),('The old man','back, as he vanishes'),('Mother',''),('Father',''),('Grandfather',''),('Guru, Palakkad',''))): L(205+i*370,r3+56,a,b)
    im.save(out)
if __name__=='__main__': bakeall() if sys.argv[1]=='bake' else compose(sys.argv[2])
