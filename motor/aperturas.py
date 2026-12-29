"""Controles de encuentros de paredes y pasos declarados por parcela."""

# (poste x,z, avance X y Z hasta las jambas, base, entrepiso, coronación).
ESQUINAS = {'Nogal': [(69,96,3,4,11,15,18)]}
# Segmentos de paso con holgura para el jugador. No imponer muros aquí.
PASOS = {'Nogal': [(78,80,110,112,11), (78,80,110,112,16)]}


def cierre(b):
    return bool(b) and (b.endswith(('_log','_wood','_planks','glass','_bricks'))
                        or b in ('stone','calcite','cobblestone','andesite'))


def revisar(nombre,bloque,avisar):
    for x,z,ancho,fondo,base,medio,tope in ESQUINAS.get(nombre,()):
        for y in range(base,tope+1):
            poste=bloque(x,y,z) or ''
            if not cierre(poste) or (y>base and not poste.endswith(('_log','_wood'))):
                avisar('esquina_sin_poste',x,y,z)
        for dx,dz,largo in ((1 if ancho>0 else -1,0,abs(ancho)),(0,1 if fondo>0 else -1,abs(fondo))):
            for inferior,superior in ((base,medio),(medio,tope)):
                for i in range(1,largo):
                    u,v=x+i*dx,z+i*dz
                    for y in range(inferior,superior+1):
                        if cierre(bloque(u,y,v)):
                            continue
                        # Un postigo, maceta o escalera no sella la fachada.
                        clave='hueco_en_esquina'
                        if y<superior and not cierre(bloque(u,y+1,v)):
                            clave='falsa_entrada'
                        avisar(clave,u,y,v)
            for y in (base+1,medio+1):
                for i in range(1,largo):
                    u,v=x+i*dx,z+i*dz
                    for h in range(y,y+3):
                        if not (bloque(u,h,v) or '').endswith('glass'):
                            continue
                        for distancia in (1,2):
                            xx=u-distancia*(1 if ancho>0 else -1)*abs(dz)
                            zz=v-distancia*(1 if fondo>0 else -1)*abs(dx)
                            if bloque(xx,h,zz) not in (None,'air'):
                                avisar('ventana_de_esquina_tapada',xx,h,zz)
    for izq,der,inicio,fin,y in PASOS.get(nombre,()):
        for x in range(izq,der+1):
            for z in range(inicio,fin+1):
                for h in (y,y+1):
                    if bloque(x,h,z)!='air':
                        avisar('paso_obstruido',x,h,z)
