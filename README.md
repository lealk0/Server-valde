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
