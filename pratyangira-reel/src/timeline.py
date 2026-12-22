"""single source of truth for time: voiceover offsets, words, captions, titles, shots"""
import json,re,os
S='/tmp/claude-0/s/792872091202/scratchpad/'
SEG=[(0,.5),(5.2,.7),(78.0,1.1),(90.1,2.7)]          # (vo time from, offset added)
def T(t):
    o=0
    for a,b in SEG:
        if t>=a: o=b
    return t+o
DUR=118.0
SCRIPT="""An old man vanished in Turahalli. He left a goddess in a bag. This is Sri Maha Pratyangira Devi temple in Turahalli, Bengaluru. But how did a lion faced goddess reach a fruit garden? The temple family says this was once a fruit garden. Under a jackfruit tree was Muneshwara Swamy. Nearby was Chowdeshwari Devi. People came here to worship. Then the family sold ten acres, including the land where the gods resided. They believed worship would continue. Instead, hard times came. They were told they had forgotten the gods. The solution was clear. Donate land. Build a temple. Gourish, the grandson, began performing pooja. One day, Gourish gave a lift to an old man. The man left his bag behind and could not be found. At home, his mother opened it. Inside was a goddess idol, as if worshipped just then. They enquired in nearby temples. Nobody knew the idol. For three months, they kept her in water. Then a newspaper article spoke of Maha Pratyangira Devi. In Palakkad, before they explained why they came, Narayana Adkattair described her. Lion face. Female body. Weapons in her hands. He said the idol was given by the divine itself. Who is Pratyangira? In Shaiva tradition, when Narasimha's rage could not be stopped, Shiva came as Sharabha. Pratyangira was released in fierce form. Her roar ended the war. Narasimha became calm. The family gave land. The temple was built. In February 2008, the Goddess was installed here. On Amavasya and Pournima, devotees offer dry red chillies in homa, seeking her protection. The old man was never found. The goddess stayed in Turahalli. Send this to someone in Bengaluru who has never heard of Pratyangira."""
def words():
    w=json.load(open(os.path.join(os.path.dirname(__file__),'../audio/vo_words.json'))); sc=SCRIPT.split(); assert len(w)==len(sc),(len(w),len(sc)); return [(b,T(a[1]),T(a[2])) for a,b in zip(w,sc)]
WEAK=set('a an the in to of was is how had as his her for by on and who this it were be not or'.split())
def captions(**k):
    """captions respect hard cuts: a finished phrase never hangs over the next picture, a new one never flashes before its own"""
    r=[list(c) for c in _phrases(**k)]
    for n,b,_ in SHOTS[1:]:
        if n in XF: continue
        for c in r:
            if c[0]<b<c[1] and b-c[0]<.06: c[0]=b
            elif c[0]<b<c[1] and c[1]-b<.4 and b-c[2][-1][1]>=.2: c[1]=b
    return [tuple(c) for c in r]
def _phrases(maxc=27,maxw=6):
    """phrase captions: optimal split of every clause, never ending on a weak word if avoidable"""
    W=words(); cl=[]; cur=[]
    for x in W:
        cur.append(x)
        if x[0][-1] in '.?,': cl.append(cur); cur=[]
    m=[cl[0]]
    for c in cl[1:]:
        p=m[-1]; n=len(' '.join(q[0] for q in p+c))
        if p[-1][0][-1]==',' and n<=maxc and len(p+c)<=maxw: m[-1]=p+c
        else: m.append(c)
    r=[]
    for c in m:
        n=len(c); best=[(0,None)]+[(1e9,None)]*n
        for j in range(1,n+1):
            for i in range(max(0,j-maxw),j):
                L=len(' '.join(q[0] for q in c[i:j]))
                if L>maxc and j-i>1: continue
                k=1.0+((maxc*.72-L)/maxc)**2*2+(1.6 if j<n and c[j-1][0].lower() in WEAK else 0)+(1.2 if j-i==1 and n>1 else 0); 
                if best[i][0]+k<best[j][0]: best[j]=(best[i][0]+k,i)
        j=n; o=[]
        while j: i=best[j][1]; o.append(c[i:j]); j=i
        r+=o[::-1]
    res=[]
    for i,c in enumerate(r):
        a=c[0][1]-.04; e=c[-1][2]+.28; n=r[i+1][0][1]-.04 if i+1<len(r) else 1e9; res.append((a,min(e,n) if n-e>.05 or n<e else n,[(x,p) for x,p,_ in c]))
    return res
