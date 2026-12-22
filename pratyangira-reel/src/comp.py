"""60fps compositor (OpenGL on CPU via moderngl). Plates are reprojected in true 3D from depth, relit per light group, then finished like film."""
import os, numpy as np, moderngl as mg, cv2, math
F=np.float32
VS_Q="#version 330\nin vec2 p; out vec2 uv; void main(){uv=p*.5+.5; gl_Position=vec4(p,0,1);}"
NOISE="""
float h1(vec2 p){p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5; mat2 m=mat2(1.6,1.2,-1.2,1.6); for(int i=0;i<5;i++){s+=a*n2(p); p=m*p; a*=.5;} return s;}
float fbm3(vec2 p){float s=0.,a=.5; mat2 m=mat2(1.6,1.2,-1.2,1.6); for(int i=0;i<3;i++){s+=a*n2(p); p=m*p; a*=.5;} return s;}
"""
NEAR={'s6b_mid':41}  # straight near edges keep their own depth against busy backgrounds
FLAT={"s7c_train":(8.2,10.1)}      # sets whose straight edges matter more than parallax: depth clamped to one slab
GROW={k:161 for k in("s1b","s5a","s6a","s6c","s7b","s8b")}   # pose sequences: draw well past the silhouette, the other pose may move there
VS_L="""#version 330
in vec2 q; in float z; uniform vec2 K; uniform vec2 K2; uniform mat3 R; uniform vec3 C; uniform float t; uniform vec4 sway; uniform vec4 swr; uniform vec3 off; uniform vec4 yr; out vec2 uv; out float vz; out float wy; out float zs;
void main(){ uv=q; zs=z; vec2 s=(q*2.-1.)*vec2(1,-1); vec3 P=vec3(s.x/K.x*z,s.y/K.y*z,-z); wy=dot(yr,vec4(P,1.));
 if(sway.x>0.){ float w=clamp((s.y-swr.x)/max(swr.y-swr.x,1e-3),0.,1.); w*=w; float ph=dot(s,vec2(3.1,2.3))*sway.z+z*.7; P.x+=sway.x*z*w*(sin(t*sway.y+ph)+.5*sin(t*sway.y*2.3+ph*2.1)); P.y+=.35*sway.x*z*w*sin(t*sway.y*1.4+ph*1.7); }
 P=R*(P+off-C); vz=-P.z; gl_Position=vec4(P.x*K2.x,P.y*K2.y,-P.z*(1.0)-0.02+ -P.z*0.0,-P.z); gl_Position.z=(-P.z/400.*2.-1.)*-P.z; }"""
FS_L="""#version 330
in vec2 uv; in float vz; in float wy; in float zs; uniform sampler2D zt; uniform float yc; uniform sampler2D g0,g1,g2,g3,g4,al; uniform vec3 w0,w1,w2,w3,w4; uniform int n; uniform vec4 fog; uniform vec2 fogr; uniform float op; uniform vec3 tint; uniform vec4 rip; uniform vec3 ripp; uniform float t; uniform sampler2D fl; uniform float fk; out vec4 o;
void main(){ if(wy>yc) discard; vec2 uv=1.-abs(1.-abs(uv)); if(fk!=0.) uv+=texture(fl,uv).rg*fk; if(rip.w>0.){ vec2 d=(uv-rip.xy)/vec2(rip.z,rip.z*ripp.z); float r=length(d); float h=0.; vec2 g=vec2(0); for(int i=0;i<3;i++){ float fi=float(i); vec2 c=vec2(sin(fi*2.4+floor(t*.55+fi*.33)*1.7),cos(fi*4.1+floor(t*.55+fi*.33)*2.3))*.45*step(.5,fi); vec2 e=d-c; float q=length(e); float ph=fract(t*.55+fi*.33); float env=exp(-pow((q-ph*1.7)/.22,2.))*(1.-ph); g+=normalize(e+1e-4)*cos((q-ph*1.7)*26.)*env; } g+=.25*vec2(sin(d.y*9.+t*1.7),cos(d.x*8.-t*1.3)); uv+=g*rip.w*rip.z*vec2(1.,ripp.z)*smoothstep(1.02,.8,r); }
 float a=texture(al,uv).r; if(a<.002) discard; vec3 c=texture(g0,uv).rgb*w0; if(n>1)c+=texture(g1,uv).rgb*w1; if(n>2)c+=texture(g2,uv).rgb*w2; if(n>3)c+=texture(g3,uv).rgb*w3; if(n>4)c+=texture(g4,uv).rgb*w4; c*=tint;
 float f=fog.a>0.?fog.a*(1.-exp(-max(vz+texture(zt,uv).r-zs-fogr.x,0.)/fogr.y)):0.;   // per-pixel depth, so mist never bleeds round near things
 c=mix(c,fog.rgb*a,f); o=vec4(c,a)*op; }"""
