"""Ficha local de la casa 0.54. Coordenadas relativas al lote en X y Z."""
from collections import Counter, defaultdict
from pathlib import Path
import json

FICHA = json.loads((Path(__file__).resolve().parents[1]/'datos/guardabosques.json').read_text())
M = FICHA['materiales']
DIRECCION = {'east':(1,0),'west':(-1,0),'north':(0,-1),'south':(0,1)}


def estado(s):
    nombre,_,props = s.removeprefix('minecraft:').partition('[')
    return nombre,dict(k.split('=',1) for k in props.rstrip(']').split(',') if k)


def piezas():
    """Genera las mismas reglas en el plano local de cada orientación."""
    for v in FICHA['ventanas']:
        grupo,cara,n = v['grupo'],v['cara'],v['ancho']
        dx,dz = DIRECCION[cara]
        for inicio in v['inicios']:
            for y in v['pisos']:
                for k in range(n):
                    x,z = (v['plano'],inicio+k) if dx else (inicio+k,v['plano'])
                    borde = k in (0,n-1)
                    pared = M['muro']
                    if grupo=='torre' and y==12:
                        pared='stone_bricks'
                    if grupo=='buhardilla':
                        pared=M['pilar']
                    for h in (y,y+1):
                        yield grupo,'marco' if borde else 'vidrio',(x,h,z),pared if borde else M['vidrio']
                        if borde:
                            yield grupo,'postigo',(x+dx,h,z+dz),M['postigo']+f'[facing={cara},half=bottom,open=true]'
                        else:
                            yield grupo,'frente',(x+dx,h,z+dz),'air'
                    if not borde:
                        cubierta = grupo=='porche' and y==17
                        yield grupo,'cubierta' if cubierta else 'repisa',(x+dx,y-1,z+dz),'spruce_planks' if cubierta else M['repisa']
    for x in FICHA['postes_porche']:
        yield 'porche','base',(x,11,21),'chiseled_stone_bricks'
        for y in range(12,15):
            yield 'porche','poste',(x,y,21),M['poste_porche']
        yield 'porche','farol',(x,14,22),M['farol']
    for x in (9,13):
        yield 'entrada','farol',(x,13,20),M['farol']
    for x in range(10,13):
        for z in range(19,23):
            for y in range(11,14):
                yield 'entrada','paso',(x,y,z),'air'
    for inicio in FICHA['jardineras']:
        for x in range(inicio,inicio+4):
            yield 'porche','jardinera',(x,11,22),M['postigo']+'[facing=south,half=bottom,open=true]'
            yield 'porche','azalea',(x,11,21),'azalea_leaves|flowering_azalea_leaves'
    for x,fin in [(3,18),(19,14)]:
        for z in range(6,fin+1):
            yield 'lateral','cornisa',(x+(-1 if x==3 else 1),15,z),M['cornisa']
            if (z-6)%4:
                yield 'lateral','viga',(x,15,z),M['pilar']+'[axis=z]'
            else:
                for y in range(12,19):
                    yield 'lateral','pilar',(x,y,z),M['pilar']+'[axis=y]'
    for x in range(4,19):
        if (x-3)%4:
            yield 'trasera','viga',(x,15,6),M['pilar']+'[axis=x]'
    # Las intersecciones de la buhardilla y la torre tienen pendientes propias.
    for z in range(6,20):
        for x in range(2,11):
            if not (8<=z<=13):
                yield 'tejado','faldon',(x,18+x,z),'spruce_stairs[facing=east,half=bottom]'
            if z<14:
                yield 'tejado','faldon',(22-x,18+x,z),'spruce_stairs[facing=west,half=bottom]'
    for z in range(4,22):
        yield 'tejado','cumbrera',(11,30,z),'dark_oak_slab[type=bottom]'
        yield 'tejado','caballete',(11,29,z),'dark_oak_planks'
        for x,cara in ((1,'east'),(21,'west')):
            yield 'tejado','alero',(x,19,z),f'dark_oak_stairs[facing={cara},half=bottom]'
    # El remate secundario termina en el muro, sin invadir el interior.
    for z in range(20,23):
        yield 'fronton','cumbrera',(11,23,z),'dark_oak_slab[type=bottom]'
        yield 'fronton','altura',(11,24,z),'air'
        for distancia in range(1,5):
            for signo,cara in ((-1,'east'),(1,'west')):
                x=11+signo*distancia
                yield 'fronton','pendiente',(x,23-distancia,z),f'dark_oak_stairs[facing={cara},half=bottom,shape=straight]'
    for x in range(10,13):
        yield 'fronton','dintel',(x,21,21),M['pilar']+'[axis=x]'
        yield 'fronton','borde',(x,21,22),'dark_oak_slab[type=top]'
        for y in (18,19,20):
            yield 'fronton','luz',(x,y,22),'air'
    yield 'fronton','cierre',(11,22,22),'dark_oak_planks'
    for y in range(21,25):
        yield 'fronton','eje',(11,y,19),M['pilar']+'[axis=y]'
        for x in (10,12):
            yield 'fronton','encuentro',(x,y,19),'calcite'
    for d in range(-4,5):
        yield 'fronton','interior',(11+d,23-abs(d),18),'air'
    for x in (10,12):
        for y in (21,22):
            yield 'atico','vidrio',(x,y,6),M['vidrio']
            yield 'atico','postigo',(9 if x==10 else 13,y,5),M['postigo']+'[facing=north,half=bottom,open=true]'
        yield 'atico','repisa',(x,20,5),M['repisa']


