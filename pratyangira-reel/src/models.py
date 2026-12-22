"""models.py who ...   sculpt a deity and cache it: nara_rage nara_calm sharabha ganda idol cosmic"""
import sys,pickle,divine,body,timeline as TL
B=dict(nara_rage=lambda:divine.narasimha('rage'),nara_calm=lambda:divine.narasimha('calm'),sharabha=divine.sharabha,ganda=divine.gandaberunda,idol=lambda:body.goddess('idol'),cosmic=lambda:body.goddess('cosmic'))
for w in sys.argv[1:] or B: pickle.dump(B[w](),open(TL.S+f'g_{w}.pkl','wb')); print(w,'ok',flush=True)
