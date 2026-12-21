"""Temple jewellery: kirita crown, necklaces, bangles, earrings, halo. All from lathe profiles + displaced ornament functions."""
import numpy as np, geo
def _petal(A,n,ph=0): return np.abs(np.sin(A*n/2+ph))**.7
def crown(h=2.1,r=.80,nu=720):
    """returns gold mesh, gem positions"""
    prof=[(r*.98,0),(r*1.04,.02),(r*1.06,.10),(r*1.0,.13),(r*.99,.30),(r*1.05,.33),(r*1.06,.40),(r*.97,.43),(r*.93,.80),(r*.98,.83),(r*.98,.90),(r*.88,.93),(r*.80,1.25),(r*.85,1.28),(r*.85,1.34),(r*.74,1.37),(r*.60,1.62),(r*.65,1.65),(r*.64,1.71),(r*.46,1.75),(r*.36,1.88),(r*.42,1.95),(r*.30,2.03),(r*.12,2.10),(r*.18,2.17),(r*.17,2.25),(r*.05,2.34),(.004,2.42)]
    prof=[(a,z*h/2.42) for a,z in prof]; k=h/2.42
    # densify linearly
    P=[]; 
    for (a,b),(c,d) in zip(prof[:-1],prof[1:]):
        n=max(2,int(np.hypot(c-a,d-b)/.012)); t=np.linspace(0,1,n,endpoint=False); P+=[(a+(c-a)*u,b+(d-b)*u) for u in t]
    P.append(prof[-1])
    def disp(A,t,z):
        z=z/k; d=0*A
        def band(z0,z1): u=np.clip((z-z0)/(z1-z0),0,1); return u,((z>z0)&(z<z1)).astype(float)
        u,m=band(.13,.30); d+=m*.035*np.clip(1-(np.hypot((((A*14/np.pi/2)%1)-.5)*2.0,(u-.5)*2))**2,0,1)
        for z0,z1,n in((.43,.80,16),(.93,1.25,14),(1.37,1.62,12),(1.75,1.88,10)):
            u,m=band(z0,z1); x=np.abs(((A*n/(2*np.pi))%1)-.5)*2; w=np.sqrt(np.clip(1-u,0,1))*(.55+.45*np.sin(np.pi*np.clip(u*1.2,0,1))); e=np.clip((w-x)*7,0,1); vein=.35*np.exp(-(x/.10)**2)+.18*np.cos(x*22+u*9)*(x<w*.8)
            d+=m*(.06*e*(.55+vein)*np.sin(np.pi*np.clip(u,0.02,1))**.4)
            x2=np.abs((((A*n/(2*np.pi))+.5)%1)-.5)*2; w2=np.sqrt(np.clip(.7-u,0,1))*.7; d+=m*.03*np.clip((w2-x2)*7,0,1)*(1-e)
        return d
    c=geo.lathe(P,nu,disp); G=[c]; gems=[]
    for z,R,rb in((.115,r*1.05,.026),(.32,r*1.04,.022),(.415,r*1.05,.024),(.865,r*1.0,.022),(1.31,r*.87,.020),(1.68,r*.66,.018)):
        n=int(2*np.pi*R/(rb*2.05)); a=np.arange(n)/n*2*np.pi; G.append(geo.balls(np.stack([(R+.012)*np.sin(a),-(R+.012)*np.cos(a),np.full(n,z*k)],1),rb,2))
    for z,R,n,s in((.215,r*1.035,14,.040),(.60,r*1.0,16,.034),(1.08,r*.875,14,.030),(1.48,r*.70,12,.024)):
        a=(np.arange(n)+.5 if z<.3 else np.arange(n)+.5)/n*2*np.pi; gems.append((np.stack([R*np.sin(a),-R*np.cos(a),np.full(n,z*k)],1),s))
    # front plaque : leaf arch with big gem
    t=np.linspace(0,1,60); ang=np.pi*2*t
    for s,zc,yy in((.30,.52,-r*1.02),(.21,.52,-r*1.06)):
        L=np.stack([s*.8*np.sin(ang)*(1-.35*np.cos(ang)),np.full(60,yy)+.02*np.cos(ang),zc*k-s*1.25*np.cos(ang)],1); G.append(geo.tube(L,.022,10)); G.append(geo.beads(L*np.array([1.14,1,1])+np.array([0,.01,-.14*zc*k*0]),.016))
    U,Vv=np.meshgrid(np.linspace(-1,1,40),np.linspace(-1,1,60),indexing='ij'); s=.29; w=np.sqrt(np.clip(1-Vv**2,0,1))*(1-.3*Vv)*.8*s
    G.append(geo.sheet(np.stack([U*w,-r*1.02-.05*np.sqrt(np.clip(1-U**2,0,1))*np.sqrt(np.clip(1-Vv**2,0,1)),.52*k+Vv*s*1.25],-1)))
    gems.append((np.array([[0,-r*1.10,.52*k]]),.085)); gems.append((np.array([[0,-r*1.075,.74*k],[-.13,-r*1.065,.44*k],[.13,-r*1.065,.44*k]]),.035))
    return geo.join(G),gems
