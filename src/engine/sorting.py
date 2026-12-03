from src.core.dynamic_array import DynamicArray


def sort_key_muni_asent(rec):
    return (
        rec.estado.lower(),
        rec.municipio.lower(),
        rec.asentamiento.lower(),
        rec.cp,
    )


def _less_than(a, b, key_fn):
    return key_fn(a) < key_fn(b)


def insertion_sort(arr, key_fn=sort_key_muni_asent):
    """Ordenamiento cuadrático O(n^2) sobre una copia en DynamicArray."""
    out = DynamicArray()
    for i in range(len(arr)):
        out.append(arr[i])

    for i in range(1, len(out)):
        key_item = out[i]
        j = i - 1
        while j >= 0 and _less_than(key_item, out[j], key_fn):
            out[j + 1] = out[j]
            j -= 1
        out[j + 1] = key_item
    return out


def merge_sort(arr, key_fn=sort_key_muni_asent):
    """Ordenamiento divide y vencerás O(n log n), estable para múltiples claves."""
    n = len(arr)
    if n <= 1:
        copy = DynamicArray()
        for i in range(n):
            copy.append(arr[i])
        return copy

    mid = n // 2
    left_src = DynamicArray()
    right_src = DynamicArray()
    for i in range(mid):
        left_src.append(arr[i])
    for i in range(mid, n):
        right_src.append(arr[i])

    left = merge_sort(left_src, key_fn)
    right = merge_sort(right_src, key_fn)
    return _merge(left, right, key_fn)


def _merge(left, right, key_fn):
    merged = DynamicArray()
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if key_fn(left[i]) <= key_fn(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    while i < len(left):
        merged.append(left[i])
        i += 1
    while j < len(right):
        merged.append(right[j])
        j += 1
    return merged


class _MinHeapItem:
    def __init__(self, count, label):
        self.count = count
        self.label = label


class _CustomMinHeap:
    def __init__(self):
        self.data = DynamicArray()

    def __len__(self):
        return len(self.data)

    def peek(self):
        return self.data[0] if len(self.data) > 0 else None

    def push(self, item):
        self.data.append(item)
        self._sift_up(len(self.data) - 1)

    def pop(self):
        if len(self.data) == 0:
            return None
        top = self.data[0]
        last = self.data[len(self.data) - 1]
        self.data.pop()
        if len(self.data) > 0:
            self.data[0] = last
            self._sift_down(0)
        return top

    def _sift_up(self, idx):
        while idx > 0:
            parent = (idx - 1) // 2
            if self.data[idx].count < self.data[parent].count:
                self.data[idx], self.data[parent] = self.data[parent], self.data[idx]
                idx = parent
            else:
                break

    def _sift_down(self, idx):
        n = len(self.data)
        while True:
            smallest = idx
            left = 2 * idx + 1
            right = 2 * idx + 2
            if left < n and self.data[left].count < self.data[smallest].count:
                smallest = left
            if right < n and self.data[right].count < self.data[smallest].count:
                smallest = right
            if smallest != idx:
                self.data[idx], self.data[smallest] = self.data[smallest], self.data[idx]
                idx = smallest
            else:
                break


def heap_sort(arr, key_fn=sort_key_muni_asent):
    """Heap Sort usando un min-heap propio."""
    heap = _CustomMinHeap()
    for i in range(len(arr)):
        rec = arr[i]
        heap.push(_MinHeapItem(key_fn(rec), rec))

    sorted_arr = DynamicArray()
    while len(heap) > 0:
        sorted_arr.append(heap.pop().label)
    return sorted_arr


def top_k_municipalities(records, k=10):
    """Top-K municipios con más registros usando un min-heap de tamaño K."""
    if k is None or k <= 0:
        return DynamicArray()

    # Conteo en arreglo ordenado o estructura simple sin dict
    sorted_by_muni = merge_sort(records, key_fn=lambda r: f"{r.estado}|{r.municipio}")
    heap = _CustomMinHeap()

    i = 0
    n = len(sorted_by_muni)
    while i < n:
        key = f"{sorted_by_muni[i].estado} - {sorted_by_muni[i].municipio}"
        count = 0
        while i < n and f"{sorted_by_muni[i].estado} - {sorted_by_muni[i].municipio}" == key:
            count += 1
            i += 1

        if len(heap) < k:
            heap.push(_MinHeapItem(count, key))
        elif count > heap.peek().count:
            heap.pop()
            heap.push(_MinHeapItem(count, key))

    result = DynamicArray()
    while len(heap) > 0:
        result.append(heap.pop())
    return result