TITLES=[ # t0,t1,lines,size,y
 (.55,3.25,['AN OLD MAN','VANISHED','IN TURAHALLI'],92,300),(3.5,5.24,['HE LEFT','A GODDESS','IN A BAG'],98,270),
 (7.2,10.85,['SRI MAHA','PRATYANGIRA DEVI','TURAHALLI'],80,300),(25.7,28.3,['THE LAND','WAS SOLD'],100,300),(38.35,40.5,['BUILD A TEMPLE.','DONATE LAND.'],82,300),(46.95,49.9,['NOBODY KNEW','THE OLD MAN'],90,290),(59.6,62.0,['THREE MONTHS','IN WATER'],90,290),(68.35,71.4,['HE DESCRIBED HER','BEFORE THEY SPOKE'],76,290),(93.1,94.95,['SHE CALMED','NARASIMHA'],96,290),(98.0,101.2,['INSTALLED','FEB 2008'],104,290),(102.2,104.4,['TURAHALLI, BENGALURU'],64,284),(107.35,109.15,['THE OLD MAN WAS','NEVER FOUND.'],82,290),(109.3,111.4,['THE GODDESS STAYED.'],68,250)]
TAGS=[(6.7,14.9,'BENGALURU TODAY'),(15.05,78.9,'TEMPLE FAMILY ACCOUNT'),(79.1,94.75,'SHAIVA TRADITION'),(94.95,101.3,'TEMPLE FAMILY ACCOUNT'),(101.4,104.4,'BENGALURU TODAY')]
SHOTS=[('s1a',0,3.3),('s1b',3.3,5.2),('s1c',5.2,6.25),('s2a',6.25,11.0),('s2b',11.0,14.9),('s3a',14.9,18.35),('s3b',18.35,21.3),('s3c',21.3,25.1),('s4a',25.1,28.2),('s4b',28.2,32.05),('s4c',32.05,34.35),('s5a',34.35,36.75),('s5b',36.75,40.5),('s5c',40.5,43.55),('s6a',43.55,46.6),('s6b',46.6,49.95),('s6c',49.95,52.3),('s6d',52.3,56.05),('s7a0',56.05,59.45),('s7a',59.45,62.0),('s7b',62.0,65.8),('s7c',65.8,67.95),('s8a',67.95,70.05),('s8b',70.05,71.6),('s8c1',71.6,72.9),('s8c2',72.9,74.1),('s8c3',74.1,75.55),('s8d',75.55,78.95),('s90',78.95,81.0),('s9a',81.0,84.45),('s9b',84.45,85.8),('s9g',85.8,86.8),('s9c',86.8,93.0),('s9e',93.0,94.8),('s10a',94.8,97.75),('s10b',97.75,101.3),('s10c',101.3,104.45),('s10d',104.45,107.05),('s11a',107.05,109.1),('s11b',109.1,111.35),('s11c',111.35,118.0)]
XF={'s3a':.5,'s4b':.35,'s6d':.25,'s7a':.35,'s8d':.3,'s90':.45,'s9e':.5,'s10a':.4,'s10b':.45,'s11a':.45,'s11b':.4,'s11c':.5}   # cross dissolves in seconds, others are straight cuts
if __name__=='__main__':
    for c in captions(): print(f'{c[0]:.2f}-{c[1]:.2f}',' '.join(x for x,_ in c[2]))
    for a,b in zip(SHOTS[:-1],SHOTS[1:]): assert abs(a[2]-b[1])<1e-6
