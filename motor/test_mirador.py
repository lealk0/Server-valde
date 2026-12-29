"""Ensayos del frontón en copias de la parcela. Nunca se escribe en el mapa."""
import local
from arquitectura import auditar

def probar():
    a,p=local.parcela('Mirador')
    limites=local.LOTS['Mirador']
    def fallos(m):
        return {i for i in auditar('Mirador',m,p,limites) if i[0].startswith('mirador_')}
    assert not fallos(a)
    casos=[
        (22,26,160,'yellow_stained_glass','adorno_suelto'),
        (28,23,160,'spruce_stairs[facing=west,half=top]','adorno_suelto'),
        (26,24,160,'spruce_fence','adorno_suelto'),
        (23,27,160,'air','soporte_farol'),
        (23,26,160,'shroomlight','farol'),
        (21,25,159,'air','dintel'),
        (22,25,160,'air','cornisa'),
        (24,23,160,'dark_oak_planks','vidrio_tapado'),
        (25,24,160,'air','postigo'),
        (27,23,158,'air','relleno')]
    for x,y,z,v,clave in casos:
        b=a.copy()
        local.poner(b,p,x-limites[0],y,z-limites[2],v)
        assert ('mirador_'+clave,x,y,z) in fallos(b)
    print(len(casos),'alteraciones detectadas')

if __name__=='__main__':
    probar()
