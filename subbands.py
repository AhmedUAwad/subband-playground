"""Sub-band allocation for small radio networks: a playground, in plain Python.

    python subbands.py --networks 20 --bands 4 --layouts 200
"""
import argparse
from math import dist
from random import Random
from statistics import mean


def layout(n, rng, width=28.0, height=10.0, gap=1.5):
    """Place n networks at random in a hall, at least `gap` apart."""
    points = []
    for _ in range(10_000):
        p = (rng.uniform(0, width), rng.uniform(0, height))
        if all(dist(p, q) >= gap for q in points):
            points.append(p)
            if len(points) == n:
                return points
    raise ValueError(f"no room for {n} networks at least {gap} apart")


def interference(i, band, nets, bands, exponent=3):
    """Relative power network i hears from others already on `band`. None means not assigned yet."""
    return sum(dist(nets[i], nets[j]) ** -exponent
               for j, b in enumerate(bands) if j != i and b == band)


def worst(nets, bands):
    """Interference at the network that suffers most. Lower is better."""
    return max(interference(i, b, nets, bands) for i, b in enumerate(bands))


def random_bands(nets, k, rng):
    """Every network picks a sub-band blindly."""
    return [rng.randrange(k) for _ in nets]


def greedy(nets, k, rng=None):
    """Networks choose once, in order, the quietest sub-band so far."""
    bands = [None] * len(nets)
    for i in range(len(nets)):
        bands[i] = min(range(k), key=lambda b: interference(i, b, nets, bands))
    return bands


def best_response(nets, k, rng, rounds=50):
    """Start at random, then let networks move to a quieter sub-band until none wants to."""
    bands = random_bands(nets, k, rng)
    for _ in range(rounds):
        moved = False
        for i in range(len(nets)):
            b = min(range(k), key=lambda c: interference(i, c, nets, bands))
            if interference(i, b, nets, bands) < interference(i, bands[i], nets, bands) - 1e-12:
                bands[i], moved = b, True
        if not moved:
            break
    return bands


def restarts(nets, k, rng, tries=20):
    """Best of several best-response runs."""
    return min((best_response(nets, k, rng) for _ in range(tries)), key=lambda b: worst(nets, b))


METHODS = {"random": random_bands, "greedy": greedy,
           "best response": best_response, "20 restarts": restarts}


def compare(n, k, layouts, seed=1):
    """Average worst-case interference of each method over the same random layouts."""
    rng = Random(seed)
    halls = [layout(n, rng) for _ in range(layouts)]
    return {name: mean(worst(h, method(h, k, rng)) for h in halls)
            for name, method in METHODS.items()}


def main():
    p = argparse.ArgumentParser(description="Compare simple sub-band allocation methods.")
    p.add_argument("--networks", type=int, default=20)
    p.add_argument("--bands", type=int, default=4)
    p.add_argument("--layouts", type=int, default=200)
    p.add_argument("--seed", type=int, default=1)
    a = p.parse_args()
    if min(a.networks, a.bands, a.layouts) < 1:
        p.error("networks, bands and layouts must be at least 1")
    scores = compare(a.networks, a.bands, a.layouts, a.seed)
    top = max(scores.values()) or 1
    print(f"Average worst interference, {a.layouts} layouts, {a.networks} networks, {a.bands} sub-bands\n")
    for name, s in scores.items():
        print(f"{name:<14} {s:.4f}  {'#' * round(40 * s / top)}")


if __name__ == "__main__":
    main()
