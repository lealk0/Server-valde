"""Casos históricos y sintéticos, en memoria."""
import json
import numpy as np
import local
from centrado import distribuir, revisar_tramos, propuestas


def probar():
    for ancho in range(3,12):
        assert distribuir(ancho)==(1,ancho-2,1)
    assert distribuir(5,1)==(2,1,2)
    try:
        distribuir(3,2)
    except ValueError:
        pass
    else:
        raise AssertionError("Se aceptó medio bloque de margen")
    nombre='Guardabosques'
    limites=local.LOTS[nombre]
    actual,p=local.parcela(nombre,False)
    for estado,puntos in json.loads((local.ROOT/'pruebas/guardabosques53.json').read_text()).items():
        for x,y,z in puntos:
            local.poner(actual,p,x,y,z,estado)
    previa=actual.copy()
    for x,y,z,v in json.loads((local.ROOT/'pruebas/guardabosques52.json').read_text()):
        local.poner(previa,p,x,y,z,v)
    def ventanas(a):
        return {i for i in revisar_tramos(a,p,limites) if i[0]=='ventana_descentrada'}
    # Distinguir las dos del ático, que no eran parte de la corrección.
    antes,despues=ventanas(previa),ventanas(actual)
    assert len(antes-despues)==20 and not despues-antes
    assert {y for _,x,y,z in antes-despues}=={12,17}
    assert len(despues)==2 and all(y==21 for _,x,y,z in despues)
    assert any(v[3:]==(3,2,1,0,(1,1,1),4) for v in propuestas(previa,p,limites))
    # Un cambio de medio bloque en ambas plantas pasa la prueba de alineación
    # vertical, pero debe fallar por separado en cada planta.
    prueba=actual.copy()
    for y in (12,17):
        prueba[y:y+2,9,3]=actual[y,8,3]
    assert len(ventanas(prueba)-despues)==2
    otra=actual.copy()
    otra[18,8,1]=actual[18,6,3]
    assert ('revisar_alero',198,18,79) in revisar_tramos(otra,p,limites)
    for n in local.LOTS:
        local.revisar(n)
    print('20 correcciones verificadas, 2 casos de ático diferenciados y',len(local.LOTS),'parcelas revisadas')


if __name__=='__main__':
    probar()
