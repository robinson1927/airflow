import time
import random

from pandas import array

                            # ------ Algoritmos de ordenamiento --------------#

## ----------------------------  Tim_Sort_O   ---------------------------------------#
"""El algoritmo TimSort no fue implementado manualmente debido a su complejidad, ya que es el algoritmo interno de Python.
 Se utilizó la función sorted() con una función de clave personalizada, garantizando eficiencia y estabilidad en el ordenamiento."""

def TimSort_O(array):
    inicio = time.perf_counter()

    resultado = sorted(array, key=key_func)

    fin = time.perf_counter()
    formated_time = format_time(inicio, fin)

    return resultado, "TimSort_O", formated_time

##----------------------------------- Comb_Sort_O ------------------------------------------------#

def Comb_Sort_O(array):
    
    inicio = time.perf_counter()

    n = len(array)
    gap = n
    swaps = True

    while gap > 1 or swaps:

        # Reducir gap
        if gap > 1:
            gap = int(gap / 1.3)
            if gap == 9 or gap == 10:
                gap = 11

        swaps = False
        i = 0

        # Comparaciones con criterio compuesto
        while i + gap < n:
            if key_func(array[i]) > key_func(array[i + gap]):
                array[i], array[i + gap] = array[i + gap], array[i]
                swaps = True
            i += 1

    fin = time.perf_counter()

    formated_time = format_time(inicio, fin)

    return array, "Comb_Sort_O", formated_time

## ---------------------------  selection_Sort_O   ----------------------------------------##

def selection_Sort_O(array):

    inicio = time.perf_counter()

    n = len(array)
    for i in range(n):
        min_idx = i

        for j in range(i + 1, n):
            if key_func(array[j]) < key_func(array[min_idx]):
                min_idx = j

        if i != min_idx:
            array[i], array[min_idx] = array[min_idx], array[i]

    fin = time.perf_counter()
    formated_time = format_time(inicio, fin)

    return array, "selection_Sort_O", formated_time

# ----------------------------  tree_Sort_O   ---------------------------------------#
""" NOTA: Tree Sort no es adecuado debido a la naturaleza parcialmente ordenada de los datos, 
    lo que genera árboles desbalanceados."""

class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def insert(node, value):
    if node is None:
        return Node(value)

    if key_func(value) <= key_func(node.value):
        node.left = insert(node.left, value)
    else:
        node.right = insert(node.right, value)

    return node


def traverse_in_order(node, result_array):
    if node is not None:
        traverse_in_order(node.left, result_array)
        result_array.append(node.value)
        traverse_in_order(node.right, result_array)


def tree_Sort_O(array):
    inicio = time.perf_counter()

    if not array:
        return [], "tree_Sort_O", "00:00:00.000"
    
    random.shuffle(array)  ## ---> Para intentar balancear el árbol desordena los datos, aunque no garantiza un buen balance.

    root = Node(array[0])

    for i in range(1, len(array)):
        insert(root, array[i])

    result = []
    traverse_in_order(root, result)

    fin = time.perf_counter()
    formated_time = format_time(inicio, fin)

    return result, "tree_Sort_O", formated_time

## ----------------------------  pigeonhole_Sort_O  ---------------------------------------##
## ----------------------- CUIDADO: Este algoritmo puede consumir mucha memoria = INEFICIENTE -------------------------##

def pigeonhole_Sort_O(array):
    inicio = time.perf_counter()

    if not array:
        return [], "pigeonhole_Sort_O", "00:00:00.000"

    from datetime import datetime

    elementos = []

    for item in array:
        fecha = item["date"]
        if isinstance(fecha, str):
            fecha = datetime.fromisoformat(fecha)

        timestamp = int(fecha.timestamp())

        close = item["close"] if item["close"] is not None else 0

        clave = timestamp * 1000000 + int(close * 1000)

        elementos.append((clave, item))

    claves = [e[0] for e in elementos]

    minimo = min(claves)
    maximo = max(claves)

    rango = maximo - minimo + 1

    casillas = [[] for _ in range(rango)]

    for clave, item in elementos:
        casillas[clave - minimo].append(item)

    resultado = []
    for bucket in casillas:
        for item in bucket:
            resultado.append(item)

    fin = time.perf_counter()
    formated_time = format_time(inicio, fin)

    return resultado, "pigeonhole_Sort_O", formated_time

## ------------------------------ bucket_Sort_O -------------------------------------##

