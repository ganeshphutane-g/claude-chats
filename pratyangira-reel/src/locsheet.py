"""locsheet.py out.jpg   location sheet: clean frames from the finished film, no captions"""
import sys,cv2,numpy as np,film
from PIL import Image,ImageDraw,ImageFont
L=[('s1a',.80,'NIGHT ROAD, TURAHALLI'),('s2a',.80,'THE TEMPLE AT DUSK'),('s2b',.60,'INNER SANCTUM'),('s3a',.65,'THE FRUIT GARDEN'),('s3b',.45,'MUNESHWARA, JACKFRUIT TREE'),('s3c',.70,'CHOWDESHWARI SHRINE'),
   ('s4c',.60,'THE FAMILY HOME'),('s7a0',.60,'NEARBY OLD TEMPLES'),('s7a',.36,'THE WATER VESSEL'),('s8a',.65,'THE GURU'),('s10c',.55,'RED CHILLI HOMA'),('s11a',.60,'BENGALURU TODAY')]
F='../fonts/'; f=film.Film(); W,H,G=600,1067,28; C=6; R=2; hd=190; lab=74
im=Image.new('RGB',(G+C*(W+G),hd+R*(H+lab+G)),(14,11,16)); d=ImageDraw.Draw(im)
import glob; cz=[p for p in glob.glob(F+'*') if 'Cinzel' in p][0]; pp=[p for p in glob.glob(F+'*') if 'Poppins' in p][0]
z=ImageFont.truetype(cz,76); z.set_variation_by_axes([800]); d.text((G+6,46),'LOCATIONS',font=z,fill=(247,206,128)); d.text((G+8,136),'Sri Maha Pratyangira Devi, Turahalli. Every set modelled, lit and painted in code.',font=ImageFont.truetype(pp,28),fill=(190,176,168))
for k,(n,u,t) in enumerate(L):
    i=[q for q,z in enumerate(film.SH) if z[0]==n][0]; _,a,b=film.SH[i]; g=f.frame(a+u*(b-a),False).copy(); f.c.unload(); x=G+(k%C)*(W+G); y=hd+(k//C)*(H+lab+G)
    im.paste(Image.fromarray(cv2.resize(g,(W,H),interpolation=cv2.INTER_AREA)),(x,y)); d.text((x+2,y+H+16),t,font=ImageFont.truetype(pp,28),fill=(236,222,204))
im.save(sys.argv[1],quality=92)