FS_SKY="""#version 330
in vec2 uv; out vec4 o; uniform vec3 top,mid,bot,cl1,cl2; uniform float t,hor,cloud,stars,speed,scale; uniform vec4 moon; uniform vec3 moonc; uniform vec2 off; uniform float asp;"""+NOISE+"""
void main(){ vec2 p=uv+off; float y=(p.y-hor)/(1.-hor); vec3 c=y>0.?mix(mid,top,smoothstep(0.,.9,y)):mix(mid,bot,smoothstep(0.,-.35,y)); vec2 q=vec2(p.x*asp,p.y);
 if(stars>0.){ for(int k=0;k<2;k++){vec2 g=q*(k==0?70.:130.); vec2 i=floor(g),f=fract(g)-.5; float r=h1(i+float(k)*17.); if(r>.93){ vec2 j=(vec2(h1(i+3.1),h1(i+7.7))-.5)*.6; float d=length(f-j); c+=stars*vec3(.8,.9,1.2)*smoothstep(.10,.0,d)*(r-.93)*18.*(.6+.4*sin(t*(1.+4.*r)+r*90.))*smoothstep(0.,.4,y);} } }
 if(moon.z>0.){ float d=length(q-moon.xy*vec2(asp,1)); c+=moonc*(smoothstep(moon.z,moon.z*.93,d)*(1.-.25*fbm3(q*30.))+.22*exp(-d/moon.z*.55)+.05*exp(-d/moon.z*.12)); }
 if(cloud>0.){ vec2 s=vec2(q.x*1.2,q.y*2.6)*scale+vec2(t*speed,0); float f=fbm(s+fbm3(s*1.7+t*speed*.6)*.9); float m=smoothstep(.42,.80,f)*cloud*smoothstep(-.05,.18,y); float lit=smoothstep(.0,.35,fbm3(s+vec2(.10,.22))-f+.18); c=mix(c,mix(cl2,cl1,lit),m); }
 o=vec4(max(c,0.),1); }"""
FS_FLAME="""#version 330
in vec2 uv; out vec4 o; uniform float t,seed,big,I; uniform vec3 tint;"""+NOISE+"""
void main(){ vec2 p=uv*2.-1.; float y=uv.y; if(big<.5){ float sw=(n2(vec2(t*2.1,seed))-.5)*.45+(n2(vec2(t*6.3,seed+4.))-.5)*.16; p.x+=sw*y*y; float hgt=.86+.14*n2(vec2(t*5.,seed+9.)); float yy=y/hgt; float w=.40*pow(max(yy*1.0,0.),.45)*pow(max(1.-yy,0.),.80)*1.75; float d=abs(p.x)/max(w,1e-3); float body=smoothstep(1.,.35,d)*step(yy,1.)*smoothstep(.0,.05,yy); float core=smoothstep(.75,.0,d)*smoothstep(1.,.25,yy)*smoothstep(.05,.22,yy);
  vec3 c=mix(vec3(1.,.28,.04),vec3(1.,.66,.20),smoothstep(1.,.2,d))*body*1.6+vec3(1.,.86,.55)*core*2.6; c+=vec3(.10,.22,.9)*smoothstep(.16,.02,yy)*smoothstep(1.,.2,d)*.6*smoothstep(0.,.03,yy); o=vec4(c*I*tint,clamp(body*.35,0.,1.)); }
 else { vec2 q=vec2(p.x*1.15,y*1.5); float s=seed*7.13; float f1=fbm(q*vec2(2.2,1.5)+vec2(s,-t*1.75)); float f2=fbm(q*vec2(4.6,3.0)+vec2(s*2.,-t*3.0)+f1*1.4); float w=mix(.86,.16,pow(y,.75)); float x=p.x+(f1-.5)*1.05*y; float e=1.-abs(x)/w; float v=e*1.05-y*.52+(f2-.5)*1.45-.08; v*=smoothstep(1.,.65,y)*smoothstep(1.02,.7,abs(p.x)); float m=smoothstep(.02,.30,v); vec3 c=mix(vec3(.75,.06,.005),vec3(1.,.30,.03),smoothstep(.05,.35,v)); c=mix(c,vec3(1.,.66,.18),smoothstep(.28,.62,v)); c=mix(c,vec3(1.,.88,.52),smoothstep(.66,1.10,v)); o=vec4(c*m*(1.+1.7*smoothstep(.2,.95,v))*I*tint,m*.55); } }"""
