"""Regresiones del Guardabosques. Se trabaja sobre copias en memoria."""
import json
import local
from guardabosques import analizar, comparar_ventanas, piezas
from arquitectura import auditar

nombre='Guardabosques'
limites=local.LOTS[nombre]
a,p=local.parcela(nombre,False)
for estado,puntos in json.loads((local.ROOT/'pruebas/guardabosques53.json').read_text()).items():
    for x,y,z in puntos:
        local.poner(a,p,x,y,z,estado)


def probar(a=a):
    errores53=analizar(a,p,limites)[1]
    assert errores53 and all(k.startswith('guarda_fronton_') for (k,*_),_,_ in errores53)
    actual=a.copy()
    for x,y,z,v in json.loads((local.ROOT/'pruebas/guardabosques54.json').read_text()):
        local.poner(actual,p,x-limites[0],y,z-limites[2],v)
    assert not analizar(actual,p,limites)[1]
    a=actual
    assert not list(comparar_ventanas(a,p))
    base=auditar(nombre,a,p,limites)
    assert sum(t[0]=='ventana_descentrada' for t in base)==2
    casos=[
        (10,23,19,'spruce_stairs[facing=east]','fronton_encuentro_material'),
        (11,24,22,'dark_oak_slab','fronton_altura_obstruido'),
        (10,22,21,'dark_oak_stairs[facing=west]','fronton_pendiente_facing'),
        (11,21,22,'air','fronton_borde_ausente'),
        (11,23,18,'dark_oak_planks','fronton_interior_obstruido'),
        (2,12,7,'oak_trapdoor[facing=west,open=true]','lateral_postigo_material'),
        (2,13,7,'spruce_trapdoor[facing=east,open=true]','lateral_postigo_facing'),
        (2,12,7,'spruce_trapdoor[facing=west,open=false]','lateral_postigo_open'),
        (2,13,7,'air','lateral_postigo_ausente'),
        (2,11,8,'spruce_slab[type=bottom]','lateral_repisa_type'),
        (3,15,8,'stripped_dark_oak_log[axis=x]','lateral_viga_axis'),
        (3,16,10,'stone','lateral_pilar_material'),
        (3,14,22,'lantern','porche_farol_hanging'),
        (4,11,22,'air','porche_jardinera_ausente'),
        (11,30,8,'air','tejado_cumbrera_ausente'),
        (11,12,20,'stone','entrada_paso_obstruido'),
        (20,12,16,'calcite','torre_marco_material'),
        (5,16,20,'spruce_slab','porche_cubierta_material'),
        (3,21,10,'glass','buhardilla_vidrio_material')]
    for x,y,z,bloque,clave in casos:
        copia=a.copy()
        local.poner(copia,p,x,y,z,bloque)
        if clave.endswith('postigo_ausente'):
            copia[y,z,x-1]=a[y,z,x]
        avisos=auditar(nombre,copia,p,limites)-base
        assert ('guarda_'+clave,x+197,y,z+72) in avisos,avisos
        assert not any(t[0].startswith('guarda_') for t in auditar('Otra',copia,p,limites))
    copia=a.copy()
    local.poner(copia,p,2,12,7,'spruce_trapdoor[open=true,half=bottom,facing=west]')
    assert not analizar(copia,p,limites)[1]
    local.poner(copia,p,2,12,7,'oak_trapdoor[open=true,facing=west]')
    assert list(comparar_ventanas(copia,p))==[('lateral',(3,12,7),9,10)]
    previa=a.copy()
    for x,y,z,v in json.loads((local.ROOT/'pruebas/guardabosques52.json').read_text()):
        local.poner(previa,p,x,y,z,v)
    assert analizar(previa,p,limites)[1]
    print(len(list(piezas())),'comprobaciones de posición,',len(casos),'alteraciones detectadas')

if __name__=='__main__':
    probar()