def bucket_Sort_O(array):
    inicio = time.perf_counter()

    if len(array) < 2:
        return array, "bucket_Sort_O", "00:00:00.000"

    from datetime import datetime

    n = len(array)

    elementos = []
    for item in array:
        fecha = item["date"]
        if isinstance(fecha, str):
            fecha = datetime.fromisoformat(fecha)

        timestamp = fecha.timestamp()
        close = item["close"] if item["close"] is not None else 0

        clave = timestamp + close / 1000  # combinación suave
        elementos.append((clave, item))

    claves = [e[0] for e in elementos]

    min_val = min(claves)
    max_val = max(claves)

    buckets = [[] for _ in range(n)]

    for clave, item in elementos:
        if max_val == min_val:
            indice = 0
        else:
            normalizado = (clave - min_val) / (max_val - min_val)
            indice = int(normalizado * (n - 1))

        buckets[indice].append(item)

    resultado = []

    for bucket in buckets:
        if bucket:
            bucket.sort(key=key_func)  
            resultado.extend(bucket)

    fin = time.perf_counter()
    formated_time = format_time(inicio, fin)

    return resultado, "bucket_Sort_O", formated_time

# ------------------------------ quick_Sort_O -------------------------------------##

def quick_Sort_O(array):
    inicio = time.perf_counter()

    if len(array) <= 1:
        return array, "quick_Sort_O", "00:00:00.000"

    # Ejecutamos quicksort interno
    quicksort(array, 0, len(array) - 1)

    fin = time.perf_counter()
    formated_time = format_time(inicio, fin)

    return array, "quick_Sort_O", formated_time


def quicksort(arreglo, left, right):
    if left >= right:
        return

    pivot_index = partition_hoare(arreglo, left, right)

    quicksort(arreglo, left, pivot_index - 1)
    quicksort(arreglo, pivot_index, right)


