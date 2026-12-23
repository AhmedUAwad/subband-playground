from itertools import product
from math import dist
from random import Random

import pytest

from subbands import METHODS, best_response, compare, greedy, interference, layout, restarts, worst


def test_layout_keeps_networks_apart():
    pts = layout(20, Random(3))
    assert len(pts) == 20
    assert min(dist(a, b) for i, a in enumerate(pts) for b in pts[:i]) >= 1.5


def test_layout_refuses_an_impossible_hall():
    with pytest.raises(ValueError):
        layout(500, Random(1))


def test_interference_by_hand():
    nets = [(0, 0), (2, 0), (0, 1)]
    assert interference(0, 0, nets, [0, 0, 1]) == pytest.approx(1 / 8)
    assert worst(nets, [0, 1, 2]) == 0


@pytest.mark.parametrize("name", METHODS)
def test_every_network_gets_a_valid_band(name):
    nets = layout(12, Random(5))
    bands = METHODS[name](nets, 4, Random(5))
    assert len(bands) == 12 and set(bands) <= set(range(4))


def test_enough_bands_means_no_interference():
    nets = layout(4, Random(2))
    assert worst(nets, greedy(nets, 4)) == 0


def test_nobody_wants_to_move_after_best_response():
    nets = layout(20, Random(8))
    bands = best_response(nets, 4, Random(8))
    for i, b in enumerate(bands):
        assert interference(i, b, nets, bands) <= min(interference(i, c, nets, bands) for c in range(4)) + 1e-9


def test_restarts_never_beat_the_true_optimum():
    nets = layout(7, Random(4))
    optimum = min(worst(nets, b) for b in product(range(3), repeat=7))
    assert worst(nets, restarts(nets, 3, Random(4))) >= optimum - 1e-12


def test_random_is_the_worst_on_average():
    s = compare(20, 4, 30)
    assert s["random"] > max(s["greedy"], s["best response"], s["20 restarts"])
