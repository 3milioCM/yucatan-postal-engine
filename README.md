# Yucatán Postal Engine

Motor de búsqueda y análisis del catálogo de códigos postales de Correos de México (~159,591 registros) construido con estructuras de datos propias sin depender de colecciones nativas dentro de las estructuras internas del motor.

## Arquitectura del proyecto

* **`src/core/`**: estructuras base propias (`DynamicArray`, `LinkedList`, `Stack`, `Queue`, `Heap`).
* **`src/engine/`**:
  * `loader.py`: carga el archivo de Correos de México (`CPdescarga.txt` o CSV) y normaliza cada fila en `PostalRecord`.
  * `hash_index.py`: tabla hash con resolución de colisiones para búsqueda exacta por código postal.
  * `bst_index.py`: árbol binario de búsqueda para consultas por rango (por ejemplo, `97000` a `97299`) con recorrido iterativo mediante `Stack` para evitar `RecursionError` en entradas ordenadas.
  * `trie_index.py`: Trie para autocompletado de asentamientos/colonias por prefijo.
  * `sorting.py`: algoritmos de ordenamiento (`insertion_sort` cuadrático, `merge_sort` divide y vencerás y `heap_sort` basado en heap), ordenamiento por múltiples claves y consulta `top_k_municipalities`.
  * `graph.py`: grafo de municipios con BFS (`bfs_within_hops`) y camino más corto (`shortest_path`).
  * `history.py`: historial de consultas con `Queue` (pendientes) y `Stack` (`undo` / `redo`).
  * `lru_cache.py`: booster de caché LRU con tabla hash propia y lista doblemente enlazada propia.
* **`src/benchmarks/bench.py`**: medición de tiempo (`time.perf_counter()`) y memoria pico (`tracemalloc`) en `n = 1,000`, `10,000`, `50,000` y el dataset completo.
* **`tests/`**: pruebas unitarias con `unittest`.

## Justificación del grafo de municipios

En `MunicipalityGraph`, cada vértice representa un municipio (identificado con su estado) y las aristas conectan municipios del mismo estado que comparten los primeros tres dígitos de código postal (`estado|prefijo3`), representando corredores postales o zonas de reparto compartidas. El peso de la arista modela el costo de tránsito entre nodos conectados, permitiendo explorar alcance por saltos con BFS y rutas mínimas con `shortest_path`.

## Instrucciones de ejecución

Desde la raíz del proyecto (`yucatan-postal-engine`) en PowerShell:

```powershell
# 1. Ejecutar pruebas unitarias
python -m unittest discover -s tests -v

# 2. Ejecutar flujo principal
python .\main.py

# 3. Ejecutar benchmarks
python -m src.benchmarks.bench