def analizar(a,p,limites):
    x0,_,z0,_=limites
    if [x0,z0]!=FICHA['origen_xz']:
        raise ValueError('Comprueba el origen de la ficha del Guardabosques')
    paleta=[estado(s) for s in p]
    frecuencias=defaultdict(Counter)
    incidencias=[]
    for grupo,rol,(x,y,z),esperado in piezas():
        bloque,props=paleta[a[y,z,x]]
        nombre,requisitos=estado(esperado)
        frecuencias[grupo,rol][bloque]+=1
        motivo=None
        if bloque not in nombre.split('|'):
            motivo='ausente' if bloque=='air' else 'obstruido' if nombre=='air' else 'material'
        else:
            defecto={'shape':'straight','axis':'y','type':'bottom','half':'bottom','open':'false','facing':'north','hanging':'false'}
            for propiedad,valor in requisitos.items():
                if props.get(propiedad,defecto.get(propiedad))!=valor:
                    motivo=propiedad
                    break
        if motivo:
            clave=f'guarda_{grupo}_{rol}_{motivo}'
            incidencias.append(((clave,x+x0,y,z+z0),esperado,p[a[y,z,x]]))
    for grupo,(x,y,z),n,total in comparar_ventanas(a,p):
        incidencias.append(((f'guarda_{grupo}_patron',x+x0,y,z+z0),
                            f'patrón de {n} de {total} ventanas','variante minoritaria'))
    return frecuencias,incidencias


def informe(a,p,limites):
    grupos,errores=analizar(a,p,limites)
    for (grupo,rol),recuento in sorted(grupos.items()):
        resumen=', '.join(f'{material} × {n}' for material,n in recuento.most_common())
        print(f'{grupo} / {rol}   {resumen}')
    for (clave,x,y,z),esperado,actual in errores:
        print(f'{clave} X={x} Y={y} Z={z}   {actual} → {esperado}')
    print(len(errores),'diferencias con la ficha',FICHA['version'])


def comparar_ventanas(a,p):
    """Compara ventanas equivalentes incluso si se ha modificado la ficha."""
    familias=defaultdict(list)
    paleta=[estado(s) for s in p]
    for v in FICHA['ventanas']:
        cara,n=v['cara'],v['ancho']
        dx,dz=DIRECCION[cara]
        for inicio in v['inicios']:
            for y in v['pisos']:
                x,z=(v['plano'],inicio) if dx else (inicio,v['plano'])
                firma=[]
                for h in (y,y+1):
                    for k in range(n):
                        xx,zz=x+k*abs(dz),z+k*abs(dx)
                        b,props=paleta[a[h,zz,xx]]
                        frente,q=paleta[a[h,zz+dz,xx+dx]]
                        # La piedra del zócalo de la torre es intencional.
                        if v['grupo']=='torre' and y==12 and b=='stone_bricks':
                            b=M['muro']
                        firma.append((b,frente,q.get('facing','north')==cara if frente.endswith('_trapdoor') else None,
                                      q.get('open','false'),q.get('half','bottom')))
                familias[v['grupo']].append(((x,y,z),tuple(firma)))
    for grupo,lista in familias.items():
        patron,n=Counter(firma for _,firma in lista).most_common(1)[0]
        if 2*n>len(lista):
            for pos,firma in lista:
                if firma!=patron:
                    yield grupo,pos,n,len(lista)