FS_SPR="""#version 330
in vec2 uv; in vec4 col; in vec2 par; out vec4 o; void main(){ vec2 p=uv*2.-1.; float d=length(p); float s=par.x; float a; if(par.y<-.5){ a=(1.-d*d); a=max(a,0.); o=vec4(col.rgb,1.)*a*a*col.a; return; } if(par.y<.5) a=exp(-d*4.2)*(1.-d*d)*(1.-d*d)*step(d,1.)*1.15; else if(par.y<1.5) a=smoothstep(1.,1.-s,d)*(.70+.30*smoothstep(.55,.95,d)); else { vec2 q=p; q.x*=1.6+q.y*.5; a=smoothstep(1.,.86,length(q)); a*=.75+.25*smoothstep(.0,.08,abs(p.x)); } vec3 k=col.rgb; if(par.y>2.5){ float y=p.y,cx=.42*y*y-.18,w=.44*sqrt(max(0.,1.-pow((y+.08)/.80,2.)))*mix(.30,1.,smoothstep(-.9,.4,y)); float b=smoothstep(w+.07,w-.05,abs(p.x-cx))*smoothstep(0.,.05,w); float st=smoothstep(.15,.06,abs(p.x-cx-.05))*smoothstep(.62,.68,y)*smoothstep(1.,.95,y); float sh=clamp(1.-(p.x-cx)/max(w,.05)*.55,.35,1.5); k=mix(col.rgb*sh+vec3(1.,.75,.6)*.35*exp(-pow((p.x-cx+.45*w)/.07,2.))*b,vec3(.10,.20,.03),st*(1.-b)); a=max(b,st); } o=vec4(k*a*col.a,(par.y>1.5?a*col.a:0.)); }"""
VS_SPR="""#version 330
in vec2 p; in vec4 i_pos; in vec4 i_col; in vec4 i_par; out vec2 uv; out vec4 col; out vec2 par; uniform float asp; void main(){ uv=p*.5+.5; col=i_col; par=i_par.xy; float a=i_par.z; vec2 q=vec2(p.x*i_pos.z*i_par.w,p.y*i_pos.z); q=vec2(q.x*cos(a)-q.y*sin(a),q.x*sin(a)+q.y*cos(a)); gl_Position=vec4(i_pos.xy+q*vec2(1./asp,1.),0,1);}"""
FS_FOG="""#version 330
in vec2 uv; out vec4 o; uniform float t,den,scale,speed,seed,asp; uniform vec3 col; uniform vec4 band; uniform vec2 off;"""+NOISE+"""
void main(){ vec2 q=(vec2(uv.x*asp,uv.y)+off)*scale; float f=fbm(q*vec2(1.,1.9)+vec2(t*speed+seed,seed)+.8*fbm3(q*1.3-vec2(t*speed*.7,-t*speed*.25))); float m=smoothstep(band.x,band.y,uv.y)*smoothstep(band.w,band.z,uv.y); float a=clamp(den*m*smoothstep(.22,.85,f),0.,1.); o=vec4(col*a,a); }"""
FS_RAY="""#version 330
in vec2 uv; out vec4 o; uniform vec2 src; uniform float t,I,asp,freq,spread,seed,len; uniform vec2 dir; uniform vec3 col;"""+NOISE+"""
void main(){ vec2 d=vec2((uv.x-src.x)*asp,uv.y-src.y); float r=length(d); float a=atan(d.x,-d.y)-atan(dir.x,-dir.y); a=mod(a+3.14159,6.28318)-3.14159; float s=n2(vec2(a*freq+seed,t*.12))*.65+n2(vec2(a*freq*2.7+seed*3.,t*.2+5.))*.35; s=smoothstep(.22,.98,s); float m=exp(-a*a/(spread*spread))*exp(-r/len)*smoothstep(.02,.42,r); float dust=.8+.4*fbm3(uv*vec2(asp,1)*5.+vec2(t*.05,-t*.03)); o=vec4(col*I*s*m*dust,0); }"""
FS_COPY="#version 330\nin vec2 uv; uniform sampler2D s; uniform float k; out vec4 o; void main(){o=texture(s,uv)*k;}"
FS_BLUR="""#version 330
in vec2 uv; uniform sampler2D s; uniform vec2 px; uniform float r; uniform float hl; out vec4 o;
void main(){ vec4 c=vec4(0); float w=0.; for(int i=0;i<40;i++){ float k=(float(i)+.5)/40.; float a=float(i)*2.39996; vec2 d=vec2(cos(a),sin(a))*sqrt(k)*r; vec4 q=texture(s,uv+d*px); float l=max(q.r,max(q.g,q.b)); float ww=1.+hl*clamp(l-.7,0.,4.); c+=q*ww; w+=ww; } o=c/w; }"""
FS_G="#version 330\nin vec2 uv; uniform sampler2D s; uniform vec2 d; out vec4 o; void main(){ vec4 c=texture(s,uv)*.227; vec2 a=d*1.3846,b=d*3.2308; c+=(texture(s,uv+a)+texture(s,uv-a))*.3162+(texture(s,uv+b)+texture(s,uv-b))*.0703; o=c;}"
FS_TH="#version 330\nin vec2 uv; uniform sampler2D s; uniform float th; out vec4 o; void main(){ vec3 c=texture(s,uv).rgb; float l=max(c.r,max(c.g,c.b)); o=vec4(min(c*smoothstep(th*.6,th*1.6,l),vec3(12.)),1);}"
FS_POST="""#version 330
in vec2 uv; uniform sampler2D s,b1,b2,b3,b4,txt; uniform float t,bloom,vig,grain,ca,expo,fade,flash,asp,sat,con,txtop; uniform vec3 lift,gain,flashc; uniform vec4 shock; uniform vec2 shake; out vec4 o;"""+NOISE+"""
vec3 T(vec3 x){ x=max(x,0.); float L=max(x.r,max(x.g,x.b)); x=mix(x,vec3(L),.30*smoothstep(.9,6.,L)); float q_=x.g/max(x.r,1e-4); x.g-=max(x.g-x.r*.86,0.)*smoothstep(.25,.75,1.-x.b/max(x.r,1e-4))*(1.-smoothstep(.94,1.16,q_)); vec3 y=clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); y.g-=max(y.g-y.r*.78,0.)*smoothstep(.12,.45,1.-y.b/max(y.r,1e-4))*(1.-smoothstep(.94,1.16,q_)); return y;} 
void main(){ vec2 u=uv+shake; vec2 c=u-.5; float r2=dot(c*vec2(asp,1.),c*vec2(asp,1.));
 if(shock.w>0.){ vec2 d=(u-shock.xy)*vec2(asp,1.); float r=length(d); float k=exp(-pow((r-shock.z)/.055,2.))*shock.w*smoothstep(.22,.42,shock.z)*smoothstep(.20,.36,r); u-=normalize(d+1e-5)*k*.035/vec2(asp,1.); }
 vec2 e=c*ca*(.4+3.*r2); vec3 x=vec3(texture(s,u-e).r,texture(s,u).g,texture(s,u+e).b);
 x+=bloom*(texture(b1,u).rgb*.30+texture(b2,u).rgb*.28+texture(b3,u).rgb*.24+texture(b4,u).rgb*vec3(1.1,.9,.85)*.22);
 x*=expo; x*=1.-vig*smoothstep(.10,.85,r2*1.35); x=mix(x*(1.+flash*flash*7.+flash*3.*step(flash,.999)),flashc*(1.+flash*flash*3.),smoothstep(.0,1.,flash)*flash+flash*.10*(1.-flash)); 
 x=T(x); x=pow(x,vec3(1./2.2)); float l=dot(x,vec3(.3,.59,.11)); x=mix(vec3(l),x,sat); x=(x-.5)*con+.5; x=x*gain+lift*(1.-x); 
 float g=(h1(uv*vec2(1080,1920)+fract(floor(t*24.)*.317)*97.)+h1(uv*vec2(540,960)+fract(floor(t*24.)*.731)*53.))*.5-.5; x+=g*grain*(1.-.6*l)*1.6; x*=fade;
 vec4 tx=texture(txt,vec2(uv.x,1.-uv.y)); x=x*(1.-tx.a*txtop)+tx.rgb*txtop; x+=(h1(gl_FragCoord.xy+t)-.5)/255.; o=vec4(clamp(x,0.,1.),1); }"""
