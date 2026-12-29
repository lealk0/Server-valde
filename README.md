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
