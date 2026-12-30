"""Regresión local, sin escribir cambios en el mapa."""
import numpy as np
from scipy.ndimage import label
from local import parcela, LOTS
from cubiertas import envolvente, JARDIN, revisar

def test_cubierta():
    nombre='Local del jardín'
    limites=LOTS[nombre]
    x0,_,z0,_=limites
    a,p=parcela(nombre)
    plano=envolvente(JARDIN)
    assert plano==envolvente(reversed(JARDIN))
    assert not revisar(nombre,a,p,limites)
    assert plano[166,153]==(19,None)
    for x,y,z,b,fallo in [
        (162,23,150,'air','cumbrera_interrumpida'),
        (166,19,153,'air','cumbrera_interrumpida'),
        (166,19,153,'dark_oak_slab','union_incompleta'),
        (161,22,149,'dark_oak_stairs[facing=west]','pendiente_incorrecta'),
        (161,22,149,'air','hueco_cubierta'),
        (169,21,153,'spruce_planks','saliente_sobre_techo')]:
        copia=a.copy()
        copia[y,z-z0,x-x0]=len(p)
        assert (fallo,x,y,z) in revisar(nombre,copia,p+[b],limites)
    # Cerrar solo la puerta en una copia y buscar fugas de aire por caras.
    aire=a==p.index('air')
    aire[11:15,159-z0,161-x0:164-x0]=False
    regiones,_=label(aire)
    sala=regiones[12,153-z0,162-x0]
    assert sala and sala==regiones[12,153-z0,171-x0]
    assert sala!=regiones[-1,153-z0,162-x0]
    print(len(plano),'columnas verificadas, 6 fallos detectados y recinto cerrado')

if __name__=='__main__':
    test_cubierta()

def test_paseo():
    from cubiertas import PASEO
    nombre='Local del paseo'
    a,p=parcela(nombre)
    limites=LOTS[nombre]
    x0,_,z0,_=limites
    assert not revisar(nombre,a,p,limites)
    assert envolvente(PASEO)==envolvente(reversed(PASEO))
    aire=a==p.index('air')
    rutas,_=label(aire[11]&aire[12]&~aire[10])
    sala=rutas[184-z0,168-x0]
    for x,z in [(168,176),(159,183),(168,189)]:
        assert sala and rutas[z-z0,x-x0]==sala
    aire[11:15,179-z0,167-x0:170-x0]=False
    zonas,_=label(aire)
    assert zonas[12,184-z0,168-x0]!=zonas[-1,184-z0,168-x0]
    print(len(envolvente(PASEO)), 'columnas del Paseo, tres rutas libres y recinto cerrado')

if __name__=='__main__':
    test_paseo()
