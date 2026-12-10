#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ДЗ 1. Верификация ИИ-сгенерированной сортировки — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-01 (Cases) и методикой верификации по шагам 1–4
(docs/ai-verification.md). Проверяемый код лежит рядом, в dz01-ai-code.py;
исправлять его до завершения верификации запрещено.

Запуск: python dz01-verification-starter.py --variant N
"""
from __future__ import annotations
from collections import Counter

import argparse
import importlib.util
import random
import statistics
import time
import csv
from pathlib import Path
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# 0. Загрузка проверяемого кода
# ---------------------------------------------------------------------------
# Имя файла содержит дефисы, поэтому обычный import не подходит —
# модуль загружается по пути через importlib.

ORIGINAL_CODE_PATH = (
    Path(__file__).resolve().parents[2]
    / "attachments"
    / "dz01-ai-code.py"
)
FIXED_CODE_PATH = (
    Path(__file__).resolve().parent
    / "dz01-ai-code-fix.py"
)

def load_quicksort(path: Path, module_name: str):
    """Загружает quicksort из указанного файла."""
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.quicksort

original_quicksort = load_quicksort(
    ORIGINAL_CODE_PATH, "original_quicksort"
)

fixed_quicksort = load_quicksort(
    FIXED_CODE_PATH, "fixed_quicksort"
)

# Основная функциональная проверка использует исправленную версию.
quicksort = fixed_quicksort

# ---------------------------------------------------------------------------
# 1. Шаг 1 методики: инварианты сортировки
# ---------------------------------------------------------------------------


def is_sorted(a: list[int]) -> bool:
    """Инвариант 1: последовательность упорядочена по неубыванию."""
    return all(a[i] <= a[i + 1] for i in range(len(a) - 1))


def same_multiset(a: list[int], b: list[int]) -> bool:
    """Инвариант 2: b — перестановка a (мультимножества элементов совпадают)."""
    return Counter(a) == Counter(b)


def check_invariants(original: list[int], result: list[int]) -> list[str]:
    """Возвращает список нарушенных инвариантов (пустой список — нарушений нет)."""
    errors = []

    if not is_sorted(result):
        errors.append("Нарушен инвариант упорядоченности")

    if not same_multiset(original, result):
        errors.append("Нарушен инвариант сохранения элементов")

    return errors


# ---------------------------------------------------------------------------
# 2. Шаг 2 методики: репрезентативные тесты
# ---------------------------------------------------------------------------


def representative_cases(rng: random.Random) -> list[tuple[str, list[int]]]:
    """Именованные тестовые входы по классам методики.

    Обязательные классы: граничные (пустой, один, два элемента);
    вырожденные (все элементы равны, уже отсортированный, обратно
    отсортированный); типовые случайные с дубликатами и отрицательными
    числами (генерируются через rng — seed по варианту).
    """
    return [
        ("empty", []),
        ("one_element", [7]),
        ("two_elements", [3, 1]),
        ("all_equal", [5, 5, 5, 5]),
        ("sorted", [1, 2, 3, 4, 5]),
        ("reversed", [5, 4, 3, 2, 1]),
        (
            "random_duplicates_negatives",
            [rng.randint(-10, 10) for _ in range(20)]
        ),
    ]


def run_representative_tests(rng: random.Random) -> None:
    """Прогоняет quicksort по всем классам входов и печатает нарушения инвариантов."""
    print("\nРепрезентативные тесты:")

    for name, data in representative_cases(rng):
        result = quicksort(data)
        errors = check_invariants(data, result)

        if errors:
            print(f"[FAIL] {name}")
            print(f"  Вход:   {data}")
            print(f"  Выход:  {result}")

            for error in errors:
                print(f"  Нарушение: {error}")
        else:
            print(f"[OK] {name}")


# ---------------------------------------------------------------------------
# 3. Шаг 3 методики: сравнение с эталоном sorted()
# ---------------------------------------------------------------------------


def compare_with_reference(rng: random.Random, runs: int = 300) -> None:
    """Сверка quicksort с sorted() на сотнях случайных входов.

    Генерируйте входы разных размеров (включая маленькие: именно на них
    удобно локализовать расхождение), обязательно с дубликатами и
    отрицательными числами. Каждое расхождение печатайте вместе со входом,
    чтобы затем свести его к минимальному контрпримеру.
    """
    mismatches = []
    min_counterexample = None

    for i in range(runs):
        size = rng.randint(0, 50)
        data = [rng.randint(-10, 10) for _ in range(size)]

        expected = sorted(data)
        actual = quicksort(data)

        if actual != expected:
            mismatches.append((data, actual, expected))

            if (
                min_counterexample is None
                or len(data) < len(min_counterexample[0])
            ):
                min_counterexample = (data, actual, expected)

    print(f"\nСравнение с sorted():")
    print(f"Всего тестов: {runs}")
    print(f"Расхождений: {len(mismatches)}")

    for data, actual, expected in mismatches:
        print(f"\nВход:      {data}")
        print(f"quicksort: {actual}")
        print(f"sorted:    {expected}")

    if min_counterexample:
        data, actual, expected = min_counterexample

        print("\nМинимальный контрпример:")
        print(f"Вход:      {data}")
        print(f"quicksort: {actual}")
        print(f"sorted:    {expected}")


# ---------------------------------------------------------------------------
# 4. Шаг 4 методики: бенчмарк на трёх классах входов
# (методика — docs/reproducibility.md: прогрев, >=5 повторов, медиана)
# ---------------------------------------------------------------------------

SIZES = [500, 1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000]
REPEATS = 5
INPUT_KINDS = ("random", "sorted", "reversed")


def make_input(rng: random.Random, n: int, kind: str) -> list[int]:
    """Вход размера n одного из трёх классов: random / sorted / reversed."""
    a = [rng.randint(-10**9, 10**9) for _ in range(n)]
    if kind == "sorted":
        a.sort()
    elif kind == "reversed":
        a.sort(reverse=True)
        
    return a


def bench(fn, data: list[int]) -> float:
    """Медиана времени выполнения fn(data) по REPEATS запускам, с прогревом."""
    fn(data)  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        fn(data)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def run_benchmarks(seed: int, sorter, label: str) -> list[dict]:
    """Замеры сортировки на трёх классах входов."""
    rng = random.Random(seed)
    results = []
    print(f"\nБенчмарк: {label}")

    for kind in INPUT_KINDS:
        print(f"\nкласс входа: {kind}")
        for n in SIZES:
            data = make_input(rng, n, kind)
            try:
                elapsed = bench(sorter, data)
                print(f"  n={n:>6}  t={elapsed:.6f} c")
                results.append({
                    "version": label,
                    "kind": kind,
                    "n": n,
                    "time": elapsed
                })
            except RecursionError:
                print(f"  n={n:>6}  RecursionError")
                results.append({
                    "version": label,
                    "kind": kind,
                    "n": n,
                    "time": "RecursionError"
                })
    return results
    # TODO: сопоставить рост времени по классам входов с заявленной в docstring
    # TODO: оценкой O(n log n); объяснить наблюдаемую деградацию и её причину в коде.


def plot_benchmarks(csv_path: Path, output_path: Path) -> None:
    """Строит график сравнения исходной и исправленной версий."""
    data = []
    with csv_path.open("r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["time"] == "RecursionError":
                continue

            data.append({
                "version": row["version"],
                "kind": row["kind"],
                "n": int(row["n"]),
                "time": float(row["time"])
            })

    plt.figure(figsize=(10, 6))

    for version in ("original", "fixed"):
        for kind in INPUT_KINDS:
            points = [
                row for row in data
                if row["version"] == version
                and row["kind"] == kind
            ]

            points.sort(key=lambda row: row["n"])

            if points:
                plt.plot(
                    [row["n"] for row in points],
                    [row["time"] for row in points],
                    marker="o",
                    label=f"{version} - {kind}"
                )
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Размер входных данных")
    plt.ylabel("Время выполнения (секунды)")
    plt.title("Сравнение производительности QuickSort")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    plt.savefig(output_path, dpi=150)
    plt.close()

    print(f"График сохранён: {output_path}")

# ---------------------------------------------------------------------------
# 5. Самопроверка каркаса (граничные случаи + сверка с эталоном stdlib)
# ---------------------------------------------------------------------------


def self_check() -> None:
    """Проверяет вспомогательные функции до основной верификации."""
    assert is_sorted([]) and is_sorted([7]) and is_sorted([1, 2, 2, 3])
    assert not is_sorted([3, 1, 2])
    assert same_multiset([], []) and same_multiset([2, 1, 2], [1, 2, 2])
    assert not same_multiset([1, 1, 2], [1, 2, 2])
    rng = random.Random(0)
    for _ in range(100):  # сверка помощников с эталоном стандартной библиотеки
        a = [rng.randint(-20, 20) for _ in range(rng.randint(0, 30))]
        assert is_sorted(sorted(a))          # эталон sorted() упорядочен
        assert same_multiset(a, sorted(a))   # эталон — перестановка входа

    # Проверка неизменности исходного списка
    original = [5, 2, 5, -1, 3]
    copy = original.copy()

    result = quicksort(original)

    assert original == copy
    assert result == sorted(original)

    print("self_check: OK")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant  # вариантность — см. docs/reproducibility.md
    random.seed(seed)
    self_check()
    rng = random.Random(seed)
    run_representative_tests(rng)          # шаги 1–2
    compare_with_reference(rng, runs=300)  # шаг 3
    original_results = run_benchmarks(
    seed, original_quicksort, "original"
    )
    fixed_results = run_benchmarks(
        seed, fixed_quicksort, "fixed"
    )

    all_results = original_results + fixed_results # шаг 4
    results_dir = Path(__file__).resolve().parent / "results"
    results_dir.mkdir(exist_ok=True)

    csv_path = results_dir / "benchmarks.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["version", "kind", "n", "time"]
        )
        writer.writeheader()
        writer.writerows(all_results)
    print(f"\nРезультаты сохранены: {csv_path}")
    plot_path = results_dir / "benchmark.png"
    plot_benchmarks(csv_path, plot_path)
    # TODO: по итогам шагов 1–4 сформулировать в отчёте вердикт о применимости
    # TODO: (принять / принять с доработкой / отклонить), исправить дефекты в копии
    # TODO: файла и подтвердить исправление повторной полной верификацией.


if __name__ == "__main__":
    main()
