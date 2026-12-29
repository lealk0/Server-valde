"""Compara los márgenes dentro de cada tramo de la fachada, piso por piso."""
import numpy as np
from local import parcela

def comprobar(a, paleta):
    bloques = np.array([s.split('[')[0] for s in paleta])[a]
    fallos = []
    def tramo(cara, pared, exterior, y, inicio, ancho):
        fin = inicio + ancho
        for fila in (y, y+1):
            vidrio = np.flatnonzero(pared[fila, inicio:fin] == 'orange_stained_glass')
            if vidrio.tolist() != list(range(1, ancho-1)):
                fallos.append((cara, inicio, fila, 'vidrio descentrado o incompleto'))
            piezas = exterior[fila, inicio:fin].tolist()
            if piezas != ['spruce_trapdoor'] + ['air']*(ancho-2) + ['spruce_trapdoor']:
                fallos.append((cara, inicio, fila, 'postigos o frente'))
        if cara != 'porche' or y == 12:
            repisa = exterior[y-1, inicio:fin].tolist()
            if repisa != ['air'] + ['spruce_slab']*(ancho-2) + ['air']:
                fallos.append((cara, inicio, y, 'repisa'))
    for y in (12, 17):
        for x, u, nombre, centros in [(3,2,'oeste',(8,12,16)),(19,20,'este',(8,12))]:
            for c in centros:
                tramo(nombre, bloques[:,:,x], bloques[:,:,u], y, c-1, 3)
                if (bloques[y:y+2,c,2*u-x] != 'air').any():
                    fallos.append((nombre, c, y, 'alero'))
        for c in ((5,17) if y == 12 else (5,9,13,17)):
            tramo('trasera', bloques[:,6,:], bloques[:,5,:], y, c-1, 3)
        for inicio in (4,15):
            tramo('porche', bloques[:,19,:], bloques[:,20,:], y, inicio, 4)
    return fallos

if __name__ == '__main__':
    errores = comprobar(*parcela('Guardabosques'))
    if errores:
        raise SystemExit(str(errores))
    print('20 ventanas centradas y con postigos simétricos')
