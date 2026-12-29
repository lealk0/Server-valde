from motor import *
import subprocess
a,p=leer('Valdeluz44.schem')
b=a.copy()
def put(x,y,z,k):
 if k not in p:p.append(k)
 b[y,z,x]=p.index(k)
for x,s in [(111,-1),(159,1)]:
 for h in [11,18]:
  for u in range(-3,4):
   z=201+u;r=abs(u)
   for j in range(1,5):
    put(x,h+j,z,'orange_stained_glass' if r%2==0 else 'quartz_pillar')
    if r==3:put(x+s,h+j,z,'polished_blackstone_bricks')
   put(x,h+5,z,'quartz_block' if r%2 else 'waxed_exposed_cut_copper')
   put(x,h+6,z,'polished_blackstone_bricks')
   put(x+s,h+5,z,'waxed_oxidized_cut_copper_stairs[facing='+('west' if s==1 else 'east')+',half=top]' if r%2==0 else 'quartz_block' if r==1 else 'chiseled_polished_blackstone')
   put(x+s,h+6,z,'waxed_oxidized_cut_copper_slab')
   if r==1:put(x+s,h+1,z,'quartz_stairs[facing='+('west' if s==1 else 'east')+']')
   if r==3:put(x+s,h+1,z,'chiseled_polished_blackstone')
   if h==18:put(x,h,z,'polished_blackstone_bricks')
  for u in [-2,0,2]:
   assert all(p[b[y,201+u,x]]=='orange_stained_glass' and not b[y,201+u,x+s] for y in range(h+1,h+5))
print((b!=a).sum())
schematic(b,[-3,-11,-165],'Valdeluz45.schem',p)
c,r=leer('Valdeluz45.schem')
assert np.array_equal(c,b) and p==r