def partition_hoare(arreglo, left, right):
    pivot = arreglo[(left + right) // 2]
    pivot_key = key_func(pivot)

    i = left
    j = right

    while i <= j:

        while key_func(arreglo[i]) < pivot_key:
            i += 1

        while key_func(arreglo[j]) > pivot_key:
            j -= 1

        if i <= j:
            arreglo[i], arreglo[j] = arreglo[j], arreglo[i]
            i += 1
            j -= 1

    return i


## ---------------------------- heap_Sort_O ---------------------------------------#

def max_heapify(arr, n, i):
    max_idx = i
    left = 2 * i + 1
    right = 2 * i + 2
    if left < n and key_func(arr[left]) > key_func(arr[max_idx]):
        max_idx = left

    if right < n and key_func(arr[right]) > key_func(arr[max_idx]):
        max_idx = right

    if max_idx != i:
        arr[i], arr[max_idx] = arr[max_idx], arr[i]
        max_heapify(arr, n, max_idx)


def heap_Sort_O(array):
    inicio = time.perf_counter()

    n = len(array)

    for i in range(n // 2 - 1, -1, -1):
        max_heapify(array, n, i)

    for i in range(n - 1, 0, -1):
        array[i], array[0] = array[0], array[i]
        max_heapify(array, i, 0)

    fin = time.perf_counter()
    formated_time = format_time(inicio, fin)

    return array, "heap_Sort_O", formated_time


    
## ---------------------  bitonic_Sort_O  --------------------------------#
"""Bitonic Sort requiere que el tamaño del conjunto de datos sea una potencia de 2, por
   lo que se implementó un mecanismo de relleno para adaptar el algoritmo a datos reales."""

def bitonic_Sort_O(array):
    
    inicio = time.perf_counter()

    if len(array) <= 1:
        return array, "bitonic_Sort_O", "00:00:00.000"

    n = len(array)
    next_pow2 = 1
    while next_pow2 < n:
        next_pow2 *= 2

    # Relleno con valores grandes (para que queden al final)
    dummy = {
        "date": "9999-12-31 00:00:00",
        "close": float('inf')
    }

    padded = array.copy()
    padded.extend([dummy] * (next_pow2 - n))

    resultado = bitonic_sort(True, padded)

    resultado = resultado[:n]

    fin = time.perf_counter()
    formated_time = format_time(inicio, fin)

    return resultado, "bitonic_Sort_O", formated_time


def bitonic_sort(ascendente, arreglo):
    if len(arreglo) <= 1:
        return arreglo

    mitad = len(arreglo) // 2

    primera = bitonic_sort(True, arreglo[:mitad])
    segunda = bitonic_sort(False, arreglo[mitad:])

    return bitonic_merge(ascendente, primera + segunda)

def bitonic_merge(ascendente, arreglo):
    if len(arreglo) == 1:
        return arreglo

    bitonic_compare(ascendente, arreglo)

    mitad = len(arreglo) // 2

    primera = bitonic_merge(ascendente, arreglo[:mitad])
    segunda = bitonic_merge(ascendente, arreglo[mitad:])

    return primera + segunda

def bitonic_compare(ascendente, arreglo):
    distancia = len(arreglo) // 2

    for i in range(distancia):
        if (key_func(arreglo[i]) > key_func(arreglo[i + distancia])) == ascendente:
            arreglo[i], arreglo[i + distancia] = arreglo[i + distancia], arreglo[i]

## ---------------------  gnome_Sort_O  --------------------------------#
"""El algoritmo Gnome Sort presenta un comportamiento similar a Insertion Sort, con complejidad cuadrática, siendo 
   adecuado únicamente para conjuntos de datos pequeños."""

def gnome_Sort_O(array):
    inicio = time.perf_counter()

    n = len(array)
    i = 1

    while i < n:
        # ✅ comparación adaptada
        if i == 0 or key_func(array[i - 1]) <= key_func(array[i]):
            i += 1
        else:
            array[i], array[i - 1] = array[i - 1], array[i]
            i -= 1

    fin = time.perf_counter()
    formated_time = format_time(inicio, fin)

    return array, "gnome_Sort_O", formated_time


## ---------------------  binary_Insertion_Sort_O  --------------------------------#
"""Binary Insertion Sort optimiza la fase de búsqueda mediante un enfoque logarítmico, aunque mantiene complejidad 
   cuadrática debido al costo de desplazamiento de elementos."""

def binary_Insertion_Sort_O(array):

    inicio = time.perf_counter()

    n = len(array)

    for i in range(1, n):
        v = array[i]
        v_key = key_func(v)

        lo = 0
        hi = i

        while lo < hi:
            mid = lo + (hi - lo) // 2

            if v_key < key_func(array[mid]):
                hi = mid
            else:
                lo = mid + 1

        for j in range(i, lo, -1):
            array[j] = array[j - 1]

        array[lo] = v

    fin = time.perf_counter()
    formated_time = format_time(inicio, fin)

    return array, "binary_Insertion_Sort_O", formated_time


## ---------------------  radix_Sort_O  --------------------------------#
"""Se adaptó Radix Sort mediante la transformación de estructuras complejas en claves numéricas, permitiendo aplicar 
   un algoritmo no comparativo a datos financieros."""

def get_digit(num, place):
    return (num // (10 ** (place - 1))) % 10

def radix_Sort_O(array):
    inicio = time.perf_counter()

    if not array:
        return [], "radix_Sort_O", "00:00:00.000"

    from datetime import datetime

    elementos = []

    for item in array:
        fecha = item["date"]
        if isinstance(fecha, str):
            fecha = datetime.fromisoformat(fecha)

        timestamp = int(fecha.timestamp())

        close = item["close"] if item["close"] is not None else 0

        clave = timestamp * 1000000 + int(close * 1000)

        elementos.append((clave, item))

    claves = [e[0] for e in elementos]

    max_num = max(claves)
    max_digitos = len(str(max_num))

    for i in range(max_digitos):
        cubetas = [[] for _ in range(10)]

        for clave, item in elementos:
            digito = (clave // (10 ** i)) % 10
            cubetas[digito].append((clave, item))

        elementos = []
        for cubeta in cubetas:
            elementos.extend(cubeta)

    resultado = [item for _, item in elementos]

    fin = time.perf_counter()
    formated_time = format_time(inicio, fin)

    return resultado, "radix_Sort_O", formated_time


## -------------- Funciones auxiliares -------------------#

def key_func(x):
    from datetime import datetime

    fecha = x["date"]
    if isinstance(fecha, str):
        fecha = datetime.fromisoformat(fecha)

    close = x["close"] if x["close"] is not None else float('inf')

    return (fecha, close)


def format_time(inicio,fin):

    execution_time = fin - inicio
    horas = int(execution_time // 3600)
    minutos = int((execution_time % 3600) // 60)
    segundos = execution_time % 60

    formated_time = f"{horas:02d}:{minutos:02d}:{segundos:06.3f}"

    return formated_time


def list_alg():
    return [
         "TimSort_O",
         "Comb_Sort_O",
         "selection_Sort_O",
         "tree_Sort_O",
        # "pigeonhole_Sort_O",
         "bucket_Sort_O",
         "quick_Sort_O",
         "heap_Sort_O",
         "bitonic_Sort_O",
         "gnome_Sort_O",
         "binary_Insertion_Sort_O",
         "radix_Sort_O"
    ]

