import time
from statistics import mean, stdev

from instances import random_instance
from knapsack import brute_force, memoized, iterative, greedy

SIZE_STEPS = [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 26, 32, 40, 55, 75, 100, 140, 190, 260, 350]
DEFAULT_INSTANCES_PER_SIZE = 10


def sizes_up_to(max_size):
    return [size for size in SIZE_STEPS if size <= max_size]


def average_time(function, weights, values, capacity, repetitions):
    samples = []
    for _ in range(repetitions):
        start = time.perf_counter()
        function(weights, values, capacity)
        samples.append(time.perf_counter() - start)
    return mean(samples) * 1000


def run(max_size, brute_force_limit, repetitions, seed, instances_per_size=DEFAULT_INSTANCES_PER_SIZE):
    rows = []
    improvements = []
    exact_agree = 0
    dp_at_least_greedy = 0
    greedy_optimal = 0
    total_entries = 0

    for size in sizes_up_to(max_size):
        capacities = []
        optimal_values = []
        greedy_values = []
        gaps = []
        memoized_times = []
        iterative_times = []
        greedy_times = []
        brute_force_times = []
        size_exact_agree = 0
        size_dp_at_least_greedy = 0
        size_greedy_optimal = 0

        for instance_index in range(instances_per_size):
            instance_seed = seed + size * 1009 + instance_index
            weights, values, capacity = random_instance(size, instance_seed)
            optimal = iterative(weights, values, capacity)
            memo = memoized(weights, values, capacity)
            approximate = greedy(weights, values, capacity)

            answers_match = memo.value == optimal.value
            if size <= brute_force_limit:
                brute = brute_force(weights, values, capacity)
                answers_match = answers_match and brute.value == optimal.value
                brute_force_times.append(average_time(brute_force, weights, values, capacity, repetitions))

            gap = optimal.value - approximate.value
            capacities.append(capacity)
            optimal_values.append(optimal.value)
            greedy_values.append(approximate.value)
            gaps.append(gap)
            memoized_times.append(average_time(memoized, weights, values, capacity, repetitions))
            iterative_times.append(average_time(iterative, weights, values, capacity, repetitions))
            greedy_times.append(average_time(greedy, weights, values, capacity, repetitions))

            total_entries += 1
            if answers_match:
                exact_agree += 1
                size_exact_agree += 1
            if optimal.value >= approximate.value:
                dp_at_least_greedy += 1
                size_dp_at_least_greedy += 1
            if optimal.value == approximate.value:
                greedy_optimal += 1
                size_greedy_optimal += 1
            if approximate.value > 0:
                improvements.append(gap / approximate.value * 100)

        row = {
            "n": size,
            "instances": instances_per_size,
            "capacity": mean(capacities),
            "value": mean(optimal_values),
            "greedy_value": mean(greedy_values),
            "gap": mean(gaps),
            "memoized_ms": mean(memoized_times),
            "iterative_ms": mean(iterative_times),
            "greedy_ms": mean(greedy_times),
            "brute_force_ms": mean(brute_force_times) if brute_force_times else None,
            "agree": size_exact_agree == instances_per_size,
            "exact_agree": size_exact_agree,
            "dp_at_least_greedy": size_dp_at_least_greedy,
            "greedy_optimal": size_greedy_optimal,
        }
        rows.append(row)

    summary = {
        "total": total_entries,
        "sizes": len(rows),
        "instances_per_size": instances_per_size,
        "repetitions": repetitions,
        "exact_agree": exact_agree,
        "dp_at_least_greedy": dp_at_least_greedy,
        "greedy_optimal": greedy_optimal,
        "mean_improvement": mean(improvements) if improvements else 0.0,
        "stddev_improvement": stdev(improvements) if len(improvements) > 1 else 0.0,
    }
    return {"rows": rows, "summary": summary}
