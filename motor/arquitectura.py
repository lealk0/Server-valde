"""Comprobaciones de fachada. Coordenadas XYZ en el pueblo, matriz en YZX."""
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import label
from cubiertas import revisar as revisar_cubierta
from centrado import revisar_tramos
from aperturas import revisar as revisar_aperturas

VENTANAS = json.loads((Path(__file__).resolve().parents[1]/'datos/ventanas.json').read_text(encoding='utf8'))
NORMAL = {'N':(0,-1),'S':(0,1),'E':(1,0),'O':(-1,0)}

def auditar(nombre, matriz, paleta, limites):
    x0,_,z0,_ = limites
    tipos = np.array([v.split('[')[0] for v in paleta], dtype=object)
    forma = matriz.shape
    avisos = revisar_tramos(matriz, paleta, limites)
    avisos.update(revisar_cubierta(nombre,matriz,paleta,limites))
    if nombre == "Guardabosques":
        from guardabosques import analizar
        avisos.update(aviso for aviso,_,_ in analizar(matriz,paleta,limites)[1])

    def bloque(x,y,z):
        if 0<=y<forma[0] and 0<=z-z0<forma[1] and 0<=x-x0<forma[2]:
            return tipos[matriz[y,z-z0,x-x0]]
        return None

    def revisar(clave,x,y,z):
        avisos.add((clave,int(x),int(y),int(z)))

    revisar_aperturas(nombre,bloque,revisar)

    # Las piezas que alcanzan el borde pueden tener apoyo en la parcela vecina.
    masas,_ = label(matriz != paleta.index('air'))
    bordes = np.unique(np.concatenate([cara.ravel() for cara in
        (masas[0], masas[:,0], masas[:,-1], masas[:,:,0], masas[:,:,-1])]))
    for k in np.setdiff1d(np.unique(masas),bordes):
        if k:
            y,z,x = np.argwhere(masas==k)[0]
            revisar('pieza_aislada',x+x0,y,z+z0)

    colgantes = np.array(['lantern[' in v and 'hanging=true' in v for v in paleta])
    for y,z,x in np.argwhere(colgantes[matriz]):
        if bloque(x+x0,y+1,z+z0)=='air':
            revisar('farol_sin_apoyo',x+x0,y,z+z0)

    # Un hueco se mide en el plano de su pared, no según la cámara.
    for cara,x,y,z,ancho,alto in VENTANAS.get(nombre,[]):
        dx,dz = NORMAL[cara]
        for i in range(ancho):
            xx,zz=x+i*abs(dz), z+i*abs(dx)
            for yy in range(y,y+alto):
                if 'glass' not in (bloque(xx,yy,zz) or ''):
                    revisar('falta_vidrio',xx,yy,zz)
                    continue
                for signo,clave in [(1,'frente_ocupado'),(-1,'interior_ocupado')]:
                    u,v=xx+signo*dx,zz+signo*dz
                    vecino=bloque(u,yy,v)
                    if vecino and vecino!='air' and 'glass' not in vecino:
                        revisar(clave,u,yy,v)
            for yy,clave in [(y-1,'sin_antepecho'),(y+alto,'sin_dintel')]:
                if bloque(xx,yy,zz)=='air':
                    revisar(clave,xx,yy,zz)
        # Revisar ambas jambas evita que un postigo en otro plano oculte el vacío.
        for i in (-1,ancho):
            xx,zz=x+i*abs(dz),z+i*abs(dx)
            for yy in range(y,y+alto):
                if bloque(xx,yy,zz)=='air':
                    # Los laterales abiertos de los pasos y sus retranqueos se
                    # comprueban en planta. No sugerir cerrarlos automáticamente.
                    paso = (nombre=='Parra' and yy in (12,13) and
                            ((zz==218 and xx in (18,20,22,24)) or
                             (zz==231 and xx in (20,22))))
                    if not paso:
                        revisar('jamba_abierta',xx,yy,zz)

    if nombre=='Mirador':
        from fronton_mirador import revisar as revisar_fronton
        revisar_fronton(bloque,revisar)

    if nombre=='Parra':
        for x in (29,32):
            for y in (12,13,14,16,17,18):
                if not (bloque(x,y,228) or '').endswith(('_log','_wood')):
                    revisar('poste_discontinuo',x,y,228)
        for x in range(29,33):
            if bloque(x,11,228)!='stone_bricks':
                revisar('base_esquina',x,11,228)
        for x in range(20,23):
            for y in range(11,14):
                for z in range(213,220):
                    if bloque(x,y,z)!='air':
                        revisar('entrada_ocupada',x,y,z)
        for z in (224,225):
            for x in range(13,31):
                if bloque(x,29,z)=='air':
                    revisar('cumbrera_interrumpida',x,29,z)
        for x in (11,33):
            for z in (219,220,221,223,224,225):
                if bloque(x,11,z)!='spruce_slab':
                    revisar('repisa_discontinua',x,11,z)
        for x in range(26,31):
            for y in range(12,15):
                if 'leaves' in (bloque(x,y,214) or ''):
                    revisar('arbusto_bajo_balcon',x,y,214)
    return avisos

def texto(avisos):
    return '\n'.join(f'{k}  X={x} Y={y} Z={z}' for k,x,y,z in sorted(avisos))

def cambios_de_vidrio(antes, despues, paleta, limites):
    """Detecta nuevos obstáculos o huecos sin imponer un estilo a otros edificios."""
    x0,_,z0,_=limites
    cambios=set()
    vidrio=np.array(['glass' in k.split('[')[0] for k in paleta])
    aire=paleta.index('air')
    for y,z,x in np.argwhere(antes!=despues):
        if vidrio[antes[y,z,x]] and despues[y,z,x]==aire:
            cambios.add(('vidrio_retirado',int(x+x0),int(y),int(z+z0)))
        if antes[y,z,x]!=aire or vidrio[despues[y,z,x]]:
            continue
        for dx,dz in NORMAL.values():
            if not (0<=x+2*dx<antes.shape[2] and 0<=z+2*dz<antes.shape[1]):
                continue
            if (vidrio[antes[y,z+dz,x+dx]] and vidrio[despues[y,z+dz,x+dx]]
                    and antes[y,z+2*dz,x+2*dx]==aire):
                cambios.add(('revisar_obstaculo',int(x+x0),int(y),int(z+z0)))
    return cambios
