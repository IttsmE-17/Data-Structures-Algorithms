#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ЛР 3. Простые сортировки и QuickSort с рандомизацией — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-03 и правилами использования генеративного ИИ
(docs/ai-verification.md).

Запуск: python lab03-simple-sorts-quicksort-starter.py --variant N
"""
from __future__ import annotations

import argparse
import random
import statistics
import time
import matplotlib.pyplot as plt
import math

# ---------------------------------------------------------------------------
# 1. Простые сортировки со счётчиками (сортируют КОПИЮ входа, вход не меняют)
#    Каждая функция возвращает кортеж: (отсортированный список,
#    число сравнений ключей, число обменов/перемещений элементов).
# ---------------------------------------------------------------------------

def keyOf(x):
    if isinstance(x, tuple):
        return x[0]
    return x

def bubble_sort(a: list) -> tuple[list, int, int]:
    """Сортировка пузырьком. Ожидаемая сложность: O(n)/O(n^2) (обосновать в отчёте).

    Подсказка: досрочный выход, если за проход не было ни одного обмена, —
    именно он даёт лучший случай на упорядоченном входе.
    """
    arr = a.copy()
    comp = 0
    mov = 0

    for end in range(len(arr) - 1, 0, -1):
        swap = False
        for i in range(end):
            comp += 1
            if keyOf(arr[i]) > keyOf(arr[i + 1]):
                arr[i], arr[i + 1] = arr[i + 1], arr[i]
                mov += 1
                swap = True
        if not swap:
            break

    return arr, comp, mov



def insertion_sort(a: list) -> tuple[list, int, int]:
    """Сортировка вставками. Ожидаемая сложность: O(n)/O(n^2) (лучший/худший случаи)."""
    arr = a.copy()
    comp = 0
    mov = 0

    for i in range(1, len(arr)):
        current = arr[i]
        j = i - 1
        while j >= 0:
            comp += 1
            if keyOf(arr[j]) > keyOf(current):
                arr[j + 1] = arr[j]
                mov += 1
                j -= 1
            else:
                break
        arr[j + 1] = current
        mov += 1

    return arr, comp, mov 


def selection_sort(a: list) -> tuple[list, int, int]:
    """Сортировка выбором. Ожидаемая сложность: O(n^2) (почему не зависит от входа?)."""
    arr = a.copy()
    comp = 0
    mov = 0

    for i in range(len(arr) - 1):
        mn = i
        for j in range(i + 1, len(arr)):
            comp += 1
            if keyOf(arr[j]) < keyOf(arr[mn]):
                mn = j
        if mn != i:
            arr[i], arr[mn] = arr[mn], arr[i]
            mov += 1

    return arr, comp, mov


# ---------------------------------------------------------------------------
# 2. QuickSort с рандомизированным опорным элементом
# ---------------------------------------------------------------------------


def quick_sort(a: list, rng: random.Random | None = None) -> list:
    """QuickSort с выбором опорного через rng.randrange. Возвращает новый список.

    Ожидаемая сложность: в среднем O(n log n), в худшем случае O(n^2) (обосновать
    в отчёте, объяснить роль рандомизации). rng передаётся снаружи, чтобы
    запуск был воспроизводим по seed варианта.
    """
    if rng is None:
        rng = random.Random()

    arr = list(a)

    def part(lo: int, hi: int) -> int:
        pivot_idx = rng.randrange(lo, hi + 1)
        arr[pivot_idx], arr[hi] = arr[hi], arr[pivot_idx]
        pivot = arr[hi]
        store = lo

        for j in range(lo, hi):
            if keyOf(arr[j]) <= keyOf(pivot):
                arr[store], arr[j] = arr[j], arr[store]
                store += 1

        arr[store], arr[hi] = arr[hi], arr[store]
        return store

    def sort(lo: int, hi: int) -> None:
        while lo < hi:
            pivot_idx = part(lo, hi)
            if pivot_idx - lo < hi - pivot_idx:
                sort(lo, pivot_idx - 1)
                lo = pivot_idx + 1
            else:
                sort(pivot_idx + 1, hi)
                hi = pivot_idx - 1

    sort(0, len(arr) - 1)
    return arr

    # TODO: опорный элемент — a[rng.randrange(lo, hi)], не первый и не последний.



# ---------------------------------------------------------------------------
# 3. Демонстрация стабильности на парах (ключ, метка)
# ---------------------------------------------------------------------------


def stability_demo() -> None:
    """Показать, какие из четырёх сортировок стабильны.

    План: взять массив пар (ключ, метка) с повторяющимися ключами, например
    [(2, "a"), (1, "b"), (2, "c"), (1, "d")], отсортировать каждой сортировкой
    по ключу (сравнение только по p[0]!) и напечатать порядок меток при равных
    ключах. Вывод о стабильности каждой сортировки включить в отчёт.
    """
    data = [
        (2, "a"),
        (1, "b"),
        (2, "c"),
        (1, "d"),
    ]

    results = {
        "bubble_sort": bubble_sort(data)[0],
        "insertion_sort": insertion_sort(data)[0],
        "selection_sort": selection_sort(data)[0],
        "quick_sort": quick_sort(data, random.Random(0)),
    }

    for name, result in results.items():
        labels = {
            key: [label for k, label in result if k == key]
            for key in sorted({k for k, _ in data})
        }
        print(f"{name}: {result}; метки по ключам: {labels}")    


# ---------------------------------------------------------------------------
# 4. Классы входов (данные по варианту, детерминированно по seed)
# ---------------------------------------------------------------------------


def make_inputs(n: int, seed: int) -> dict[str, list[int]]:
    """Три класса входов размера n: упорядоченный, случайный, обратный."""
    rng = random.Random(seed + n)  # свой поток для каждого размера
    data = [rng.randint(-1_000_000, 1_000_000) for _ in range(n)]
    return {
        "упорядоченный": sorted(data),
        "случайный": data,
        "обратный": sorted(data, reverse=True),
    }


# ---------------------------------------------------------------------------
# 5. Верификация (шаги 1–3 методики docs/ai-verification.md)
# ---------------------------------------------------------------------------

ALGORITHMS = {
    "bubble_sort": lambda a: bubble_sort(a)[0],
    "insertion_sort": lambda a: insertion_sort(a)[0],
    "selection_sort": lambda a: selection_sort(a)[0],
    "quick_sort": lambda a: quick_sort(a, random.Random(0)),
}


def is_sorted(a: list) -> bool:
    """Инвариант 1: неубывающий порядок элементов."""
    return all(a[i] <= a[i + 1] for i in range(len(a) - 1))


def self_check() -> None:
    """Граничные случаи, инварианты сортировки и сверка с эталоном sorted()."""
    boundary = [
        [],                    # пустой массив
        [7],                   # один элемент
        [5, 5, 5, 5],          # все элементы равны
        [1, 2, 3, 4, 5],       # уже отсортирован
        [5, 4, 3, 2, 1],       # обратный порядок
    ]
    for name, fn in ALGORITHMS.items():
        for a in boundary:
            res = fn(list(a))
            assert is_sorted(res), f"{name}: нарушен порядок на {a}"
            assert sorted(res) == sorted(a), f"{name}: не перестановка входа {a}"

    # Сверка с эталоном из стандартной библиотеки на сотнях случайных входов.
    rng = random.Random(0)
    for _ in range(300):
        a = [rng.randint(-100, 100) for _ in range(rng.randint(0, 80))]
        expected = sorted(a)
        for name, fn in ALGORITHMS.items():
            assert fn(list(a)) == expected, f"{name}: расходится с sorted() на {a}"

    # Счётчики: у сортировки выбором ровно n*(n-1)/2 сравнений на любом входе.
    _, comparisons, _ = selection_sort([3, 1, 2, 5, 4])
    assert comparisons == 10, "selection_sort: неверный счётчик сравнений"
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 6. Бенчмарк (методика — docs/reproducibility.md)
# ---------------------------------------------------------------------------

SIZES_QUADRATIC = [500, 1_000, 2_000, 4_000, 8_000]     # для простых сортировок
SIZES_QUICK = [1_000, 3_000, 10_000, 30_000, 100_000]   # для QuickSort
REPEATS = 5


def bench(fn, data: list) -> float:
    """Медиана времени выполнения fn(копия data) по REPEATS запускам, с прогревом."""
    fn(list(data))  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        arg = list(data)  # свежая копия: сортировка не должна получать свой результат
        t0 = time.perf_counter()
        fn(arg)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def run_benchmarks(seed: int) -> None:
    """Замеры всех алгоритмов на трёх классах входов; результат — таблица в stdout."""
    plans = [
        ("bubble_sort", ALGORITHMS["bubble_sort"], SIZES_QUADRATIC),
        ("insertion_sort", ALGORITHMS["insertion_sort"], SIZES_QUADRATIC),
        ("selection_sort", ALGORITHMS["selection_sort"], SIZES_QUADRATIC),
        ("quick_sort", lambda a: quick_sort(a, random.Random(seed)), SIZES_QUICK),
    ]

    counter_functions = {
        "bubble_sort": bubble_sort,
        "insertion_sort": insertion_sort,
        "selection_sort": selection_sort,
    }

    results = {name: {} for name, _, _ in plans}

    for name, fn, sizes in plans:
        print(f"\n{name}:")
        for n in sizes:
            inputs = make_inputs(n, seed)
            for cls, data in inputs.items():
                elapsed = bench(fn, data)
                results[name].setdefault(cls, []).append(
                    (n, elapsed)
                )

                # Число сравнений и перемещений.
                if name in counter_functions:
                    _, comparisons, moves = counter_functions[name](data)
                    print(
                        f"  n={n:>7}  вход={cls:<13} "
                        f"t={elapsed:.6f} с  "
                        f"comparisons={comparisons}  moves={moves}"
                    )
                else:
                    print(
                        f"  n={n:>7}  вход={cls:<13} "
                        f"t={elapsed:.6f} с"
                    )

    # График по классам данных
    input_classes = ["упорядоченный", "случайный", "обратный"]

    for index, cls in enumerate(input_classes, start=1):
        plt.figure(figsize=(10, 6))

        # Реальное измеренное время каждой сортировки
        for name, _, _ in plans:
            points = results[name][cls]
            ns = [point[0] for point in points]
            times = [point[1] for point in points]

            plt.loglog(ns, times, marker="o", label=name)

        # O(n^2) по selection_sort.
        quadratic_points = results["selection_sort"][cls]
        n0, t0 = quadratic_points[0]

        quadratic_times = [
            t0 * (n / n0) ** 2
            for n in SIZES_QUADRATIC
        ]

        plt.loglog(
            SIZES_QUADRATIC,
            quadratic_times,
            "--",
            label="ориентир O(n^2)",
        )

        # O(n log n) по quick_sort.
        quick_points = results["quick_sort"][cls]
        n0, t0 = quick_points[0]

        quick_times = [
            t0 * (n * math.log2(n)) / (n0 * math.log2(n0))
            for n in SIZES_QUICK
        ]

        plt.loglog(
            SIZES_QUICK,
            quick_times,
            "--",
            label="ориентир O(n log n)",
        )

        plt.title(f"Время сортировок: {cls} вход")
        plt.xlabel("Размер массива n")
        plt.ylabel("Время, секунды")
        plt.grid(True, which="both", alpha=0.3)
        plt.legend()
        plt.tight_layout()

        plt.savefig(
            f"sorting_input_class_{index}.png",
            dpi=150,
        )

    plt.show()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant
    random.seed(seed)
    self_check()
    stability_demo()
    run_benchmarks(seed)


if __name__ == "__main__":
    main()
