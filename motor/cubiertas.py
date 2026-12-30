"""Cubiertas a dos aguas cruzadas. Cotas en bloques, antes del remate."""
from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class DosAguas:
    eje: str
    centro: int
    altura: int
    inicio: int
    fin: int
    radio: int

    def celdas(self):
        if self.eje not in ('x','z') or self.inicio>self.fin or self.radio<1:
            raise ValueError('Geometría de cubierta inválida')
        for t in range(self.inicio,self.fin+1):
            for d in range(-self.radio,self.radio+1):
                punto=(t,self.centro+d) if self.eje=='x' else (self.centro+d,t)
                caras=('south','north') if self.eje=='x' else ('east','west')
                yield punto,(self.altura-abs(d),caras[d>0] if d else None)

def envolvente(tramos):
    """Gana el faldón más alto. Dos pendientes distintas a igual cota
    comparten una pieza maciza de limahoya, sin escaleras superpuestas."""
    techo={}
    for tramo in tramos:
        for punto,(y,cara) in tramo.celdas():
            anterior=techo.get(punto)
            if anterior is None or anterior[0]<y:
                techo[punto]=(y,cara)
            elif anterior[0]==y and anterior[1]!=cara:
                techo[punto]=(y,None)
    return techo

JARDIN=(DosAguas('z',162,23,144,161,7),
        DosAguas('x',153,19,153,174,3))
PASEO=(DosAguas('x',185,22,160,176,7),
       DosAguas('z',168,22,177,185,6),
       DosAguas('z',168,20,185,193,4),
       DosAguas('x',183,17,156,161,3))
@dataclass(frozen=True)
class Chapitel:
    x:int
    z:int
    alturas:tuple
    def celdas(self):
        r=len(self.alturas)-1
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                yield (self.x+i,self.z+j),(self.alturas[max(abs(i),abs(j))],None)

LONJA=(DosAguas('z',54,28,138,155,8),
       DosAguas('x',146,25,46,62,5),
       DosAguas('z',51,18,134,138,3),
       Chapitel(61,154,(34,32,30,29)))
REMATES={"Lonja":{(61,35,154):"spruce_fence",(61,36,154):"lantern"}}
PLANOS={"Lonja":LONJA, 'Local del jardín':JARDIN, 'Local del paseo':PASEO}

def revisar(nombre,a,p,limites):
    tramos=PLANOS.get(nombre,())
    x0,_,z0,_=limites
    avisos=set()
    if not tramos:return avisos
    techo=envolvente(tramos)
    # Excluir la vegetación que cruza el borde del modelo.
    solido=np.array([b!='air' and not b.split('[')[0].endswith('_leaves') for b in p])
    for (x,z),(y,cara) in techo.items():
        col=a[:,z-z0,x-x0]
        b=p[col[y]]
        if not solido[col[y]]:
            avisos.add(('hueco_cubierta' if cara else 'cumbrera_interrumpida',x,y,z))
        elif cara and ('_stairs[' not in b or 'facing='+cara not in b or 'half=top' in b):
            avisos.add(('pendiente_incorrecta',x,y,z))
        elif not cara and ('_stairs' in b or '_slab' in b):
            avisos.add(('union_incompleta',x,y,z))
        for h in np.flatnonzero(solido[col[y+1:]])+y+1:
            if REMATES.get(nombre,{}).get((x,int(h),z))==p[col[h]].split("[")[0]:continue
            if not cara and h==y+1 and '_slab' in p[col[h]] and 'type=top' not in p[col[h]]:
                continue
            avisos.add(('saliente_sobre_techo',x,int(h),z))
    return avisos
