#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Код получен от ИИ-ассистента. НЕ исправляйте его до завершения верификации (см. КИМ-01).
"""Fast sorting utilities.

Efficient quicksort implementation. Time complexity: O(n log n).
"""
from __future__ import annotations



def quicksort(data: list[int]) -> list[int]:
    """Sort integers using iterative three-way quicksort.

    The input list is not modified; a new sorted list is returned.
    Average time complexity: O(n log n).
    Worst-case time complexity: O(n^2).
    Auxiliary space complexity: O(log n) for the explicit stack.
    """
    arr = list(data)
    if len(arr) <= 1:
        return arr
    
    stack = []
    left, right = 0, len(arr) - 1
    while True:
        while left < right:
            middle = (left + right) // 2
            # Choose the median of the first, middle and last elements.
            pivot = sorted((
                arr[left],
                arr[middle],
                arr[right]
            ))[1]
            # < pivot | == pivot | > pivot
            lt = left
            i = left
            gt = right
            while i <= gt:
                if arr[i] < pivot:
                    arr[lt], arr[i] = arr[i], arr[lt]
                    lt += 1
                    i += 1
                elif arr[i] > pivot:
                    arr[i], arr[gt] = arr[gt], arr[i]
                    gt -= 1
                else:
                    i += 1

            left_size = lt - left
            right_size = right - gt

            if left_size < right_size:
                if right_size > 1:
                    stack.append((gt + 1, right))
                right = lt - 1
            else:
                if left_size > 1:
                    stack.append((left, lt - 1))
                left = gt + 1
        if not stack:
            break
        left, right = stack.pop()
    return arr


if __name__ == "__main__":
    example = [5, 2, 9, 1, 7]
    print("Input :", example)
    print("Sorted:", quicksort(example))
