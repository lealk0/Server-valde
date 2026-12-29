"""Reproduce el retranqueo de 0.57 y separa accesos de huecos accidentales."""
import json
import local
from arquitectura import auditar


def probar():
    limites=local.LOTS['Nogal']
    actual,p=local.parcela('Nogal')
    def evaluar(a):
        return auditar('Nogal',a,p,limites)
    def poner(a,x,y,z,b):
        local.poner(a,p,x-limites[0],y,z-limites[2],b)
    anterior=actual.copy()
    for fila in json.loads((local.ROOT/'pruebas/nogal57.json').read_text()):
        poner(anterior,*fila)
    avisos=evaluar(anterior)
    assert any(k=='falsa_entrada' for k,*_ in avisos)
    assert not any(k=='paso_obstruido' for k,*_ in avisos)
    assert not evaluar(actual)
    for x,y,z,estado,clave in [
        (69,17,96,'air','esquina_sin_poste'),
        (70,17,96,'spruce_trapdoor','hueco_en_esquina'),
        (69,12,98,'flowering_azalea_leaves','hueco_en_esquina'),
        (68,16,98,'spruce_slab','ventana_de_esquina_tapada'),
        (79,11,110,'calcite','paso_obstruido'),
        (79,17,112,'spruce_log','paso_obstruido')]:
        copia=actual.copy()
        poner(copia,x,y,z,estado)
        assert (clave,x,y,z) in evaluar(copia)
    print('Detectada la esquina de 0.57. Accesos y seis alteraciones verificados.')


if __name__=='__main__':
    probar()
