# Valdeluz

Aldea para Minecraft Java 1.20.1. La versión actual está en `mapas/Valdeluz45.schem`. El archivo contiene el pueblo completo con aire. Haz una copia de tu mundo antes de pegarlo.

## Consulta rápida

Busca el edificio por nombre en `datos/indice.json`. Allí se guardan sus límites X mínimo, X máximo, Z mínimo y Z máximo, altura máxima, vidrio y materiales. Las parcelas pueden incluir árboles o partes de edificios vecinos. El CSV de alturas usa filas Z y columnas X, con la cota del bloque superior ocupado, incluidas copas y cubiertas. Las coordenadas son locales desde cero.

## Motor

Usa Python 3.10 o superior desde la raíz.

```sh
python -m pip install -r requirements.txt
python motor/indice.py "Casino"
python motor/verificar.py
```

Si cambia el mapa se vuelve a leer y se reutilizan fichas con la misma geometría y paleta. Si no cambia, se consulta el índice guardado. La verificación reconstruye 0.42 a 0.45 desde la base 0.41 en una carpeta temporal y compara bloques y paleta. También simula recorridos desde la puerta oeste. No sustituye una prueba dentro de Minecraft.

El repositorio incluye el motor de edición y análisis. Los renderizados, el Taller y los paquetes externos de assets quedan fuera para mantenerlo ligero.

## Trabajo por parcela

Para consultar una zona usa `python motor/local.py ver "Casino"`. Los sectores de 16 × 16 están preparados en `datos/sectores45.npz`. Solo se descomprimen los sectores que tocan la parcela. Para acceder a la matriz desde Python usa `local.parcela(nombre)` desde motor. Devuelve bloques en orden Y, Z, X y la paleta.

Para cambiar bloques usa `python motor/local.py editar "Casino" cambios.json`. El archivo de entrada es una lista de filas como `[[159,13,201,"minecraft:orange_stained_glass"]]`. Usa coordenadas X, Y, Z del schematic completo y estados válidos de Java 1.20.1. El programa revisa los límites y el formato básico, sin validar el catálogo de Minecraft. Solo admite bloques simples sin datos NBT adicionales.

Guarda los cambios compartidos entre parcelas en `datos/cambios45.json`. Para deshacer una edición, vuelve a aplicar el bloque original. El índice y las alturas originales describen la base 0.45. La consulta local incorpora las ediciones pendientes. Las parcelas solapadas pueden incluir partes de edificios cercanos.

Solo cuando necesites el pueblo completo ejecuta `python motor/local.py exportar Valdeluz-editado.schem`. Requiere un destino nuevo. Conserva la base 0.45 intacta. Para comprobar el motor ejecuta `python motor/test_local.py`. La prueba usa archivos temporales.

## Revisión arquitectónica

- `python motor/local.py revisar Parra` muestra las incidencias actuales en coordenadas XYZ del schematic.
- `python motor/local.py simular Parra cambios.json` calcula las nuevas alertas sin guardar los cambios.
- `python motor/local.py editar Parra cambios.json` comprueba la edición antes de guardarla y muestra avisos sin impedir rediseños deliberados.
- `python motor/test_arquitectura.py` reproduce las revisiones 0.47 a 0.50 en memoria y comprueba los casos de regresión.

Consulta el [análisis de la Casa de la Parra](motor/Parra.md) para distinguir las reglas generales de las que dependen de esta casa.

### Centrado de ventanas

Al revisar, simular o editar, el motor mide por separado los dos márgenes de cada hueco entre postes verticales de madera. Una ventana puede estar alineada con la del piso inferior y seguir desplazada en su propio tramo. La simetría global tampoco garantiza que cada tramo esté centrado.

Usa `python motor/local.py centrar Mirador` para consultar las coordenadas iniciales del tramo, los márgenes y las opciones sin escribir bloques. La terna indica margen, vidrio y margen. Para un tramo de tres bloques con dos de vidrio se puede elegir 1 + 1 + 1 o ampliar a 1 + 2 + 1. En Python, `centrado.distribuir(ancho, vidrio)` rechaza márgenes fraccionarios.

La detección automática busca vidrio contiguo entre postes, con ambos ejes del muro. Los postigos sirven para orientar la comprobación de repisas y salientes a dos bloques. Arcos, ventanas dobles y asimetrías intencionales necesitan revisión visual. El motor avisa sin reconstruir la fachada.

Ejecuta `python motor/test_centrado.py` para reproducir las revisiones 0.52 y 0.53 desde la base 0.45. Las pruebas usan copias en memoria y conservan los dos avisos del ático.

### Identidad del Guardabosques 0.54

La ficha `datos/guardabosques.json` y el módulo `motor/guardabosques.py` se aplican exclusivamente a esta parcela. La base del pueblo permanece en 0.45. El archivo de cambios incluye la casa 0.54.

- `python motor/local.py guardabosques` resume los materiales por elemento y muestra las diferencias en coordenadas del pueblo. Las sustituciones sugeridas requieren revisión.
- `python motor/local.py revisar Guardabosques` combina identidad y geometría. Las simulaciones y ediciones muestran avisos nuevos.
- `python motor/local.py centrar Guardabosques` propone márgenes y dimensiones. No cambia la parcela.
- `python motor/test_identidad.py` prueba la referencia 0.53, la versión anterior y alteraciones puntuales en memoria.

La ficha fija la posición de los paños. El motor compara los dos niveles de cada ventana, normaliza la orientación respecto a la pared y señala variantes cuando más de la mitad de su grupo coincide. Comprueba además materiales y estados contra la referencia, incluso si se sustituyen todos los postigos a la vez. La piedra inferior de la torre, el alero sobre el porche y la buhardilla tienen reglas propias. Los dos vidrios del ático se examinan como pareja y siguen generando avisos geométricos individuales.

Los controles se limitan a los elementos registrados, con excepciones para las intersecciones de cubiertas. Al redimensionar el edificio hay que actualizar la ficha y las posiciones de las piezas estructurales. Las propuestas son orientativas y no desplazan paredes automáticamente.

La 0.54 comprueba también la unión del tejado pequeño con la pared frontal, la continuidad del dintel, los dos faldones y el límite interior. La prueba de identidad reproduce el fallo de la 0.53 y aplica el cambio en memoria antes de ensayar nuevas alteraciones.
