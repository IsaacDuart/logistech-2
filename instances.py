import random


def random_instance(item_count, seed, max_weight=15, max_value=30):
    generator = random.Random(seed)
    weights = [generator.randint(1, max_weight) for _ in range(item_count)]
    values = [generator.randint(1, max_value) for _ in range(item_count)]
    capacity = max(1, sum(weights) // 2)
    return weights, values, capacity
