#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ДЗ 2. Эксперимент: высота BST и деградация операций — стартовая заготовка.

Заготовка — это каркас, а не решение: заполните все TODO самостоятельно
в соответствии с КИМ-02 (Cases) и правилами использования генеративного ИИ
(docs/ai-verification.md). Класс BST из ЛР 5 рекомендуется подключить как
модуль; ниже дан минимальный узел и сигнатуры на случай автономного запуска.

Запуск: python dz02-bst-height-starter.py --variant N
"""
from __future__ import annotations

import argparse
import random
import statistics
import time

# ---------------------------------------------------------------------------
# 1. Узел и итеративная вставка
#    Внимание: на упорядоченном потоке дерево вырождается в список глубиной
#    до 10^4, поэтому вставка и обходы должны быть итеративными —
#    рекурсивные варианты вызовут RecursionError.
# ---------------------------------------------------------------------------


class Node:
    """Узел BST: ключ и ссылки на левое и правое поддеревья."""

    __slots__ = ("key", "left", "right")

    def __init__(self, key: int) -> None:
        self.key = key
        self.left: Node | None = None
        self.right: Node | None = None


def insert_iter(root: Node | None, key: int) -> Node:
    """Итеративная вставка ключа в BST; возвращает корень дерева.

    Дубликаты игнорируются (ключи в эксперименте уникальны).
    """
    if root is None:
        return Node(key)
    current = root
    while True:
        if key == current.key:
            return root
        if key < current.key:
            if current.left is None:
                current.left = Node(key)
                return root
            current = current.left
        else:
            if current.right is None:
                current.right = Node(key)
                return root
            current = current.right


def build_bst(keys: list[int]) -> Node | None:
    """Строит BST последовательной итеративной вставкой ключей."""
    root: Node | None = None
    for key in keys:
        root = insert_iter(root, key)
    return root


# ---------------------------------------------------------------------------
# 2. Измеряемые величины: высота и средняя глубина узла
# ---------------------------------------------------------------------------


def tree_height(root: Node | None) -> int:
    """Высота дерева: число рёбер на самом длинном пути от корня до листа.

    Пустое дерево: -1; один узел: 0. Реализовать итеративно
    (обход в ширину или в глубину с явным стеком/очередью).
    """
    if root is None:
        return -1
    max_height = 0
    stack = [(root, 0)]
    while stack:
        node, depth = stack.pop()
        max_height = max(max_height, depth)

        if node.left is not None:
            stack.append((node.left, depth + 1))

        if node.right is not None:
            stack.append((node.right, depth + 1))
    return max_height


def sum_depths(root: Node | None) -> int:
    """Сумма глубин всех узлов (глубина корня — 0). Итеративно."""
    if root is None:
        return 0
    total = 0
    stack = [(root, 0)]
    while stack:
        node, depth = stack.pop()
        total += depth
        if node.left is not None:
            stack.append((node.left, depth + 1))
        if node.right is not None:
            stack.append((node.right, depth + 1))
    return total


def count_nodes(root: Node | None) -> int:
    """Число узлов дерева. Итеративно."""
    if root is None:
        return 0
    count = 0
    stack = [root]
    while stack:
        node = stack.pop()
        count += 1
        if node.left is not None:
            stack.append(node.left)
        if node.right is not None:
            stack.append(node.right)
    return count


def avg_depth(root: Node | None) -> float:
    """Средняя глубина узла: sum_depths / count_nodes (0.0 для пустого)."""
    count = count_nodes(root)
    if count == 0:
        return 0.0
    return sum_depths(root) / count


def inorder_keys(root: Node | None) -> list[int]:
    """Ключи in-order-обхода (итеративно, с явным стеком) — для верификации."""
    result = []
    stack = []
    current = root
    while current is not None or stack:
        while current is not None:
            stack.append(current)
            current = current.left
        current = stack.pop()
        result.append(current.key)
        current = current.right
    return result


# ---------------------------------------------------------------------------
# 3. Верификация (шаги 1–3 методики docs/ai-verification.md)
# ---------------------------------------------------------------------------


def self_check() -> None:
    """Граничные деревья, аналитические значения, сверка с эталоном sorted()."""
    # Граничные случаи: пустое дерево и один узел
    assert tree_height(None) == -1
    assert avg_depth(None) == 0.0
    single = build_bst([42])
    assert tree_height(single) == 0
    assert count_nodes(single) == 1

    # Типовой случай: [2, 1, 3] — идеально сбалансированное дерево из 3 узлов
    small = build_bst([2, 1, 3])
    assert tree_height(small) == 1
    assert sum_depths(small) == 2  # 0 (корень) + 1 + 1

    # Вырожденный случай: упорядоченные ключи 1..n дают "список"
    n = 100
    degenerate = build_bst(list(range(1, n + 1)))
    assert tree_height(degenerate) == n - 1
    assert avg_depth(degenerate) == (n - 1) / 2  # (0+1+...+(n-1)) / n

    # Сверка с эталоном стандартной библиотеки: инвариант BST —
    # in-order-обход совпадает с sorted() на случайных наборах ключей
    rng = random.Random(0)
    for _ in range(200):
        keys = rng.sample(range(-1000, 1000), rng.randint(1, 60))
        root = build_bst(keys)
        assert inorder_keys(root) == sorted(keys)
        assert count_nodes(root) == len(keys)
    print("self_check: OK")


# ---------------------------------------------------------------------------
# 4. Эксперимент и каркас замеров (методика — docs/reproducibility.md)
# ---------------------------------------------------------------------------

SIZES = [100, 300, 1_000, 3_000, 10_000]  # геометрический шаг, n до 10^4
REPEATS = 5


def random_keys(n: int, rng: random.Random) -> list[int]:
    """n уникальных случайных ключей (детерминированно по seed варианта)."""
    return rng.sample(range(10 * n), n)


def ordered_keys(n: int) -> list[int]:
    """n упорядоченных ключей 1..n — худший поток вставок для BST."""
    return list(range(1, n + 1))


def bench_search(root: Node | None, queries: list[int]) -> float:
    """Медиана времени поиска всех ключей queries по REPEATS запускам."""

    def run() -> None:
        for q in queries:
            node = root
            while node is not None and node.key != q:
                node = node.left if q < node.key else node.right

    run()  # прогрев — не учитывается
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        run()
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def run_experiment(seed: int) -> None:
    """Таблица: n, высота и средняя глубина для двух потоков, опорные величины."""
    rng = random.Random(seed)
    sizes = []
    heights_random = []
    heights_ordered = []
    depths_random = []
    depths_ordered = []
    search_random = []
    search_ordered = []
    header = (
        f"{'n':>7} {'h_случ':>8} {'d_случ':>8} "
        f"{'h_упор':>8} {'d_упор':>8} "
        f"{'t_случ':>10} {'t_упор':>10}"
    )
    print(header)

    import math
    import os
    import matplotlib.pyplot as plt

    for n in SIZES:
        keys_random = random_keys(n, rng)
        keys_ordered = ordered_keys(n)

        root_random = build_bst(keys_random)
        root_ordered = build_bst(keys_ordered)

        h_random = tree_height(root_random)
        h_ordered = tree_height(root_ordered)

        d_random = avg_depth(root_random)
        d_ordered = avg_depth(root_ordered)

        queries_random = rng.sample(keys_random, min(1000, n))
        queries_ordered = rng.sample(keys_ordered, min(1000, n))

        t_random = bench_search(root_random, queries_random)
        t_ordered = bench_search(root_ordered, queries_ordered)

        sizes.append(n)
        heights_random.append(h_random)
        heights_ordered.append(h_ordered)
        depths_random.append(d_random)
        depths_ordered.append(d_ordered)
        search_random.append(t_random)
        search_ordered.append(t_ordered)
        print(
            f"{n:>7} {h_random:>8} {d_random:>8.1f} "
            f"{h_ordered:>8} {d_ordered:>8.1f} "
            f"{t_random:>10.6f} {t_ordered:>10.6f}"
        )
    log_values = [math.log2(n) for n in sizes]
    linear_values = sizes
    ordered_depth_values = [(n - 1) / 2 for n in sizes]

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    # 1. высота дерева
    axes[0].plot(sizes, heights_random, marker="o", label="Случайный поток")
    axes[0].plot(sizes, heights_ordered, marker="o", label="Упорядоченный поток")
    axes[0].plot(sizes, log_values, "--", label="log₂(n)")
    axes[0].plot(sizes, linear_values, "--", label="n")

    axes[0].set_title("Высота BST")
    axes[0].set_xlabel("Количество элементов n")
    axes[0].set_ylabel("Высота h")
    axes[0].legend()
    axes[0].grid(True)
    # 2. средняя глубина узла
    axes[1].plot(sizes, depths_random, marker="o", label="Случайный поток")
    axes[1].plot(sizes, depths_ordered, marker="o", label="Упорядоченный поток")
    axes[1].plot(sizes, log_values, "--", label="log₂(n)")
    axes[1].plot(
        sizes,
        ordered_depth_values,
        "--",
        label="(n - 1) / 2"
    )

    axes[1].set_title("Средняя глубина узла")
    axes[1].set_xlabel("Количество элементов n")
    axes[1].set_ylabel("Средняя глубина")
    axes[1].legend()
    axes[1].grid(True)

    fig.tight_layout()

    os.makedirs("Cases/Done/dz02/result", exist_ok=True)
    fig.savefig("Cases/Done/dz02/result/dz02_bst_height.png", dpi=150)

    plt.show()
    # TODO: построить графики h(n) для обоих потоков на фоне log2(n) и n
    #       (matplotlib) и включить их в отчёт
    # TODO: в отчёте объяснить деградацию операций до O(n), привести справку
    #       об AVL (высота <= 1.44*log2(n), цена балансировки) и
    #       вывод-рекомендацию о выборе структуры


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant", type=int, required=True, help="номер варианта")
    args = ap.parse_args()
    seed = 30 + args.variant
    random.seed(seed)
    self_check()
    run_experiment(seed)


if __name__ == "__main__":
    main()