def rot3(p=0,y=0,r=0):
    p,y,r=np.radians([p,y,r]); cx,sx,cy,sy,cz,sz=math.cos(p),math.sin(p),math.cos(y),math.sin(y),math.cos(r),math.sin(r)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
class Plate: pass
class Comp:
    def __init__(s,w=1080,h=1920,ss=1.0):
        s.w,s.h=w,h; s.c=c=mg.create_standalone_context(backend='egl'); s.asp=w/h; s.q=c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],F).tobytes()); s.P={}; s.V={}
        for k,f in dict(sky=FS_SKY,flame=FS_FLAME,fog=FS_FOG,ray=FS_RAY,copy=FS_COPY,blur=FS_BLUR,g=FS_G,th=FS_TH,post=FS_POST).items(): s.P[k]=c.program(vertex_shader=VS_Q,fragment_shader=f); s.V[k]=c.vertex_array(s.P[k],[(s.q,'2f','p')])
        s.P['fl']=c.program(vertex_shader="#version 330\nin vec2 p; out vec2 uv; uniform vec4 box; uniform vec2 rr; uniform float asp; void main(){uv=p*.5+.5; vec2 q=vec2(p.x*box.z,(p.y*.5+.5)*box.w); q=vec2(q.x*rr.x-q.y*rr.y,q.x*rr.y+q.y*rr.x); gl_Position=vec4(box.xy+q*vec2(1./asp,1.),0,1);}",fragment_shader=FS_FLAME); s.V['fl']=c.vertex_array(s.P['fl'],[(s.q,'2f','p')])
        s.P['L']=c.program(vertex_shader=VS_L,fragment_shader=FS_L); s.P['S']=c.program(vertex_shader=VS_SPR,fragment_shader=FS_SPR); s.ib=c.buffer(reserve=4*12*4000,dynamic=True); s.V['S']=c.vertex_array(s.P['S'],[(s.q,'2f','p'),(s.ib,'4f 4f 4f/i','i_pos','i_col','i_par')])
        T=lambda w,h,d='f2':c.texture((w,h),4,dtype=d); 
        def fb(w,h,depth=False,d='f2'): t=T(w,h,d); t.repeat_x=t.repeat_y=False; f=c.framebuffer([t],c.depth_renderbuffer((w,h)) if depth else None); f.t=t; return f
        s.H=[fb(w,h) for _ in range(2)]; s.Lr=fb(w,h,True); s.h1=fb(w//2,h//2); s.h2=fb(w//2,h//2); s.q1=fb(w//4,h//4); s.q2=fb(w//4,h//4); s.fg=fb(w//3,h//3); s.B=[(fb(w//k,h//k),fb(w//k,h//k)) for k in(4,8,16,32)]; s.out=fb(w,h,d='f1'); s.txt=c.texture((w,h),4,dtype='f1'); s.cur=s.H[0]; s.plates={}; s.fl={}; s.fbk=fb
        s.setcam(None)
    def u(self,prog,**kw):
        p=self.P[prog]
        for a,v in kw.items():
            if a in p: p[a].value=tuple(float(x) for x in v) if np.ndim(v) else v
    def load(s,path,zs=9.0):
        if path in s.plates: return s.plates[path]
        d=np.load(path,allow_pickle=True); p=Plate(); p.groups=[str(x) for x in d['groups']]; al=d['alpha'].astype(F); H,W=al.shape; p.tex={}
        for g in p.groups:
            v=d['g_'+g].astype(F); m=v.max(-1,keepdims=True); k=np.where(m>1.4,(1.4+(m-1.4)/(1+.55*(m-1.4)))/np.maximum(m,1e-6),1.0) if g!='emit' else 1.0; v=v*k
            t=s.c.texture((W,H),3,d['g_'+g].astype(np.float16).tobytes(),dtype='f2',alignment=1 if (W*6)%4 else 4) if False else s.c.texture((W,H),4,np.dstack([v,al]).astype(np.float16).tobytes(),dtype='f2'); t.repeat_x=t.repeat_y=False; t.filter=(mg.LINEAR,mg.LINEAR); p.tex[g]=t
        p.al=s.c.texture((W,H),1,al.astype(np.float16).tobytes(),dtype='f2',alignment=1 if W%2 else 2); p.al.repeat_x=p.al.repeat_y=False
        p.K=d['K']; p.M=d['M']; Z=d['Z'].astype(F); nm=os.path.basename(path)[:-4]
        if nm in FLAT: Z=np.clip(Z,*FLAT[nm])
        p.zt=s.c.texture((W,H),1,Z.astype(F).tobytes(),dtype='f4'); p.zt.filter=(mg.LINEAR,mg.LINEAR); p.zt.repeat_x=p.zt.repeat_y=False; k_=max(zs*W/1274,1); Z=cv2.erode(Z,np.ones((NEAR[nm],)*2)) if nm in NEAR else Z; lz=np.log(np.maximum(Z,1e-3)); m_=np.clip(al,0,1)**2+2e-5; lz=cv2.GaussianBlur(lz*m_,(0,0),k_)/cv2.GaussianBlur(m_,(0,0),k_); Z=np.exp(lz); st=4; ys=np.linspace(0,H-1,H//st+1); xs=np.linspace(0,W-1,W//st+1); zz=Z[np.round(ys).astype(int)][:,np.round(xs).astype(int)]; am=cv2.dilate((al>.003).astype(np.uint8),np.ones((GROW.get(nm[:3],9),)*2))[np.round(ys).astype(int)][:,np.round(xs).astype(int)]>0
        nx,ny=len(xs)+2,len(ys)+2; q=np.stack(np.meshgrid((xs+.5)/W,(ys+.5)/H),-1).reshape(-1,2); q[:,0]=np.where(q[:,0]<1/W,0,np.where(q[:,0]>1-1/W,1,q[:,0])); q[:,1]=np.where(q[:,1]<1/H,0,np.where(q[:,1]>1-1/H,1,q[:,1])); ny_,nx_=len(ys),len(xs); q=np.pad(q.reshape(ny_,nx_,2),((1,1),(1,1),(0,0)),mode='edge'); q[0,:,1]=-.16; q[-1,:,1]=1.16; q[:,0,0]=-.16; q[:,-1,0]=1.16; q=q.reshape(-1,2); zz=np.pad(zz,1,mode='edge'); am=np.pad(am,1,mode='edge'); vb=np.c_[q,zz.ravel()].astype(F)
        i,j=np.meshgrid(np.arange(ny-1),np.arange(nx-1),indexing='ij'); k=am[:-1,:-1]|am[1:,:-1]|am[:-1,1:]|am[1:,1:]; i,j=i[k],j[k]; a=i*nx+j; ix=np.stack([a,a+nx,a+1,a+1,a+nx,a+nx+1],1).astype(np.int32)
        p.vao=None if not len(ix) else s.c.vertex_array(s.P['L'],[(s.c.buffer(vb.tobytes()),'2f 1f','q','z')],s.c.buffer(ix.tobytes())); p.zmed=float(np.median(Z[al>.5])) if (al>.5).any() else 10; s.plates[path]=p; return p
    def morph(s,pa,pb,fa,fb,f,w,t=0,pos=None,**kw):
        """in-between of two baked animation states: both are bent along optical flow to the same pose, then blended (alpha-correct)"""
        sm=lambda x:(lambda y:y*y*(3-2*y))(min(max(x,0),1)); oa,ob=1-sm(2*f-1),sm(2*f); op=kw.get('op',1)
        if pos is not None:   # rigid pieces with known paths: exact flow, nearest piece wins
            v=[]
            for P in pos: a=(np.linalg.inv(pa.M)[:3,:3]@P.T).T+np.linalg.inv(pa.M)[:3,3]; v.append(np.stack([(a[:,0]*pa.K[0]/-a[:,2]+1)/2,(1-a[:,1]*pa.K[1]/-a[:,2])/2],1))
            h,w_=960,540; g=np.stack(np.meshgrid((np.arange(w_)+.5)/w_,(np.arange(h)+.5)/h),-1).astype(F).reshape(-1,2); near=lambda x,c:(((x[:,None]-c)*np.array([1,16/9],F))**2).sum(-1).argmin(-1)
            v=[a.astype(F) for a in v]; i=near(g,v[0]*(1-f)+v[1]*f); m=(v[1]-v[0])[i]
            if 'pos' not in s.fl:
                s.fl['pos']=[s.c.texture((w_,h),2,dtype='f2') for _ in(0,1)]
                for x in s.fl['pos']: x.filter=(mg.NEAREST,mg.NEAREST)
            for x,P,k,p,o in zip(s.fl['pos'],v,(-f,1-f),(pa,pb),(oa,ob)):
                d=m*k; d=np.where((near(g+d,P)==i)[:,None],d,np.array([.012,.5],F)-g); x.write(d.astype(np.float16).tobytes()); s.layer(p,w,t,flow=x,fk=1.0,**{**kw,'op':o*op})   # pixels that belong to a neighbour point at an empty corner
            return
        k=(pa,pb)
        if k not in s.fl:
            I=[]
            for q in(fa,fb):
                d=np.load(q,allow_pickle=True); c=sum(d['g_'+str(g)].astype(F) for g in d['groups']); a=d['alpha'].astype(F)[...,None]; c=np.clip(c*1.3,0,1)**.45*np.minimum(a*4,1)+(1-a)*.42*np.array([.2,1.0,.6],F); I.append(cv2.resize((np.clip(c,0,1)*255).astype(np.uint8),(c.shape[1]//2,c.shape[0]//2),interpolation=cv2.INTER_AREA))
            g=[cv2.cvtColor(x,cv2.COLOR_RGB2GRAY) for x in I]; D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(1); D.setVariationalRefinementIterations(5); o=[]
            for a,b in((0,1),(1,0)): v=D.calc(g[a],g[b],None); v=cv2.GaussianBlur(cv2.medianBlur(v,5),(0,0),2.0); h,w_=v.shape[:2]; v=v/np.array([w_,h],F); x=s.c.texture((w_,h),2,v.astype(np.float16).tobytes(),dtype='f2'); x.filter=(mg.LINEAR,mg.LINEAR); x.repeat_x=x.repeat_y=False; o.append(x)
            s.fl[k]=o
        a,b=s.fl[k]; s.layer(pa,w,t,flow=a,fk=-f,**{**kw,'op':oa*op}); s.layer(pb,w,t,flow=b,fk=-(1-f),**{**kw,'op':ob*op})
    def unload(s):
        for o in s.fl.values(): [x.release() for x in o]
        s.fl={}
        for p in s.plates.values(): [t.release() for t in p.tex.values()]; p.al.release(); p.vao and p.vao.release()
        s.plates={}
    # camera
    def setcam(s,p,pos=(0,0,0),rot=(0,0,0),zoom=1.0,fov=None):
        """pos in baked camera space (x right,y up,z back)"""
        s.C=np.array(pos,F); s.R=rot3(*rot).astype(F)
        if p is not None: s.K=p.K; s.M=np.linalg.inv(p.M); k=(s.K[1]*float(p.K[2]) if len(p.K)>2 else s.K[1])*zoom; s.K2=np.array([k/s.asp,k],F)
    def proj(s,P):
        P=np.atleast_2d(np.array(P,float)); q=(s.M[:3,:3]@P.T).T+s.M[:3,3]; q=(s.R@(q-s.C).T).T; z=np.maximum(-q[:,2],1e-3); return np.stack([q[:,0]*s.K2[0]/z,q[:,1]*s.K2[1]/z,z],1)
    # passes
    def begin(s,i=0): s.cur=s.H[i]; s.cur.use(); s.c.disable(mg.BLEND|mg.DEPTH_TEST); s.c.clear(0,0,0,1)
    def over(s): s.c.enable(mg.BLEND); s.c.disable(mg.DEPTH_TEST); s.c.blend_func=(mg.ONE,mg.ONE_MINUS_SRC_ALPHA)
    def add(s): s.c.enable(mg.BLEND); s.c.disable(mg.DEPTH_TEST); s.c.blend_func=(mg.ONE,mg.ONE)
    def sky(s,t,top,mid,bot,cl1=(1,1,1),cl2=(.5,.5,.6),hor=.4,cloud=.5,stars=0,speed=.01,scale=2.0,moon=(0,0,0,0),moonc=(1,1,1),off=(0,0)):
        s.cur.use(); s.c.disable(mg.BLEND|mg.DEPTH_TEST); s.u('sky',t=t,top=top,mid=mid,bot=bot,cl1=cl1,cl2=cl2,hor=hor,cloud=cloud,stars=float(stars),speed=speed,scale=scale,moon=moon,moonc=moonc,off=off,asp=s.asp); s.V['sky'].render(mg.TRIANGLE_STRIP)
    def layer(s,p,w,t=0,blur=0,sway=(0,1,1),swr=(-1,1),fog=(0,0,0,0),fogr=(0,10),op=1.0,tint=(1,1,1),hl=.6,off=(0,0,0),rip=(0,0,0,0),ripp=(0,0,1),flow=None,fk=0.0,add=False,front=None):
        """front: draw only what lies nearer than this world y, to put a wall back over flames"""
        g=[k for k in p.groups if np.max(w.get(k,0))>1e-4][:5]
        if op<=.002 or p.vao is None: return
        tg=s.Lr; tg.use(); s.c.disable(mg.BLEND); s.c.enable(mg.DEPTH_TEST); s.c.clear(0,0,0,0,depth=1.0); P=s.P['L']
        for i,k in enumerate(g): p.tex[k].use(i); 
        for i in range(5): 
            if f'g{i}' in P: P[f'g{i}'].value=min(i,max(len(g)-1,0))
            v=w[g[i]] if i<len(g) else 0; v=np.broadcast_to(np.array(v,float),(3,))
            if f'w{i}' in P: P[f'w{i}'].value=tuple(v)
        if not g: p.tex[p.groups[0]].use(0)
        p.al.use(6); P['al'].value=6; p.zt.use(8); P['zt'].value=8; P['fl'].value=7; P['fk'].value=float(fk) if flow is not None else 0.0
        if flow is not None: flow.use(7)
        P['n'].value=max(len(g),1); P['K'].value=(float(p.K[0]),float(p.K[1])); P['K2'].value=tuple(map(float,s.K2)); P['R'].write(s.R.T.astype(F).tobytes()); P['C'].value=tuple(map(float,s.C)); s.u('L',off=off,rip=rip,ripp=ripp,t=float(t),sway=(*sway,0),swr=(*swr,0,0),fog=fog,fogr=fogr,op=1.0,tint=tint,yr=p.M[1] if front is not None else (0,0,0,0),yc=float(front) if front is not None else 1.0); p.vao.render(mg.TRIANGLES)
        s.c.disable(mg.DEPTH_TEST); src=tg.t
        if blur>.4: src=s._blur(tg.t,blur,hl)
        s.cur.use(); s.over(); src.use(0); s.u('copy',s=0,k=float(op)); s.V['copy'].render(mg.TRIANGLE_STRIP)
    def _blur(s,tex,r,hl=.6):
        s.c.disable(mg.BLEND); small=r>9; a,b=(s.q1,s.q2) if small else (s.h1,s.h2); d=4 if small else 2; s.h1.use(); tex.use(0); s.u('copy',s=0,k=1.0); s.V['copy'].render(mg.TRIANGLE_STRIP); t=s.h1.t
        if small: s.q1.use(); t.use(0); s.V['copy'].render(mg.TRIANGLE_STRIP); t=s.q1.t
        o=b; o.use(); t.use(0); s.u('blur',s=0,px=(1/o.width,1/o.height),r=float(r/d),hl=float(hl)); s.V['blur'].render(mg.TRIANGLE_STRIP); a.use(); o.t.use(0); s.u('blur',s=0,px=(1/o.width,1/o.height),r=float(r/d*.35),hl=0.0); s.V['blur'].render(mg.TRIANGLE_STRIP); return a.t
    def flame(s,P,h,t,seed=0,big=False,I=1.0,tint=(1,1,1),w=None,lean=0):
        """h world height"""
        for i,q in enumerate(s.proj(P)):
            hh=h*s.K2[1]/q[2]; ww=(w or (h*.30 if not big else h*.42))*s.K2[1]/q[2]
            if abs(q[0])>1.6 or q[2]<.02: continue
            s.cur.use(); s.over(); s.u('fl',box=(q[0],q[1],ww,hh),asp=s.asp,t=float(t),seed=float(seed+i*3.7),big=1.0 if big else 0.0,I=float(I),tint=tint,rr=(math.cos(lean),math.sin(lean))); s.V['fl'].render(mg.TRIANGLE_STRIP)
    def sprites(s,pos,col,par):
        """pos (n,4): ndc x,y,size(ndc h) ; col rgba ; par soft,kind(0 glow,1 bokeh,2 petal),rot,aspect"""
        n=len(pos); 
        if not n: return
        a=np.concatenate([np.asarray(pos,F).reshape(n,-1)[:,:3],np.zeros((n,1),F),np.asarray(col,F),np.asarray(par,F)],1).astype(F); s.ib.write(a.tobytes()); s.cur.use(); s.over(); s.u('S',asp=s.asp); s.V['S'].render(mg.TRIANGLE_STRIP,instances=n)
    def glow(s,P,r,col,I=1.0):
        q=s.proj(P); n=len(q); s.sprites(np.stack([q[:,0],q[:,1],np.full(n,1.)*r*s.K2[1]/q[:,2]],1),np.tile([*col,I],(n,1)),np.tile([.5,0,0,1],(n,1)))
    def shade(s,P,r,w,I=.6,col=(.02,.015,.02)):
        """soft contact shadow on the ground under something that moves; r height, w width/height"""
        q=s.proj(P); n=len(q); s.sprites(np.stack([q[:,0],q[:,1],np.full(n,1.)*r*s.K2[1]/q[:,2]],1),np.tile([*(np.array(col)),I],(n,1)),np.tile([.5,-1,0,w],(n,1)))
    def fog(s,t,col,den=.5,band=(-.1,.0,.4,.7),scale=2.,speed=.05,seed=0,off=(0,0)):
        s.fg.use(); s.c.disable(mg.BLEND); s.c.clear(0,0,0,0); s.u('fog',t=t,den=den,col=col,band=band,scale=scale,speed=speed,seed=seed,off=off,asp=s.asp); s.V['fog'].render(mg.TRIANGLE_STRIP); s.cur.use(); s.over(); s.fg.t.use(0); s.u('copy',s=0,k=1.0); s.V['copy'].render(mg.TRIANGLE_STRIP)
    def rays(s,t,src,dir,col,I=.5,spread=.5,freq=14,length=1.2,seed=0):
        s.fg.use(); s.c.disable(mg.BLEND); s.c.clear(0,0,0,0); s.u('ray',t=t,src=src,dir=dir,col=col,I=I,spread=spread,freq=freq,len=length,seed=seed,asp=s.asp); s.V['ray'].render(mg.TRIANGLE_STRIP); s.cur.use(); s.add(); s.fg.t.use(0); s.u('copy',s=0,k=1.0); s.V['copy'].render(mg.TRIANGLE_STRIP)
    def mix(s,k):
        """blend H[1] over H[0] by k"""
        s.cur=s.H[0]; s.cur.use(); s.c.enable(mg.BLEND); s.c.blend_func=(mg.CONSTANT_ALPHA,mg.ONE_MINUS_CONSTANT_ALPHA) if hasattr(mg,'CONSTANT_ALPHA') else (mg.ONE,mg.ONE_MINUS_SRC_ALPHA); s.H[1].t.use(0); 
        if not hasattr(mg,'CONSTANT_ALPHA'): s.u('copy',s=0,k=float(k)); s.V['copy'].render(mg.TRIANGLE_STRIP)
    def post(s,t,text=None,bloom=.55,vig=.55,grain=.035,ca=.0022,expo=1.0,fade=1.0,flash=0.0,flashc=(1,1,1),sat=1.05,con=1.04,lift=(0.0,.004,.012),gain=(1.0,1.0,1.0),shock=(0,0,0,0),shake=(0,0),txtop=1.0,th=.9):
        s.c.disable(mg.BLEND|mg.DEPTH_TEST); src=s.cur.t
        for i,(a,b) in enumerate(s.B):
            a.use(); src.use(0)
            if i==0: s.u('th',s=0,th=th); s.V['th'].render(mg.TRIANGLE_STRIP)
            else: s.u('copy',s=0,k=1.0); s.V['copy'].render(mg.TRIANGLE_STRIP)
            for k in range(2): b.use(); a.t.use(0); s.u('g',s=0,d=(1.6/a.width,0)); s.V['g'].render(mg.TRIANGLE_STRIP); a.use(); b.t.use(0); s.u('g',s=0,d=(0,1.6/a.height)); s.V['g'].render(mg.TRIANGLE_STRIP)
            src=a.t
        s.txt.write((text if text is not None else np.zeros((s.h,s.w,4),np.uint8)).tobytes()) if text is not None or getattr(s,'_tx',1) else None; s._tx=text is not None
        s.out.use(); s.cur.t.use(0); [s.B[i][0].t.use(i+1) for i in range(4)]; s.txt.use(5); s.u('post',s=0,b1=1,b2=2,b3=3,b4=4,txt=5,t=float(t),bloom=bloom,vig=vig,grain=grain,ca=ca,expo=expo,fade=fade,flash=flash,flashc=flashc,sat=sat,con=con,lift=lift,gain=gain,shock=shock,shake=shake,asp=s.asp,txtop=txtop); s.V['post'].render(mg.TRIANGLE_STRIP)
        return np.frombuffer(s.out.read(components=3,alignment=1),np.uint8).reshape(s.h,s.w,3)[::-1]
def flick(t,seed=0,amt=.18,sp=1.0):
    """natural flame flicker : sum of incommensurate waves"""
    a=seed*1.7; return 1+amt*(.45*math.sin(t*7.3*sp+a)+.30*math.sin(t*12.1*sp+a*2.3)+.25*math.sin(t*19.7*sp+a*3.1)+.35*math.sin(t*2.9*sp+a*.7))*.8
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
def eio(x): x=min(max(x,0),1); return x*x*x*(x*(6*x-15)+10)
def out(x): x=min(max(x,0),1); return 1-(1-x)**3
def ramp(t,a,b): return ease((t-a)/max(b-a,1e-6))
