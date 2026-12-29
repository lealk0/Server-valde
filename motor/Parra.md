# Casa de la Parra · lecciones de 0.47 a 0.50

## Qué pasó

La esquina posterior mostró el límite de comprobar cada fachada por separado. En 0.47 la jardinera y el poste ocupaban dos posiciones contiguas a una ventana. Al retirarlos en 0.48, quedaron vacíos los bloques X 29, Y 17 y 18, Z 228. En 0.49 se quitaron las contraventanas exteriores, pero seguía faltando el lateral del marco. En 0.50 se cerró con un poste y se alinearon los dos pisos. El recuento de vidrio bajó de 153 a 151 porque el poste sustituyó el cristal perpendicular en X 28. La continuidad de la esquina mejoró aunque hubiera menos vidrio.

## Cambios medidos

Se reconstruyó la misma caja inclusiva X 10–34, Z 213–238 en las cuatro revisiones. Incluye el terreno y la cubierta completa. Las diferencias comparan cadenas de estado del schematic, incluidas orientaciones.

| Revisión | Altas | Retiradas | Sustituciones | Total | Vidrios al terminar |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.47 · referencia | — | — | — | — | 140 |
| 0.48 · marcos y paleta | 38 | 27 | 228 | 293 | 139 |
| 0.49 · cubierta y plantas | 104 | 69 | 196 | 369 | 153 |
| 0.50 · esquina | 7 | 0 | 27 | 34 | 151 |

Los 696 cambios acumulados tocaron 666 posiciones distintas. Al final, 662 posiciones diferían de 0.47 y había 53 bloques ocupados adicionales. En 0.48, 16 sustituciones solo cambiaron el orden de las propiedades. La comparación normalizada las distingue. No se deduce el impacto visual a partir de la cantidad de ediciones.

## Qué debe revisar el motor

1. **Intersecciones.** Consultar ambas jambas en todas las alturas del vidrio, el plano exterior y el interior. Mantener un apoyo continuo desde la base hasta la viga. En los pasos de entrada y trasera hay laterales abiertos a propósito. Se exceptúan de la prueba de jambas, no de la lectura del cristal.
2. **Ventanas.** La referencia de 0.50 contiene 39 grupos planos que cubren 151 bloques. En datos/ventanas.json cada fila indica orientación exterior, X, Y, Z, anchura y altura. La anchura avanza en X para norte/sur y en Z para este/oeste. Se verifica presencia de vidrio, despeje inmediato, dintel y antepecho. Las posiciones ausentes en revisiones antiguas indican diferencias respecto al diseño final, no necesariamente defectos.
3. **Balcón y jardín.** El ventanal inferior debe compartir el eje X 28 con el balcón. En 0.49 se eliminaron obstáculos frente al vidrio y se ordenaron dos series de repisas. Las hojas de azalea bajaron de 25 a 3 bloques entre 0.47 y 0.50. Los controles se limitan a los tramos definidos. Una enredadera intencional puede ser válida en otro lugar.
4. **Tejados.** La cumbrera de dos filas en Z 224–225 debe ser continua en Y 29. Revisar también las piezas que quedan por encima. En 0.49 se retiraron soportes de los extremos sin retirar cuatro losas en Y 31. El generador del visor descartaba componentes pequeños desconectados. Comprobar la matriz original antes de filtrar cualquier vista.
5. **Materiales.** La calcita pasó de 58 bloques a cero en 0.48. El vidrio verde pasó de 54 a cero. Se mantiene la terracota verde como acento. Estas decisiones pertenecen a la Parra. No se prohíben esos materiales en el casino, la iglesia ni otros edificios.

## Hallazgos pendientes en 0.50

- Dos pares de losas de roble oscuro aisladas en X 13 y 29, Y 31, Z 224 y 225. La comprobación indica una coordenada por componente. Retirar las losas o diseñar su unión a la cumbrera. No rellenar Y 30 de forma automática.
- Un tablón de abeto en (15,18,228) y dos de roble oscuro en (28,26,224) y (28,26,225) ocupan el bloque interior junto a tres cristales. Inspeccionar desde dentro antes de intervenir, por su proximidad a la chimenea y al tejado.

## Alcance y repetición

Las comprobaciones generales detectan piezas desconectadas, faroles colgantes sin apoyo, vidrio retirado y posibles obstáculos nuevos en un eje antes despejado. Los componentes que tocan el fondo o el perímetro lateral se consideran potencialmente conectados al exterior. La vecindad por caras no simula las colisiones parciales de escaleras y losas. Los avisos orientan la revisión y no son una puntuación estética.

El perfil de ventanas se puede ampliar para otras parcelas. La entrada, los postes, las repisas y la cumbrera tienen controles concretos para esta casa. Si el diseño cambia deliberadamente hay que revisar esas referencias. Las pruebas históricas conservan sus propias diferencias en pruebas/parra.json sobre la base de Parra sin editar de 0.45, idéntica a 0.47 en esta caja. Las simulaciones se hacen en memoria y las pruebas de escritura usan una copia temporal. No se cambia el mapa al ejecutar la auditoría.

Para la revisión manual, comparar cada esquina a altura del jugador y desde arriba, además de las cuatro fachadas frontales. En cada ángulo comprobar si el alero corta visualmente el vidrio, si los postigos tienen espacio y si la iluminación deja ver el apoyo. No se automatiza el juicio visual.
