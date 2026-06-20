from instances import random_instance
from knapsack import brute_force, memoized, iterative, greedy
import benchmark


def is_feasible(weights, capacity, chosen):
    return sum(weights[index] for index in chosen) <= capacity


def value_of(values, chosen):
    return sum(values[index] for index in chosen)


def check_known_case():
    weights = [1, 3, 4, 5]
    values = [1, 4, 5, 7]
    capacity = 7
    for solver in (brute_force, memoized, iterative):
        solution = solver(weights, values, capacity)
        assert solution.value == 9
        assert is_feasible(weights, capacity, solution.chosen)
        assert value_of(values, solution.chosen) == 9


def check_agreement():
    for seed in range(300):
        size = 1 + (seed % 13)
        weights, values, capacity = random_instance(size, seed)
        reference = brute_force(weights, values, capacity)
        for solver in (memoized, iterative):
            solution = solver(weights, values, capacity)
            assert solution.value == reference.value
            assert is_feasible(weights, capacity, solution.chosen)
            assert value_of(values, solution.chosen) == solution.value


def check_greedy_is_bounded():
    for seed in range(300):
        size = 1 + (seed % 13)
        weights, values, capacity = random_instance(size, seed)
        optimal = iterative(weights, values, capacity)
        approximate = greedy(weights, values, capacity)
        assert is_feasible(weights, capacity, approximate.chosen)
        assert value_of(values, approximate.chosen) == approximate.value
        assert approximate.value <= optimal.value


def check_edge_cases():
    assert brute_force([], [], 10).value == 0
    assert memoized([], [], 10).value == 0
    assert iterative([], [], 10).value == 0
    assert iterative([5], [9], 4).value == 0
    assert iterative([5], [9], 5).value == 9


def check_benchmark_uses_distinct_instances():
    result = benchmark.run(max_size=4, brute_force_limit=4, repetitions=1, seed=7, instances_per_size=10)
    assert result["summary"]["instances_per_size"] == 10
    assert result["summary"]["total"] == len(result["rows"]) * 10
    assert all(row["instances"] == 10 for row in result["rows"])
    assert result["summary"]["exact_agree"] == result["summary"]["total"]
    assert result["summary"]["dp_at_least_greedy"] == result["summary"]["total"]


if __name__ == "__main__":
    check_known_case()
    check_agreement()
    check_greedy_is_bounded()
    check_edge_cases()
    check_benchmark_uses_distinct_instances()
    print("todos os testes passaram")
