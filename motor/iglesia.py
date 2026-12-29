from motor import *
a,p=leer('Valdeluz42.schem')
b=a.copy()
b[11:55,108:132,163:180]=0
b[11:55,123:132,180:181]=0
b[11:23,132:134,168:175]=0
b[11:22,112:121,178:180]=a[11:22,112:121,178:180]
st='stone_bricks';ch='chiseled_stone_bricks';ca='calcite';an='polished_andesite';sl='deepslate_tiles';log='stripped_dark_oak_log';au='gold_block';li='ochre_froglight';la='lantern[hanging=true]'
def q(x,y,z,m):
 if m not in p:p.append(m)
 b[y,z,x+171]=p.index(m)
def col(x,z,y,t,m):
 for h in range(y,t+1):q(x,h,z,m)
def step(f,m='stone_brick',top=False):return m+'_stairs[facing='+f+(',half=top' if top else '')+']'
def glass(c):return c+'_stained_glass'
def cross(x,y,z):
 col(x,z,y,y+3,au)
 for i in [-1,1]:q(x+i,y+2,z,au)
def lamp(x,y,z,n):
 col(x,z,y-n+1,y,'chain');q(x,y-n,z,la)
# nave y estribos
for s in [-1,1]:
 inward='west' if s==1 else 'east'
 for z in range(109,130):
  d=min(abs(z-u) for u in (109,114,119,124,129))
  x=6*s
  for y in range(11,24):
   k=st if y<14 or y==22 else log if y==23 else ca
   if d==0:k=an if y%5 else ch
   if d==2 and 14<=y<=20:k=glass('yellow' if y in (14,19) else 'light_blue' if y%2 else 'blue')
   if d==1 and 14<=y<=20:k='smooth_sandstone'
   if s==1 and 115<=z<=117 and y<16:k='air'
   q(x,y,z,k)
  if d==0 and z<124:
   col(7*s,z,11,21,st)
   for y in [13,18,21]:q(7*s,y,z,ch)
   col(8*s,z,11,13,an);q(8*s,14,z,step(inward));q(7*s,22,z,step(inward))
   if z in (114,119):lamp(5*s,22,z,4)
  elif z<124 and not(s==1 and 112<=z<=120):
   q(7*s,13,z,'stone_brick_slab[type=top]')
   q(7*s,21,z,step(inward,'stone_brick',True) if d==1 else 'stone_brick_slab[type=top]')
   q(7*s,11,z,('flowering_' if z%3==0 else '')+'azalea_leaves[persistent=true]')
  for r in range(9):
   y=31-r
   q(s*r,y,z,step(inward,'deepslate_tile') if r else sl)
   if r<8:q(s*r,y-1,z,sl)
   if z in (109,114,119,124,129) and r<6:q(s*r,y-2,z,log)
  if z in (109,114,119,124,129):
   col(s*5,z,21,24,log);q(s*4,24,z,step(inward,'dark_oak',True))
  q(0,32,z,'deepslate_tile_slab')
# remates y rosetones
for z,sgn in [(129,1),(109,-1)]:
 for x in range(-6,7):
  r=abs(x)
  for y in range(11,31-r):
   h=abs(y-23);v=h*h+r*r
   k=st if y<=12 or y==18 else ca
   if y==19:k=an
   if v<=19:k=ch if v>=15 else 'smooth_sandstone' if v>=12 else glass('blue' if v>6 else 'light_blue')
   if v<=10 and (h==r or r*h==0):k=glass('yellow' if v<=2 else 'purple' if h*r else 'cyan')
   if v==0:k=li
   if z==129 and y<=16-r and r<=1:k='air'
   if z==109 and 13<=y<=17-r%3 and r in (0,2):k=glass('yellow' if y==13 else 'blue')
   q(x,y,z,k)
   if 15<=v<=19:q(x,y,z+sgn,'smooth_sandstone')
  q(x,31-r,z+sgn,step('east' if x<0 else 'west','deepslate_tile') if r else sl)
  q(x,30-r,z+sgn,st)
  if r<5:q(x,29-r,z+sgn,step('east' if x<0 else 'west','stone_brick',True) if r else ch)
  if r<=4:q(x,18,z+sgn,'stone_brick_slab[type=top]')
  if z==109 and r in (1,3,5):
   col(x,108,11,17,st);q(x,18,108,ch)
# portada en tres planos
for x in range(-4,5):
 r=abs(x)
 for z in [130,131,132]:
  q(x,10,z,an if r>=3 else 'smooth_stone')
  if z==132 and r<3:continue
  if r in (2,3,4) and z<=128+r:
   col(x,z,11,17-r,log if r==2 else 'smooth_sandstone' if r==3 else st)
   q(x,11,z,an);q(x,17-r,z,ch)
  if z==130:
   if r<=2:q(x,16-r,z,step('east' if x<0 else 'west','dark_oak',True) if r else log)
   col(x,z,17-r,18,st)
  if z==131:
   q(x,18-r,z,step('east' if x<0 else 'west','deepslate_tile') if r else ch)
   q(x,17-r,z,'smooth_sandstone')
 if r==3:
  q(x,15,132,step('north','stone_brick',True));q(x,14,132,la)
 if r==0:q(x,17,131,li)
