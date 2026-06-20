import sys
from dataclasses import dataclass

sys.setrecursionlimit(100000)


@dataclass
class Solution:
    value: int
    chosen: list


def brute_force(weights, values, capacity): #O(2^n)
    item_count = len(weights)
    best_value = 0
    best_mask = 0
    for mask in range(1 << item_count):
        total_weight = 0
        total_value = 0
        bits = mask
        index = 0
        while bits:
            if bits & 1:
                total_weight += weights[index]
                total_value += values[index]
            bits >>= 1
            index += 1
        if total_weight <= capacity and total_value > best_value:
            best_value = total_value
            best_mask = mask
    chosen = [index for index in range(item_count) if best_mask & (1 << index)]
    return Solution(best_value, chosen)


def memoized(weights, values, capacity): #O(n x w)
    item_count = len(weights)
    cache = {}

    def best_from(index, remaining):
        if index == item_count or remaining == 0:
            return 0
        key = (index, remaining)
        if key in cache:
            return cache[key]
        skip = best_from(index + 1, remaining)
        take = 0
        if weights[index] <= remaining:
            take = values[index] + best_from(index + 1, remaining - weights[index])
        chosen_value = skip if skip >= take else take
        cache[key] = chosen_value
        return chosen_value

    total_value = best_from(0, capacity)

    chosen = []
    remaining = capacity
    for index in range(item_count):
        if best_from(index, remaining) != best_from(index + 1, remaining):
            chosen.append(index)
            remaining -= weights[index]
    return Solution(total_value, chosen)


def iterative(weights, values, capacity):
    item_count = len(weights)
    table = [[0] * (capacity + 1) for _ in range(item_count + 1)]
    for item in range(1, item_count + 1):
        weight = weights[item - 1]
        value = values[item - 1]
        current = table[item]
        previous = table[item - 1]
        for remaining in range(capacity + 1):
            best_without = previous[remaining]
            if weight <= remaining:
                best_with = previous[remaining - weight] + value
                current[remaining] = best_with if best_with > best_without else best_without
            else:
                current[remaining] = best_without

    chosen = []
    remaining = capacity
    for item in range(item_count, 0, -1):
        if table[item][remaining] != table[item - 1][remaining]:
            chosen.append(item - 1)
            remaining -= weights[item - 1]
    chosen.reverse()
    return Solution(table[item_count][capacity], chosen)


def greedy(weights, values, capacity):
    item_count = len(weights)
    order = sorted(range(item_count), key=lambda index: values[index], reverse=True)
    total_value = 0
    remaining = capacity
    chosen = []
    for index in order:
        if weights[index] <= remaining:
            chosen.append(index)
            remaining -= weights[index]
            total_value += values[index]
    chosen.sort()
    return Solution(total_value, chosen)


ALGORITHMS = {
    "brute_force": brute_force,
    "memoized": memoized,
    "iterative": iterative,
}
