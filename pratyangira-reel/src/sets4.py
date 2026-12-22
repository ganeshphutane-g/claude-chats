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
    W,Ht=3000,3500; y=np.linspace(0,1,Ht)[:,None,None]; x=np.linspace(-1,1,W)[None,:,None]; bg=(np.array([.105,.085,.115])*(1-y)+np.array([.17,.10,.075])*y)*(1.12-.45*x**2); C=np.broadcast_to(bg,(Ht,W,3)).astype(np.float32).copy()
    def T(c): L=c.max(-1,keepdims=True); c=c+(L-c)*.3*np.clip((L-.9)/5,0,1); return np.clip((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0,1)**(1/2.2)
    def put(n,cx,by,h,e=1.0,W_=dict(key=1,rim=.9,rim2=.9,amb=1,emit=.8)):
        d=np.load(PLD+f'cs_{n}.npz',allow_pickle=True); c=sum(d['g_'+str(g)].astype('f4')*W_.get(str(g),1) for g in d['groups'])*e; a=d['alpha'].astype('f4'); k=h/a.shape[0]; c=T(c/np.maximum(a,.02)[...,None]); q=lambda m:cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); c=q(c*a[...,None]); a=q(a)[...,None]; hh,ww=a.shape[:2]; x0,y0=int(cx-ww/2),int(by-hh); X0,Y0=max(x0,0),max(y0,0); X1,Y1=min(x0+ww,W),min(y0+hh,Ht); s=np.s_[Y0-y0:Y1-y0,X0-x0:X1-x0]; C[Y0:Y1,X0:X1]=C[Y0:Y1,X0:X1]*(1-a[s])+c[s]
    put('idolF',520,1290,1130); put('idolQ',1240,1290,1080); put('idolC',1860,1230,1040); put('cosmic',2530,1290,1130)
    for n,cx,h,by in(('nara_rage',430,980,2330),('nara_calm',1060,980,2330),('sharabha',1735,840,2240),('ganda',2590,800,2270)): put(n,cx,by,h)
    for i,n in enumerate(('gou','gouB','old','oldB','mot','fat','gra','gur')): put(n,215+i*367,3420+(-120 if n=='gur' else 0),1050 if n!='gur' else 880)
    im=Image.fromarray((np.clip(C,0,1)*255).astype('u1')); D=ImageDraw.Draw(im); cz=ImageFont.truetype(FD+'Cinzel.ttf',74); cz.set_variation_by_axes([800]); p=lambda s:ImageFont.truetype(FD+'Poppins-Medium.ttf',s); D.text((W/2,60),'CHARACTER SHEET',font=cz,fill=(255,214,140),anchor='mm')
    L=lambda cx,yy,a,b='':(D.text((cx,yy),a,font=p(30),fill=(255,226,176),anchor='mm'),D.text((cx,yy+36),b,font=p(22),fill=(190,170,150),anchor='mm'))
    L(520,1330,'Pratyangira, idol form','lion face, red eyes, gold crown, silk saree'); L(1240,1330,'Three quarter view'); L(1860,1330,'Face lock','never tiger, never human nose'); L(2530,1330,'Cosmic form','sixteen armed, weapons, standing')
    L(430,2350,'Narasimha, rage','no gore'); L(1060,2350,'Narasimha, calm','eyes closed'); L(1735,2350,'Sharabha','one cool wing, one fire wing'); L(2590,2350,'Gandaberunda','two headed, gold and fire')
    for i,(a,b) in enumerate((('Gourish','the grandson'),('Gourish','back, school bag'),('The old man','front'),('The old man','back, as he vanishes'),('Mother',''),('Father',''),('Grandfather',''),('Guru, Palakkad',''))): L(215+i*367,3425,a,b)
    im.save(out)
if __name__=='__main__': bakeall() if sys.argv[1]=='bake' else compose(sys.argv[2])
