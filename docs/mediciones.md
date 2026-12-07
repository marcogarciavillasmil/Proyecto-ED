# Mediciones de rendimiento

Cómo se midió el tiempo de cada operación, cómo repetir las mediciones y qué salió. Los datos completos están en `resultados/tiempos_final.csv` (entrega final) y `resultados/tiempos.csv` (Entrega 2).

## Herramientas

- **Lenguaje:** Java 17 o superior, sin bibliotecas externas. El cronómetro es `System.nanoTime()`.
- **Datos:** `analisis.GeneradorDatos` crea n estudiantes con ID distintos; cada uno practica de 1 a 3 de 40 deportes y le interesan 1 o 2 que no practica. Usa una semilla fija (2026 más n), así que cada corrida genera exactamente los mismos estudiantes. `PruebasGenerador` comprueba que eso se cumpla.
- **Medición:** `analisis.Analizador`.
- **Gráficas:** `resultados/graficar.py` (Python 3 con matplotlib) y `resultados/comparar_versiones.py` (solo la biblioteca estándar).
- **Equipo de las mediciones publicadas:** Intel Core i9-9880H (8 núcleos, 16 MB de caché L3), 16 GB de memoria, macOS 15.7.9 y Java 24.0.2, con un máximo de 8 GB para la JVM.

## Cómo se mide

1. Se generan los datos y se arman las estructuras **antes** de arrancar el cronómetro; solo se mide la operación.
2. **Calentamiento:** Java interpreta el código al principio y lo optimiza después de muchas ejecuciones, así que las primeras repeticiones de cada prueba se descartan.
3. Cada prueba se mide **5 veces** y se reporta la **mediana**, con el mínimo y el máximo. La mediana no se deja dañar por una pausa del recolector de basura o del sistema operativo.
4. Las operaciones muy cortas se repiten muchas veces dentro de una medición (por ejemplo, 100 000 búsquedas) y el tiempo se divide entre la cantidad.
5. Tamaños: n = 1 000, 10 000, 100 000 y 1 000 000. Las dos versiones del sistema reciben los mismos datos para cada n.
6. En cada medición se revisa que la respuesta sea correcta (que una búsqueda encuentre a alguien que sí está, que el peor caso de conexión no encuentre camino); si no, el analizador imprime un aviso.
7. **Exponente empírico:** la pendiente del tiempo contra n en escala logarítmica. Cerca de 0 es tiempo constante, cerca de 1 es lineal y un poco más de 1 es n log n.

## Repetir las mediciones

```bash
javac -encoding UTF-8 -d out $(find src test -name "*.java")
java -Xmx8g -cp out analisis.Analizador --salida=resultados/tiempos_final.csv
python3 resultados/graficar.py resultados/tiempos_final.csv
python3 resultados/comparar_versiones.py
```

Con un millón de estudiantes la corrida completa tarda unos 5 minutos. Opciones útiles: `--tamanos=10000,100000` para medir menos tamaños, `--vueltas=3` para menos repeticiones y `--sistema=final` o `--sistema=entrega2` para medir una sola versión.

## Qué guarda el archivo de resultados

El archivo empieza con líneas que comienzan con `#`: la fecha, la versión de Java, el equipo, las opciones usadas y los datos de cada tamaño (cuántos deportes y cuántas parejas estudiante-deporte salieron). Después viene una fila por operación y tamaño:

| Columna | Qué es |
|---|---|
| `estructura` | estructura o versión del sistema medida (`SistemaDeportes` es la Entrega 2, `SistemaDeportesFinal` la final) |
| `operacion` | operación medida |
| `n` | cantidad de estudiantes o de elementos |
| `d` | cantidad de deportes (vacío en las estructuras sueltas) |
| `ops_por_vuelta` | operaciones que se miden en cada repetición |
| `vueltas` | repeticiones medidas |
| `mediana_ns_por_op`, `minimo_ns_por_op`, `maximo_ns_por_op` | nanosegundos por operación |
| `teorica` | costo esperado, por ejemplo `O(log n)` |

Si ya existe un archivo con el mismo nombre, el analizador lo guarda con la fecha antes de escribir el nuevo; esos respaldos no se suben al repositorio (`.gitignore`).

## Resultados principales (n = 1 000 000)

| Operación | Entrega 2 | Final | Relación |
|---|---|---|---|
| Buscar por ID | 1,33 µs (AVL, O(log n)) | 111 ns (tabla hash, O(1)) | 12 veces más rápida |
| ¿Misma comunidad? | 92,9 ms (recorrido, O(n + m)) | 474 ns (conjuntos disjuntos, O(α(n))) | unas 196 000 veces más rápida |
| Conexión que no existe | 293 ms (recorrido, O(n + m)) | 91 ns (conjuntos disjuntos) | unas 3 200 000 veces más rápida |
| Comunidades | 1,77 s | 684 ms | 2,6 veces más rápida |
| Conexión al azar | 1,63 µs | 2,38 µs | parecidas: las dos se detienen en el primer contacto |
| Listar por ID | 39,9 ms (inorden del AVL, O(n)) | 1,10 s (heapsort, O(n log n)) | 27,6 veces más lenta |

La tabla de todos los tamaños sale con `comparar_versiones.py` en `resultados/tiempos_final_relacion.csv`.

## Lo que hay que tener en cuenta al leerlos

- **La caché del procesador.** Varias operaciones que deberían ser constantes suben con un millón de datos (buscar en la tabla hash pasa de 17 ns con 10 000 a 111 ns con 1 000 000). La cantidad de pasos no cambia; lo que cambia es que los datos ya no caben en los 16 MB de caché y cada acceso va a la memoria RAM, que es más lenta.
- **El listado por ID** es el costo de la tabla hash: no guarda orden, así que hay que ordenar con el montículo. Se aceptó porque buscar es mucho más frecuente que listar a todos.
- **¿Misma comunidad? en la Entrega 2** tiene mucha diferencia entre el mínimo y el máximo con un millón de estudiantes: cada repetición usa una pareja distinta y el recorrido se detiene cuando encuentra al segundo estudiante, que puede estar cerca o lejos.
- **Dificultades:** al principio las mediciones salían mucho más lentas por el calentamiento de la JVM, y se resolvió descartando repeticiones. En la prueba de eliminar se vuelve a registrar a los eliminados fuera del cronómetro, para que el sistema tenga el mismo tamaño en la siguiente repetición.
