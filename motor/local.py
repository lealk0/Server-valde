"""Trabajo por zonas sobre la base fija de Valdeluz 0.45."""
import hashlib, json, sys, re
from pathlib import Path
from collections import Counter
import numpy as np
from motor import leer, schematic

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'datos'
BASE = ROOT/'mapas/Valdeluz45.schem'
CACHE = DATA/'sectores45.npz'
PATCH = DATA/'cambios45.json'
LOTS = json.loads((DATA/'parcelas.json').read_text(encoding='utf8'))
LOTS['Lonja'] = [42,64,134,159]
LOTS['Local del paseo'] = [156,178,174,194]
LOTS['Local del jardín'] = [152,174,143,163]
LOTS['Herrería'] = [67,94,136,157]
LOTS['Pizarra'] = [36,63,215,236]
LOTS['Nogal'] = [66,89,90,114]
LOTS['Mirador'] = [10,36,138,163]
LOTS["Parra"] = [10,34,213,238]
LOTS['Calle japonesa'] = [44,91,173,208]

def preparar():
    a,p = leer(BASE)
    chunks = {f's{x}_{z}': a[:,z:z+16,x:x+16]
              for x in range(0,a.shape[2],16) for z in range(0,a.shape[1],16)}
    np.savez_compressed(CACHE, **chunks, paleta=p, forma=a.shape,
                        firma=hashlib.sha256(BASE.read_bytes()).hexdigest())

def cambios():
    return json.loads(PATCH.read_text(encoding='utf8')) if PATCH.exists() else {}

def poner(a,p,x,y,z,block):
    if block not in p:
        p.append(block)
    a[y,z,x] = p.index(block)

def parcela(nombre, aplicar=True):
    x,X,z,Z = LOTS[nombre]
    with np.load(CACHE,allow_pickle=False) as f:
        p = f['paleta'].tolist()
        a = np.empty((int(f['forma'][0]),Z-z+1,X-x+1),dtype=np.uint16)
        for i in range(x//16*16,X+1,16):
            for j in range(z//16*16,Z+1,16):
                l,r = max(x,i),min(X+1,i+16)
                t,b = max(z,j),min(Z+1,j+16)
                a[:,t-z:b-z,l-x:r-x] = f[f's{i}_{j}'][:,t-j:b-j,l-i:r-i]
    if aplicar:
        for key,v in cambios().items():
            i,y,j = map(int,key.split(','))
            if x<=i<=X and z<=j<=Z:
                poner(a,p,i-x,y,j-z,v)
    return a,p

def revisar(nombre):
    from arquitectura import auditar
    return auditar(nombre,*parcela(nombre),LOTS[nombre])

def editar(nombre,lista,*,simular=False):
    # Las coordenadas compartidas por dos parcelas tienen un único valor.
    x,X,z,Z = LOTS[nombre]
    a,p = parcela(nombre,False)
    from arquitectura import auditar, cambios_de_vidrio, texto
    antes,estados = a.copy(),p.copy()
    delta = cambios()
    for pos,estado in delta.items():
        i,y,j=map(int,pos.split(','))
        if x<=i<=X and z<=j<=Z:
            poner(antes,estados,i-x,y,j-z,estado)
    despues = antes.copy()
    for i,y,j,v in lista:
        if not (x<=i<=X and z<=j<=Z and 0<=y<len(a)):
            raise ValueError('Fuera de la parcela')
        v = v.removeprefix('minecraft:')
        if not re.fullmatch(r'[a-z0-9_]+(\[[a-z0-9_=,]+\])?',v):
            raise ValueError('Formato de bloque incorrecto')
        poner(despues,estados,i-x,y,j-z,v)
        key = f'{i},{y},{j}'
        if p[a[y,j-z,i-x]]==v:
            delta.pop(key,None)
        else:
            delta[key] = v
    limites=LOTS[nombre]
    nuevos=auditar(nombre,despues,estados,limites)-auditar(nombre,antes,estados,limites)
    nuevos.update(cambios_de_vidrio(antes,despues,estados,limites))
    if nuevos:
        print('Avisos nuevos de arquitectura',file=sys.stderr)
        print(texto(nuevos),file=sys.stderr)
    if simular:
        return nuevos
    tmp = PATCH.with_suffix('.tmp')
    tmp.write_text(json.dumps(delta,indent=2,sort_keys=True)+'\n',encoding='utf8')
    tmp.replace(PATCH)
    return nuevos

def exportar(path):
    with np.load(CACHE,allow_pickle=False) as f:
        if str(f['firma'])!=hashlib.sha256(BASE.read_bytes()).hexdigest():
            raise ValueError('Cambió la base 0.45')
    a,p = leer(BASE)
    for key,v in cambios().items():
        poner(a,p,*map(int,key.split(',')),v)
    with Path(path).open('xb') as out:
        import io
        buf=io.BytesIO()
        schematic(a,[-3,-11,-165],buf,p)
        out.write(buf.getvalue())

if __name__=='__main__':
    cmd,*args = sys.argv[1:]
    if cmd=='preparar':
        preparar()
    elif cmd=='guardabosques':
        from guardabosques import informe
        informe(*parcela('Guardabosques'),LOTS['Guardabosques'])
    elif cmd=='centrar':
        from centrado import propuestas
        nombre=args[0]
        anterior={}
        for x,y,z,n,v,izq,der,opcion,nuevo in propuestas(*parcela(nombre),LOTS[nombre]):
            key=(x,z,n,v,izq,der)
            ultimo=anterior.get(key)
            anterior[key]=y
            if ultimo==y-1:
                continue
            print(f'X={x} Y={y} Z={z} | tramo {n} | vidrio {v} | márgenes {izq} y {der} | '
                  f'opción {opcion} | para mantener {v} con dos márgenes, tramo {nuevo}')
    elif cmd=='revisar':
        from arquitectura import texto
        avisos=revisar(args[0])
        print(len(avisos),'avisos')
        print(texto(avisos))
    elif cmd=='simular':
        avisos=editar(args[0],json.loads(Path(args[1]).read_text(encoding='utf8')),simular=True)
        print(len(avisos),'avisos nuevos. No se guardaron cambios.')
    elif cmd=='editar':
        editar(args[0],json.loads(Path(args[1]).read_text(encoding='utf8')))
    elif cmd=='exportar':
        exportar(args[0])
    elif cmd=='ver':
        nombre=args[0]
        a,p=parcela(nombre)
        m=a[19 if nombre=='Molino' else 11:]
        c=Counter()
        for i,n in enumerate(np.bincount(m.ravel())):
            if n and p[i]!='air':
                c[p[i].split('[')[0]]+=int(n)
        print(nombre,LOTS[nombre],a.size,'posiciones',sum(c.values()),'bloques')
        print(c.most_common(10))
    else:
        raise SystemExit('Opciones: preparar, ver, guardabosques, centrar, revisar, simular, editar, exportar')