def gems_mesh(gems): return geo.join([geo.balls(c,s,3) for c,s in gems])
def necklace(P,r=.03,pend=0,ps=.10,sub=2):
    """P polyline ; bead string with drop pendants"""
    G=[geo.beads(P,r,1.95,sub)]; g=[]
    if pend:
        Q=geo.resample(P,ps*1.55)
        up=np.array([0,0,1.])
        for i in range(1,len(Q)-1):
            c=Q[i]; T=geo.norm(Q[i+1]-Q[i-1]); dn=geo.norm(-up+T*(T@up)); s=ps*(.75+.6*np.sin(np.pi*i/(len(Q)-1))); 
            G.append(geo.balls([c+dn*s*.55],s*.36,2,(1,.6,1.25))); G.append(geo.balls([c+dn*s*1.12],s*.15,1)); g.append((np.array([c+dn*s*.55+np.array([0,-s*.18,0])]),s*.20))
    return geo.join(G),g
def bangle(c,ax,R,r=.03,n=3,gap=1.9,sx=1):
    """stack of rings round an axis"""
    ax=geo.norm(np.array(ax,float)); a=np.array([0,0,1.]) if abs(ax[2])<.9 else np.array([1.,0,0]); u=geo.norm(np.cross(ax,a)); w=np.cross(ax,u); t=np.linspace(0,2*np.pi,48); G=[]
    for i in range(n):
        cc=np.array(c)+ax*(i-(n-1)/2)*r*gap; L=cc+R*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*w); G.append(geo.beads(L,r*.9,1.8) if i==(n-1)//2 and n>1 else geo.tube(L,r,8,up=ax))
    return geo.join(G)
def earring(c,s=.2):
    c=np.array(c,float); G=[geo.balls([c],s*.35,2),geo.balls([c+[0,0,-s*.62]],s*.22,2)]; k=16; a=np.arange(k)/k*2*np.pi; ring=np.stack([np.sin(a)*s*.62,0*a-.02,np.cos(a)*s*.62],1); G.append(geo.tube(c+np.stack([np.sin(np.linspace(0,2*np.pi,40))*s*.55,np.zeros(40),np.cos(np.linspace(0,2*np.pi,40))*s*.55],1),s*.10,8)); G.append(geo.balls(c+ring*1.12,s*.10,1))
    G.append(geo.lathe([(s*.05,-s*.7),(s*.35,-s*1.0),(s*.42,-s*1.25),(s*.40,-s*1.3)],32)|{} ); G[-1]=geo.xf(G[-1],None,c); G.append(geo.balls(c+np.stack([np.sin(a)*s*.4,np.cos(a)*s*.4,0*a-s*1.38],1),s*.08,1)); return geo.join(G)
def halo(R=2.0,z=0,y=.6,flames=36,seed=1,r_in=.86):
    """prabhavali : ring + flame tongues"""
    G=[]; t=np.linspace(0,2*np.pi,200)
    for k,rr in((1.0,.035),(r_in,.03),(.93,.0)):
        L=np.stack([R*k*np.sin(t),np.full(200,y),z+R*k*np.cos(t)],1)
        if rr: G.append(geo.tube(L,R*rr,10))
        else: G.append(geo.beads(L,R*.028,1.95))
    for i in range(flames):
        a=(i+.5)/flames*2*np.pi; d=np.array([np.sin(a),0,np.cos(a)]); s=np.array([np.cos(a),0,-np.sin(a)]); u=np.linspace(0,1,24); L=R*(.30 if i%2 else .22); P=np.array([0,y,z])+d*(R*1.0+u*L)[:,None]+s*(.22*L*np.sin(u*5.2)*(1 if a<np.pi else -1))[:,None]
        G.append(geo.tube(P,R*.055*np.sin(np.pi*(u*.8+.2))**1.0*(1-u)**.3+.002,10,.45,up=(0,-1,0)))
    return geo.join(G)