cross(0,32,129)
# campanarios
for s in [-1,1]:
 X=7*s
 for u in range(-3,4):
  for v in range(-3,4):
   x=X+u;z=127+v;r=max(abs(u),abs(v));t=min(abs(u),abs(v))
   if r<=2:
    q(x,10,z,an)
    for y in range(11,32):
     k='air'
     if r==2:
      k=st if t==2 or y<=12 else ca
      if t==2 and y in (13,18,24,26,31):k=ch
      if t==1 and 14<=y<=23:k='smooth_sandstone'
      if t==0 and 14<=y<=23:k=glass('yellow' if y in (14,22) else 'light_blue' if y%2 else 'blue')
      if y>=27 and t!=2:k='air' if y<31 else log
      if y==30 and t==1:k=an
      if u==-2*s and abs(v)<=1 and y<=15-abs(v):k='air'
     if y in [25,26,31]:k=st if y==25 else sl
     q(x,y,z,k)
    if r==0:
     q(x,30,z,'chain');q(x,29,z,au);q(x,28,z,au);q(x,27,z,an)
    if r==1 and t==0:q(x,28,z,au)
    if r==1 and t==1:q(x,26,z,li)
   if r==3 and t<3:
    facing=('west' if u>0 else 'east') if abs(u)==3 else ('north' if v>0 else 'south')
    if t==2 and (v==3 or abs(u)==3 and u*s>0):
     col(x,z,11,23,an)
     for y in [11,12,18,23]:q(x,y,z,ch)
     q(x,24,z,step(facing))
    if t<2 and (v==3 or u==s*3):
     q(x,13,z,step(facing,'stone_brick',True))
     q(x,24,z,step(facing,'stone_brick',True))
    q(x,25,z,'stone_brick_slab[type=top]');q(x,26,z,step(facing,'deepslate_tile'))
    q(x,31,z,step(facing,'stone_brick',True))
    q(x,32,z,step(facing,'deepslate_tile'))
   if r<=2:
    col(x,z,32,33,sl)
    if r==2:
     facing=('west' if u>0 else 'east') if abs(u)==2 else ('north' if v>0 else 'south')
     q(x,34,z,step(facing,'deepslate_tile'))
     if t==2:q(x,33,z,ch);q(x,34,z,'stone_brick_wall');q(x,35,z,'deepslate_tile_wall')
    if r<=1:
     col(x,z,34,36,'dark_prismarine')
     if r==1:q(x,37,z,step(('west' if u>0 else 'east') if u else ('north' if v>0 else 'south'),'dark_prismarine'))
     else:col(x,z,37,39,sl);q(x,40,z,'deepslate_tile_wall');q(x,41,z,au)
 for z in [125,129]:col(X,z,18,19,ch)
for z in [114,119,124]:
 lamp(0,28,z,7)
 for x in [-1,1]:
  q(x,22,z,'dark_oak_fence');q(x,21,z,la)
for z in range(110,129):
 for x in [-2,2]:q(x,10,z,'dark_oak_planks')
for x in [-2,2]:
 for z in (110,115,120,125):q(x,10,z,li)
# Limpiar restos del alero anterior sobre la capilla
for z in range(112,121):
 for x in [7,8]:
  for y in range(19,22):
   if p[b[y,z,x+171]].startswith('dark_oak') or y==21 and z!=116 and x==7 and z not in (114,119):q(x,y,z,'air')
for z in [114,119]:
 col(7,z,18,21,st);q(7,21,z,ch)
for z,sgn in [(129,1),(109,-1)]:
 for x in range(-4,5):
  for h in range(-4,5):
   r=x*x+h*h
   if r in (10,9):q(x,23+h,z,'blue_wool' if r==10 else li)
   if r==4:q(x,23+h,z,'dark_prismarine')
   if r==8:q(x,23+h,z,glass('blue'))
   if r==2:q(x,23+h,z,'purple_wool')
   if r==1:q(x,23+h,z,glass('orange'))
   if r in [13,16,17]:q(x,23+h,z+sgn,ch if r==16 else 'smooth_sandstone')
 for x in [-3,3]:
  q(x,19,z+sgn,step('north' if sgn==1 else 'south','stone_brick',True))
# Agujas y remates del pórtico
for s in [-1,1]:
 X=s*7
 for u in range(-1,2):
  for v in range(-1,2):
   if u or v:
    q(X+u,37,127+v,'dark_prismarine')
    q(X+u,38,127+v,step(('west' if u>0 else 'east') if u else ('north' if v>0 else 'south'),'dark_prismarine'))
 col(X,127,39,41,sl);q(X,42,127,'deepslate_tile_wall');q(X,43,127,au)
 for u in [-1,1]:
  q(X+u,35,129,'deepslate_tile_stairs[facing=north]')
  q(X+u,35,128,sl)
 q(X,35,129,li);q(X,36,129,step('north','deepslate_tile'))
 q(X,35,128,sl)
 q(s*3,13,132,'chiseled_stone_bricks')
 q(s*3,14,132,la)
 q(s*3,15,132,st)
 col(s*3,132,11,12,an)
 q(s*2,13,132,step('north','stone_brick',True))
 q(s*2,12,132,la)
 for x in [4,5,6,7,8,9]:
  q(s*x,11,131,'flowering_azalea_leaves[persistent=true]' if x%3==1 else 'azalea_leaves[persistent=true]')
# Pavimento y luces
for z in [114,119,124]:
 for x in [-1,1]:q(x,22,z,'dark_oak_planks')
for z in [110,115,120,125]:
 for x in [-2,2]:q(x,11,z,'white_carpet')
for s in [-1,1]:
 q(s*3,14,132,'smooth_sandstone')
 q(s*2,13,132,'stone_bricks')
schematic(b,[-3,-11,-165],'Valdeluz43.schem',p)
