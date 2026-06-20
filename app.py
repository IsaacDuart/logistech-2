import time

from flask import Flask, jsonify, render_template, request

import benchmark
from instances import random_instance
from knapsack import ALGORITHMS, greedy

INSTANCE_ITEM_LIMIT = 22
BRUTE_FORCE_LIMIT = 20
MAX_SIZE_LIMIT = 350
REPETITION_LIMIT = 3
MIN_INSTANCES_PER_SIZE = 10
MAX_INSTANCES_PER_SIZE = 30
DEFAULT_MAX_SIZE = 350
DEFAULT_BRUTE_FORCE_LIMIT = 18
DEFAULT_REPETITIONS = 1
DEFAULT_INSTANCES_PER_SIZE = 10

app = Flask(__name__)


def clamp(value, low, high):
    return max(low, min(high, value))


def solve_instance(item_count, seed):
    item_count = clamp(item_count, 1, INSTANCE_ITEM_LIMIT)
    weights, values, capacity = random_instance(item_count, seed)

    results = {}
    for name, solver in ALGORITHMS.items():
        start = time.perf_counter()
        solution = solver(weights, values, capacity)
        results[name] = {
            "value": solution.value,
            "chosen": solution.chosen,
            "ms": (time.perf_counter() - start) * 1000,
        }

    start = time.perf_counter()
    approximate = greedy(weights, values, capacity)
    greedy_result = {
        "value": approximate.value,
        "chosen": approximate.chosen,
        "ms": (time.perf_counter() - start) * 1000,
    }

    optimal = results["iterative"]
    optimal_value = optimal["value"]
    selected = set(optimal["chosen"])
    items = [
        {
            "index": index,
            "weight": weights[index],
            "value": values[index],
            "chosen": index in selected,
        }
        for index in range(item_count)
    ]
    gap = optimal_value - greedy_result["value"]

    return {
        "item_count": item_count,
        "seed": seed,
        "capacity": capacity,
        "items": items,
        "results": results,
        "greedy": greedy_result,
        "agree": len({result["value"] for result in results.values()}) == 1,
        "optimal_value": optimal_value,
        "used_weight": sum(weights[index] for index in selected),
        "greedy_gap": gap,
        "greedy_gap_percent": (gap / optimal_value * 100) if optimal_value else 0.0,
        "dp_at_least_greedy": optimal_value >= greedy_result["value"],
    }


@app.route("/")
def index():
    instance = solve_instance(8, 7)
    experiment = benchmark.run(
        max_size=DEFAULT_MAX_SIZE,
        brute_force_limit=DEFAULT_BRUTE_FORCE_LIMIT,
        repetitions=DEFAULT_REPETITIONS,
        seed=7,
        instances_per_size=DEFAULT_INSTANCES_PER_SIZE,
    )
    return render_template(
        "index.html",
        instance=instance,
        experiment=experiment,
        default_max_size=DEFAULT_MAX_SIZE,
        default_brute_force_limit=DEFAULT_BRUTE_FORCE_LIMIT,
        default_repetitions=DEFAULT_REPETITIONS,
        default_instances_per_size=DEFAULT_INSTANCES_PER_SIZE,
    )


@app.route("/api/solve")
def api_solve():
    item_count = request.args.get("n", default=8, type=int)
    seed = request.args.get("seed", default=7, type=int)
    return jsonify(solve_instance(item_count, seed))


@app.route("/api/benchmark")
def api_benchmark():
    max_size = clamp(request.args.get("max_size", default=DEFAULT_MAX_SIZE, type=int), 8, MAX_SIZE_LIMIT)
    brute_force_limit = clamp(
        request.args.get("brute_limit", default=DEFAULT_BRUTE_FORCE_LIMIT, type=int),
        0,
        BRUTE_FORCE_LIMIT,
    )
    repetitions = clamp(request.args.get("reps", default=DEFAULT_REPETITIONS, type=int), 1, REPETITION_LIMIT)
    instances_per_size = clamp(
        request.args.get("instances", default=DEFAULT_INSTANCES_PER_SIZE, type=int),
        MIN_INSTANCES_PER_SIZE,
        MAX_INSTANCES_PER_SIZE,
    )
    seed = request.args.get("seed", default=7, type=int)
    return jsonify(benchmark.run(max_size, brute_force_limit, repetitions, seed, instances_per_size))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
