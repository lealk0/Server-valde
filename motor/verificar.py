from motor import *
from walk import validar
from types import SimpleNamespace
from tempfile import TemporaryDirectory
import subprocess, shutil
root=Path(__file__).resolve().parents[1]
a,p=leer(root/'mapas/Valdeluz45.schem')
with TemporaryDirectory() as d:
 shutil.copy(root/'mapas/Valdeluz41.schem',d)
 for script in ['traseras','iglesia','madera','casino45']:
  subprocess.run([sys.executable,str(root/'motor'/(script+'.py'))],cwd=d,check=True)
 b,q=leer(Path(d)/'Valdeluz45.schem')
 assert np.array_equal(a,b) and p==q
pts=json.loads((root/'datos/rutas.json').read_text(encoding='utf8'))['puntos_xyz']
pts={k:tuple(v) for k,v in pts.items()}
D=validar(SimpleNamespace(A=a,P=p),pts)
assert all(tuple(v) in D for v in pts.values())
print('Coincidencia exacta. Destinos accesibles',len(pts))
