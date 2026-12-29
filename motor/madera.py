from motor import *
import subprocess
a,p=leer('Valdeluz43.schem')
b=a.copy()
for x in range(45,90):
 for y in range(12,23):
  if p[a[y,205,x]] in ('white_terracotta','calcite','smooth_sandstone'):
   k='stripped_spruce_log' if x in (53,62,71,80) else 'spruce_planks' if y>=20 else 'dark_oak_planks'
   b[y,205,x]=p.index(k)
print(np.sum(a!=b))
schematic(b,[-3,-11,-165],'Valdeluz44.schem',p)
c,r=leer('Valdeluz44.schem')
assert np.array_equal(c,b) and p==r
