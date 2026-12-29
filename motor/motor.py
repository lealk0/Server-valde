"""Construcción y diagnóstico de estructuras Sponge v2 y v3. Java 1.20.1."""
import struct, gzip, json, io, sys
from collections import Counter, deque
from pathlib import Path
import numpy as np
from scipy.ndimage import label, find_objects

def leer(archivo):
    with gzip.open(archivo,'rb') as f:
        raw=f.read(80000001)
    if len(raw)>80000000: raise ValueError("NBT demasiado grande")
    f=io.BytesIO(raw)
    def read(n):
        if not 0<=n<=len(raw):raise ValueError("Longitud incorrecta")
        v=f.read(n)
        if len(v)!=n:raise ValueError("NBT incompleto")
        return v
    def num(t):return struct.unpack('>'+t,read(struct.calcsize('>'+t)))[0]
    def string():return read(num('H')).decode('utf8','replace')
    def obj(t):
        if 1<=t<=6:return num('bhiqfd'[t-1])
        if t==7:return read(num('i'))
        if t==8:return string()
        if t==9:
            code,count=num('B'),num('i')
            if not 0<=count<=2000000:raise ValueError('Lista inválida')
            return [obj(code) for _ in range(count)]
        if t==10:
            out={}
            while (c:=num('B')):
                k=string()
                out[k]=obj(c)
            return out
        if t in (11,12):return np.frombuffer(read(num('i')*(4 if t==11 else 8)),dtype='>i4' if t==11 else '>i8')
        raise ValueError('Tipo NBT desconocido')
    if num('B')!=10:raise ValueError('Se esperaba un compuesto NBT')
    string();d=obj(10);d=d.get('Schematic',d)
    if d.get('Version') not in (2,3):raise ValueError('Se requiere Sponge v2/v3')
    blocks=d.get('Blocks',d);p=blocks['Palette']
    if not p or max(p.values())>=65535 or min(p.values())<0:raise ValueError('Paleta inválida')
    palette=[None]*(1+max(p.values()))
    for b,i in p.items():palette[i]=b.removeprefix('minecraft:')
    data=blocks.get('Data',blocks.get('BlockData'))
    shape=tuple(d[k] for k in ('Height','Length','Width'))
    if min(shape)<1 or int(np.prod(shape))>20000000:raise ValueError('Volumen inválido')
    ar=np.frombuffer(data,'u1')
    if ar.max()>=128:
        def unpack():
            a=n=0
            for x in data:
                a|=(x&127)<<n
                if x<128:yield a;a=n=0
                else:n+=7
                if n>14:raise ValueError('VarInt incorrecto')
            if n:raise ValueError('Datos truncados')
        ar=np.fromiter(unpack(),dtype=np.uint16)
    if any(i>=len(palette) or palette[i] is None for i in np.unique(ar)):raise ValueError('Índice inválido')
    return ar.reshape(shape),palette

def informe(A,P):
    mask=~np.isin(A,[i for i,b in enumerate(P) if b in ('air','cave_air','void_air')])
    L,n=label(mask)
    sizes=np.bincount(L.ravel())
    disconnected=[{'inicio_xyz':[v[2].start,v[0].start,v[1].start],'bloques':int(sizes[i])} for i,v in enumerate(find_objects(L),1) if v[0].start>0]
    counts=Counter()
    for i,k in enumerate(np.bincount(A.ravel())):
        if k and P[i] not in ('air','cave_air','void_air'):counts[P[i].split('[')[0]]+=int(k)
    h,z,x=A.shape
    return dict(dimensions_xyz=[x,h,z],bloques=int(mask.sum()),materiales=len(counts),grupos_conexos=n,
        grupos_sin_contacto_con_base=len(disconnected),ejemplos=disconnected[:25],inventario=dict(counts.most_common()))

class Taller:
    def __init__(self,x,y,z):
        self.P=['air']; self.A=np.zeros((y,z,x),dtype=np.uint16)
    def caja(self,x,y,z,X,Y,Z,b):
        h,d,w=self.A.shape
        if not (0<=x<=X<w and 0<=y<=Y<h and 0<=z<=Z<d):raise ValueError((x,y,z,X,Y,Z))
        if b not in self.P:self.P.append(b)
        if len(self.P)>65534:raise ValueError('Paleta demasiado grande')
        self.A[y:Y+1,z:Z+1,x:X+1]=self.P.index(b)
    def punto(self,x,y,z,b):self.caja(x,y,z,x,y,z,b)
    def tramo(self,x,y,z,alto,b):self.caja(x,y,z,x,y+alto-1,z,b)
    def reparar(self):
        # Solo recoloca faroles que puedan sujetarse por la cara opuesta.
        cambios=[]
        for nombre,delta,inverso in [('lantern',-1,'lantern[hanging=true]'),('lantern[hanging=true]',1,'lantern')]:
            if nombre not in self.P:continue
            for y,z,x in zip(*np.where(self.A==self.P.index(nombre))):
                if 0<y<len(self.A)-1 and not self.A[y+delta,z,x] and self.A[y-delta,z,x]:
                    soporte=self.P[self.A[y-delta,z,x]]
                    if soporte.endswith(('_planks','_log','_bricks','_wool')) or soporte in ('stone','bricks','calcite'):
                        self.punto(x,y,z,inverso);cambios.append([int(x),int(y),int(z)])
        return cambios
    def guardar(self,path,offset):
        schematic(self.A,offset,path,self.P)
        B,Q=leer(path)
        assert self.P==Q and np.array_equal(self.A,B)
def H(i):return struct.pack('>H',i)
def I(i):return struct.pack('>i',i)
def ss(t):return H(len(t))+t.encode()
def tag(i,n,p):return bytes([i])+ss(n)+p
def ints(n,v):return tag(9,n,b'\3'+I(len(v))+b''.join(map(I,v)))
def nt(n,p):return tag(10,n,p+b'\0')
def states(b):
 v=b.split('[');props=b''
 if len(v)==2:props=nt('Properties',b''.join(tag(8,k,ss(s)) for k,s in (i.split('=') for i in v[1][:-1].split(','))))
 return tag(8,'Name',ss('minecraft:'+v[0]))+props+b'\0'
def objects(n,ls):return tag(9,n,b'\x0a'+I(len(ls))+b''.join(ls))
ver=tag(3,'DataVersion',I(3465))
def save(path,raw):
 with gzip.open(path,'wb',compresslevel=6) as o:o.write(raw)

def schematic(L,offset,path,P):
 y,z,x=L.shape
 pal=nt('Palette',b''.join(tag(3,'minecraft:'+b,I(i)) for i,b in enumerate(P)))
 assert len(P)<65535
 def encode(i):
    return bytes([i]) if i<128 else bytes([128|(i&127)])+encode(i>>7)
 data=L.astype('u1').tobytes() if len(P)<=128 else b''.join(map([encode(i) for i in range(len(P))].__getitem__,L.ravel()))
 save(path,nt('Schematic',tag(3,'Version',I(2))+ver+b''.join(tag(2,k,H(i)) for k,i in zip(['Width','Height','Length'],[x,y,z]))+tag(11,'Offset',I(3)+b''.join(map(I,offset)))+nt('Metadata',b''.join(tag(3,'WEOffset'+k,I(i)) for k,i in zip('XYZ',offset)))+tag(3,'PaletteMax',I(len(P)))+pal+tag(7,'BlockData',I(len(data))+data)+objects('BlockEntities',[])+objects('Entities',[])))
if __name__=='__main__':
    print(json.dumps(informe(*leer(sys.argv[1])),indent=2,ensure_ascii=False))
