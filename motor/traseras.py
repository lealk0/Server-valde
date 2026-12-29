from motor import *
a,p=leer('Valdeluz41.schem');b=a.copy()
post='stripped_dark_oak_log';beam=post+'[axis=x]'
def put(u,y,d,k):
 if k not in p:p.append(k)
 b[y,205+d,X+u]=p.index(k)
for j,roof in enumerate(['deepslate_tile','dark_oak','dark_prismarine','spruce','cherry']):
 X=45+9*j
 wall=['white_terracotta','smooth_sandstone','calcite','white_terracotta','calcite'][j]
 g=j%2==0
 for u in range(9):
  r=abs(u-4)
  for y in range(11,26):
   put(u,y,1,'air')
  put(u,15,2,'air')
  for y in range(11,20):
   k=wall
   if y==11:k='stone_bricks'
   elif y in (15,19): k=beam
   elif r in (0,4):k=post
   elif y in (13,14,17,18) and r in ([1,2,3] if (y<15)==g else [1,2]):
    k='white_stained_glass' if y>15 else 'orange_stained_glass'
   elif y==12 or y==16:k='spruce_planks'
   put(u,y,0,k)
  if u==0 or u==8 and j==4:
   for y in range(11,20):put(u,y,1,'stone_bricks' if y==11 else post)
  if u==8 and j!=4:
   for y in (12,13,14,16,17,18):put(u,y,0,wall)
  if r==0:
   for y in range(11,20):put(u,y,1,'chiseled_stone_bricks' if y==11 else post)
  if r in [1,2,3]:
   put(u,12,1,'spruce_slab[type=top]')
   put(u,16,1,'dark_oak_slab[type=top]')
   if r==3 and not g:
    for y in (13,14):put(u,y,1,'spruce_trapdoor[open=true,facing=south]')
   if r==3 and g:
    for y in (17,18):put(u,y,1,'spruce_trapdoor[open=true,facing=south]')
  put(u,15,1,beam)
  put(u,15,2,'deepslate_tile_stairs[facing=north]')
  put(u,19,1,beam)
  if g:
   for y in range(20,24-r):
    put(u,y,0,post if not r else 'orange_stained_glass' if r==1 and y==21 else wall)
   put(u,24-r,1,'dark_oak_planks' if not r else 'dark_oak_stairs[facing='+('east' if u<4 else 'west')+']')
   if r<4:put(u,23-r,1,'dark_oak_slab[type=top]' if r else post)
   if r==0:put(u,25,1,'dark_oak_slab')
  else:
   put(u,19,0,'dark_oak_planks')
   put(u,19,1,roof+'_stairs[facing=north]')
   if r in (4,0):put(u,18,1,'dark_oak_stairs[facing=north,half=top]')
  if u==0 or u==4 or u==8 and j==4:put(u,14,2,"dark_oak_stairs[facing=north,half=top]")
  if g and r==1:put(u,21,-1,"ochre_froglight")
  if not g and u==8:put(u,18,1,"air")
 for u in [1,7]:
  put(u,14,2,'lantern[hanging=true]')
 for u in [2,6]:
  put(u,11,1,'flowering_azalea_leaves[persistent=true]' if j%2 else 'azalea_leaves[persistent=true]')
for X in [45,54,63,72,81]:
 for y in (13,14,17,18):
  for u in [1,2,3,5,6,7]:
   if 'glass' in p[b[y,205,X+u]]:assert not b[y,206,X+u]
schematic(b,[-3,-11,-165],'Valdeluz42.schem',p)
c,q=leer('Valdeluz42.schem')
assert np.array_equal(c,b) and p==q
print((b!=a).sum())
