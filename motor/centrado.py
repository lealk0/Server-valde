"""Centrado en el plano local de cada paño. No depende de la cámara."""
import numpy as np


def distribuir(ancho, vidrio=None):
    """Devuelve margen, vidrio y margen. Nunca redondea medio bloque."""
    if vidrio is None:
        vidrio = ancho - 2
    if not 0 < vidrio <= ancho or (ancho - vidrio) % 2:
        raise ValueError("Ajusta el ancho del vidrio o la distancia entre pilares")
    margen = (ancho - vidrio) // 2
    return margen, vidrio, margen


def tramos(matriz, paleta):
    """Localiza paños con un único hueco entre postes de madera verticales."""
    nombres = [v.split('[')[0].removeprefix('minecraft:') for v in paleta]
    vidrio = np.array([v.endswith(('glass','glass_pane')) for v in nombres])[matriz]
    postes = np.array([v.endswith(('_log','_wood','_stem','_hyphae'))
                       and 'axis=x' not in s and 'axis=z' not in s
                       for v,s in zip(nombres,paleta)])[matriz]
    firmes = postes.copy()
    firmes[1:] &= postes[:-1]
    firmes[0] = False
    firmes[:-1] |= firmes[1:].copy()
    bloques = np.array(nombres, dtype=object)[matriz]
    for eje in (2,1):
        # Vista Y, plano fijo, distancia a lo largo del muro.
        b,g,p = (np.swapaxes(v,2,eje) for v in (bloques,vidrio,firmes))
        for y,f in np.argwhere(g.any(axis=2)):
            pilares = np.flatnonzero(p[y,f])
            for izq,der in zip(pilares,pilares[1:]):
                i,j = int(izq+1),int(der)
                if j-i < 2:
                    continue
                fila = g[y,f,i:j]
                indices = np.flatnonzero(fila)
                if not len(indices) or len(indices)!=indices[-1]-indices[0]+1:
                    continue
                if any(k in ('air','cave_air') or k.endswith(('_door','_trapdoor'))
                       for k in b[y,f,i:j]):
                    continue
                yield eje,int(f),i,j,int(y),int(indices[0]),int(indices[-1])+1,b


def revisar_tramos(matriz, paleta, limites):
    x0,_,z0,_ = limites
    avisos = set()
    anteriores = {}
    for eje,f,i,j,y,l,r,b in tramos(matriz,paleta):
        def avisar(tipo, plano=f, fila=y):
            x,z = (i,plano) if eje==2 else (plano,i)
            avisos.add((tipo,x+x0,fila,z+z0))
        ancho = j-i
        clave = eje,f,i,j
        anterior = anteriores.get(clave)
        anteriores[clave] = (y,l,r)
        if not anterior or anterior[0]!=y-1:
            if l != ancho-r:
                avisar('ventana_descentrada')
        elif anterior[1:] != (l,r):
            avisar('vidrio_irregular')
        # Una pareja de postigos es opcional. Si existe, debe ser simétrica.
        for d in (-1,1):
            u = f+d
            if not 0<=u<b.shape[1]:
                continue
            frente = b[y,u,i:j]
            postigos = [k.endswith('_trapdoor') for k in frente]
            if not any(postigos):
                continue
            if postigos != postigos[::-1] or any(postigos[l:r]):
                avisar('postigos_asimetricos',u)
            if y and (not anterior or anterior[0]!=y-1):
                losas = [k.endswith('_slab') for k in b[y-1,u,i:j]]
                if any(losas) and not all(losas) and losas != losas[::-1]:
                    avisar('repisa_descentrada',u,y-1)
            for distancia in (1,2):
                v = f+d*distancia
                if 0<=v<b.shape[1] and any(k.endswith(('_planks','_log','_stairs','_slab','_trapdoor'))
                                            for k in b[y,v,i+l:i+r]):
                    avisar('revisar_alero' if distancia==2 else 'frente_ocupado',v)
    return avisos


def propuestas(matriz, paleta, limites):
    """Ofrece una opción centrada o el ancho necesario para retener el vidrio."""
    x0,_,z0,_ = limites
    for eje,f,i,j,y,l,r,b in tramos(matriz,paleta):
        ancho = j-i
        if l == ancho-r:
            continue
        x,z = (i,f) if eje==2 else (f,i)
        actual = r-l
        # Si se quiere conservar el vidrio, reservar al menos un bloque a cada lado.
        nuevo = max(ancho, actual+2)
        nuevo += (nuevo-actual)%2
        opcion = distribuir(ancho) if ancho>=3 else distribuir(2,2)
        yield (x+x0,y,z+z0,ancho,actual,l,ancho-r,opcion,nuevo)
