import time
import tracemalloc
from src.core.dynamic_array import DynamicArray
from src.engine.loader import load_postal_csv
from src.engine.hash_index import PostalHashIndex
from src.engine.bst_index import PostalRangeBST
from src.engine.trie_index import NeighborhoodTrie
from src.engine.sorting import insertion_sort, merge_sort, heap_sort
from src.engine.lru_cache import PostalLRUCache


def _slice_records(records, n):
    subset = DynamicArray()
    limit = min(n, len(records))
    for i in range(limit):
        subset.append(records[i])
    return subset


# --- Consultas de fuerza bruta (escaneo lineal sobre DynamicArray) ---

def brute_force_exact_cp(records, target_cp):
    res = DynamicArray()
    for i in range(len(records)):
        if records[i].cp == target_cp:
            res.append(records[i])
    return res


def brute_force_range_cp(records, low_cp, high_cp):
    low = int(low_cp)
    high = int(high_cp)
    res = DynamicArray()
    for i in range(len(records)):
        digits = "".join(c for c in records[i].cp if c.isdigit())
        if digits:
            val = int(digits)
            if low <= val <= high:
                res.append(records[i])
    return res


def brute_force_prefix_asent(records, prefix, limit=50):
    norm_pref = " ".join(prefix.lower().strip().split())
    res = DynamicArray()
    for i in range(len(records)):
        name = " ".join(records[i].asentamiento.lower().strip().split())
        if name.startswith(norm_pref):
            res.append(records[i])
            if len(res) >= limit:
                break
    return res


def _measure_build_and_mem(build_fn):
    tracemalloc.start()
    t0 = time.perf_counter()
    obj = build_fn()
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return obj, elapsed_ms, peak_bytes / (1024 * 1024)


def _measure_query_us(fn, repeats=200):
    t0 = time.perf_counter()
    for _ in range(repeats):
        fn()
    return ((time.perf_counter() - t0) / repeats) * 1_000_000.0  # microsegundos


def run_benchmarks(filepath="data/CPdescarga.txt"):
    all_records = load_postal_csv(filepath)
    total_n = len(all_records)
    print(f"Dataset completo cargado: {total_n} registros\n")

    sizes = (1000, 10000, 50000, total_n)

    print("=== 1. CONSTRUCCIÓN DE ÍNDICES (Tiempo y Memoria Pico) ===")
    print(f"{'N':>8} | {'Hash (ms / MB)':>18} | {'BST (ms / MB)':>18} | {'Trie (ms / MB)':>18}")
    print("-" * 72)

    built_indexes = None
    for n in sizes:
        sub = _slice_records(all_records, n)

        def build_hash():
            idx = PostalHashIndex()
            for i in range(len(sub)):
                idx.insert(sub[i])
            return idx

        def build_bst():
            idx = PostalRangeBST()
            for i in range(len(sub)):
                idx.insert(sub[i])
            return idx

        def build_trie():
            idx = NeighborhoodTrie()
            for i in range(len(sub)):
                idx.insert(sub[i])
            return idx

        h_idx, h_ms, h_mb = _measure_build_and_mem(build_hash)
        b_idx, b_ms, b_mb = _measure_build_and_mem(build_bst)
        t_idx, t_ms, t_mb = _measure_build_and_mem(build_trie)

        print(
            f"{n:>8} | {h_ms:>7.1f}ms / {h_mb:>5.2f}MB | "
            f"{b_ms:>7.1f}ms / {b_mb:>5.2f}MB | "
            f"{t_ms:>7.1f}ms / {t_mb:>5.2f}MB"
        )
        if n == total_n:
            built_indexes = (h_idx, b_idx, t_idx)

    h_full, b_full, t_full = built_indexes

    print("\n=== 2. FUERZA BRUTA VS. ÍNDICES (Tiempo promedio por consulta en µs) ===")
    print(f"{'N':>8} | {'Consulta':<20} | {'Brute Force (µs)':>16} | {'Índice (µs)':>13} | {'Speedup':>9}")
    print("-" * 78)

    for n in sizes:
        sub = _slice_records(all_records, n)
        # Repeticiones ajustadas para que fuerza bruta en N grande no tarde demasiado
        reps = 50 if n <= 10000 else 10

        # Query 1: CP exacto (97000)
        bf_cp = _measure_query_us(lambda: brute_force_exact_cp(sub, "97000"), repeats=reps)
        ix_cp = _measure_query_us(lambda: h_full.get("97000"), repeats=500)
        print(f"{n:>8} | {'Exact CP (97000)':<20} | {bf_cp:>16.1f} | {ix_cp:>13.2f} | {bf_cp / max(ix_cp, 0.01):>8.1f}x")

        # Query 2: Rango 97000 - 97299
        bf_rng = _measure_query_us(lambda: brute_force_range_cp(sub, "97000", "97299"), repeats=reps)
        ix_rng = _measure_query_us(lambda: b_full.range_query("97000", "97299"), repeats=200)
        print(f"{n:>8} | {'Range 97000-97299':<20} | {bf_rng:>16.1f} | {ix_rng:>13.2f} | {bf_rng / max(ix_rng, 0.01):>8.1f}x")

        # Query 3: Prefijo colonia 'caucel'
        bf_pre = _measure_query_us(lambda: brute_force_prefix_asent(sub, "caucel", 50), repeats=reps)
        ix_pre = _measure_query_us(lambda: t_full.autocomplete("caucel", 50), repeats=500)
        print(f"{n:>8} | {'Prefix \"caucel\"':<20} | {bf_pre:>16.1f} | {ix_pre:>13.2f} | {bf_pre / max(ix_pre, 0.01):>8.1f}x")
        print("-" * 78)

    print("\n=== 3. ORDENAMIENTO (Merge Sort vs Heap Sort vs Insertion Sort) ===")
    for n in (1000, 10000, 50000):
        sub = _slice_records(all_records, n)

        t0 = time.perf_counter()
        merge_sort(sub)
        ms_time = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        heap_sort(sub)
        hs_time = (time.perf_counter() - t0) * 1000.0

        if n <= 10000:
            t0 = time.perf_counter()
            insertion_sort(sub)
            ins_str = f"{(time.perf_counter() - t0) * 1000.0:.1f} ms"
        else:
            ins_str = "Omitido (O(n^2))"

        print(f"N={n:>6} -> Merge: {ms_time:>7.1f} ms | Heap: {hs_time:>7.1f} ms | Insertion: {ins_str}")

    print("\n=== 4. BOOSTER: LRU CACHE (Capacidad = 4) ===")
    cache = PostalLRUCache(capacity=4)
    # Secuencia con consultas repetidas de CPs de Mérida y alrededores
    workload = (
        "97000", "97110", "97200", "97000", "97110",
        "97314", "97000", "97200", "97110", "97000",
        "97302", "97000", "97110", "97200", "97000"
    )

    def cached_lookup(cp):
        cached = cache.get(cp)
        if cached is not None:
            return cached
        res = h_full.get(cp)
        cache.put(cp, res)
        return res

    t0 = time.perf_counter()
    for cp in workload:
        cached_lookup(cp)
    total_us = (time.perf_counter() - t0) * 1_000_000.0

    print(f"Consultas totales : {len(workload)}")
    print(f"Hits / Misses     : {cache.hits} / {cache.misses}")
    print(f"Hit Rate          : {cache.hit_rate():.2f}%")
    print(f"Tiempo total lote : {total_us:.2f} µs")


if __name__ == "__main__":
    run_benchmarks() 