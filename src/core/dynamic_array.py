class DynamicArray:
    """Arreglo dinámico con capacidad que se duplica al llenarse.

    Usa una lista de Python SOLO como bloque de memoria de tamaño fijo
    (equivalente a un arreglo de C); nunca llama a append/insert/sort.
    """

    def __init__(self, capacity=8):
        self._capacity = max(1, capacity)
        self._data = [None] * self._capacity
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    def capacity(self):
        return self._capacity

    def _check_index(self, i):
        if not 0 <= i < self._size:
            raise IndexError(f"Índice {i} fuera de rango (tamaño {self._size})")

    def __getitem__(self, i):
        if i < 0:
            i += self._size
        self._check_index(i)
        return self._data[i]

    def __setitem__(self, i, value):
        if i < 0:
            i += self._size
        self._check_index(i)
        self._data[i] = value

    def __iter__(self):
        for i in range(self._size):
            yield self._data[i]

    def _resize(self, new_capacity):
        new_data = [None] * new_capacity
        for i in range(self._size):
            new_data[i] = self._data[i]
        self._data = new_data
        self._capacity = new_capacity

    def append(self, value):
        """O(1) amortizado."""
        if self._size == self._capacity:
            self._resize(self._capacity * 2)
        self._data[self._size] = value
        self._size += 1

    def insert(self, index, value):
        """O(n): desplaza elementos a la derecha."""
        if not 0 <= index <= self._size:
            raise IndexError("Índice fuera de rango")
        if self._size == self._capacity:
            self._resize(self._capacity * 2)
        for i in range(self._size, index, -1):
            self._data[i] = self._data[i - 1]
        self._data[index] = value
        self._size += 1

    def pop(self, index=None):
        """Quita y regresa el elemento (por defecto el último)."""
        if self._size == 0:
            raise IndexError("pop de arreglo vacío")
        if index is None:
            index = self._size - 1
        if index < 0:
            index += self._size
        self._check_index(index)
        value = self._data[index]
        for i in range(index, self._size - 1):
            self._data[i] = self._data[i + 1]
        self._size -= 1
        self._data[self._size] = None
        if self._capacity > 8 and self._size <= self._capacity // 4:
            self._resize(self._capacity // 2)
        return value

    def swap(self, i, j):
        if i < 0:
            i += self._size
        if j < 0:
            j += self._size
        self._check_index(i)
        self._check_index(j)
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def __repr__(self):
        return "DynamicArray([" + ", ".join(repr(x) for x in self) + "])"