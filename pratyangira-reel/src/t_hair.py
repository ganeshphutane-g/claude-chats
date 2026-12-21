import bl,human as H,npr,sets
S=sets.S; bl.reset()
sets.gourish(t=(-.7,0,0),r=160); sets.gourish(sets.PRAY(1.72),t=(0,0,0),r=35,handR='namaste',handL='namaste',hzR=(0,-.35,1),hzL=(0,-.35,1),pR=(1,0,0),pL=(-1,0,0)); sets.mother(t=(.7,0,0),r=-20)
bl.light('AREA',(-3,-4,4),160,'#ffd9b0',1,(0,0,1.5),'key'); bl.light('AREA',(3,3,3),160,'#ffa860',1,(0,0,1.5),'rim'); bl.world('#5c6ca0','#ffd9a8',strength=.8,ground='#5a4030')
bl.cam((0,-4,1.5),(0,0,1.0),55); bl.render(S+'h.exr',800,800,24); npr.preview(npr.paint(S+'h.exr',kuw=3),S+'h.png')
