"""Reproduce las revisiones sin necesitar el historial Git ni el pueblo entero."""
from collections import Counter
import json
from pathlib import Path
import tempfile
import numpy as np
import local
from arquitectura import auditar, VENTANAS

def historial():
    a,p=local.parcela('Parra',False)
    estados=[np.array(p,dtype=object)[a]]
    versiones=json.loads((local.ROOT/'pruebas/parra.json').read_text())
    for v in ('48','49','50'):
        actual=estados[-1].copy()
        for bloque,puntos in versiones[v].items():
            for x,y,z in puntos:
                actual[y,z-213,x-10]=bloque
        estados.append(actual)
    return estados

def auditoria(a):
    p,m=np.unique(a,return_inverse=True)
    return auditar('Parra',m.reshape(a.shape),p.tolist(),local.LOTS['Parra'])

def probar():
    serie=historial()
    for v,(a,b),n in zip((48,49,50),zip(serie,serie[1:]),(293,369,34)):
        assert np.count_nonzero(a!=b)==n
        print(v,n,'cambios')
    def normalizar(k):
        nombre,_,propiedades=k.partition('[')
        return nombre,sorted(propiedades.rstrip(']').split(','))
    a,b=serie[:2]
    assert sum(normalizar(i)==normalizar(j) for i,j in zip(a[a!=b],b[a!=b]))==16
    assert np.count_nonzero(np.any(np.array(serie)!=serie[0],axis=0))==666
    assert np.count_nonzero(serie[0]!=serie[-1])==662
    avisos=[auditoria(a) for a in serie]
    for v,s in enumerate(avisos,47):
        print(v,dict(sorted(Counter(k for k,*_ in s).items())))
    for y in [17,18]:
        hueco=('jamba_abierta',29,y,228)
        assert hueco in avisos[1] and hueco in avisos[2] and hueco not in avisos[3]
    assert ('pieza_aislada',13,31,224) in avisos[3]
    assert ('pieza_aislada',29,31,224) in avisos[3]
    assert not any(k=='falta_vidrio' for k,*_ in avisos[3])
    assert sum(w*h for *_,w,h in VENTANAS['Parra'])==151
    # Controles sintéticos para los fallos que una vista frontal no detecta.
    prueba=serie[-1].copy()
    for x,y,z,b,k in [(30,17,229,'spruce_trapdoor','frente_ocupado'),
                      (30,17,227,'spruce_planks','interior_ocupado'),
                      (20,29,224,'air','cumbrera_interrumpida'),
                      (21,11,216,'stone','entrada_ocupada'),
                      (21,16,214,'air','farol_sin_apoyo'),
                      (11,11,220,'air','repisa_discontinua'),
                      (30,11,228,'moss_block','base_esquina'),
                      (27,12,214,'azalea_leaves','arbusto_bajo_balcon')]:
        prueba[y,z-213,x-10]=b
        assert any(t[0]==k for t in auditoria(prueba)-avisos[-1]),k
    with tempfile.TemporaryDirectory() as d:
        orig=local.PATCH
        try:
            local.PATCH=Path(d)/'temporal.json'
            local.PATCH.write_bytes(orig.read_bytes())
            antes=local.PATCH.read_bytes()
            cambio=[[29,17,228,'air']]
            if ('jamba_abierta',29,17,228) not in local.revisar('Parra'):
                n=local.editar('Parra',cambio,simular=True)
                assert ('jamba_abierta',29,17,228) in n
            assert local.PATCH.read_bytes()==antes
            assert not local.editar('Parra',[],simular=True)
        finally:
            local.PATCH=orig
    print('Pruebas correctas')

if __name__=='__main__':
    probar()
