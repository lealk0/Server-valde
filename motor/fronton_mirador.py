"""Control del frontón sur del Mirador. XYZ del pueblo, de dentro hacia fuera."""
def revisar(bloque, avisar):
    def exigir(x,y,z,tipo,regla):
        if bloque(x,y,z)!=tipo:
            avisar('mirador_'+regla,x,y,z)

    # Un motivo central, con soporte real y una sola lámpara en el eje.
    for y in range(26,29):
        exigir(23,y,159,'stripped_dark_oak_log','poste')
    exigir(23,27,160,'dark_oak_planks','soporte_farol')
    exigir(23,26,160,'lantern','farol')
    for x in range(21,26):
        exigir(x,25,159,'stripped_dark_oak_log','dintel')
        exigir(x,25,160,'dark_oak_slab','cornisa')
        exigir(x,21,160,'spruce_slab','repisa')
        for y in range(22,25):
            borde=x in (21,25)
            exigir(x,y,159,'stripped_dark_oak_log' if borde else 'orange_stained_glass','marco')
            exigir(x,y,160,'spruce_trapdoor' if borde else 'air','postigo' if borde else 'vidrio_tapado')

    # La cubierta izquierda se cruza con el mirador. Solo comparar los
    # espacios libres dentro de cada faldón, sin exigir techos idénticos.
    for y,radio in [(26,3),(27,2),(28,2),(29,1)]:
        for x in range(23-radio,24+radio):
            if x!=23:
                exigir(x,y,158,'calcite','relleno')
                for z in (159,160):
                    exigir(x,y,z,'air','adorno_suelto')
    for y in range(22,26):
        for x in range(26,29 if y<25 else 28):
            exigir(x,y,158,'calcite','relleno')
            for z in (159,160):
                exigir(x,y,z,'air','adorno_suelto')
