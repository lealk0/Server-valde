import tempfile
import local as m
from pathlib import Path
import numpy as np

with tempfile.TemporaryDirectory() as tmp:
    m.PATCH=Path(tmp)/'prueba.json'
    a,p=m.leer(m.BASE)
    original=m.BASE
    m.BASE=Path(tmp)/'ausente.schem'
    for nombre,(x,X,z,Z) in m.LOTS.items():
        c,q=m.parcela(nombre)
        assert np.array_equal(c,a[:,z:Z+1,x:X+1]) and p==q
    x,y,z=159,13,201
    assert 'glass' in p[a[y,z,x]]
    m.editar('Casino',[[x,y,z,'air']])
    c,q=m.parcela('Casino')
    assert q[c[y,z-195,x-109]]=='air'
    try:
        m.editar('Casino',[[0,13,201,'stone']])
    except ValueError:
        pass
    else:
        raise AssertionError('Coordenada externa aceptada')
    m.BASE=original
    out=Path(tmp)/'prueba.schem'
    m.exportar(out)
    b,r=m.leer(out)
    assert np.count_nonzero(a!=b)==1 and r[b[y,z,x]]=='air'
    m.editar('Casino',[[x,y,z,p[a[y,z,x]]]])
    assert not m.cambios()
    print(len(m.LOTS),'parcelas idénticas, edición aislada y reversión correctas')
