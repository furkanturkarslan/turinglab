"""Makineleri küçük boydaki bütün girdilerle dener ve Python'ın cevabıyla karşılaştırır."""

import os
from itertools import product

from turinglab import MultiTapeTM, NondeterministicTM, SingleTapeTM

MACHINES = os.path.join(os.path.dirname(os.path.dirname(__file__)), "machines")


def path(name):
    return os.path.join(MACHINES, f"{name}.yaml")


def words(alphabet, max_length, min_length=0):
    for n in range(min_length, max_length + 1):
        yield from ("".join(w) for w in product(alphabet, repeat=n))


def test_unary_to_binary():
    tm = SingleTapeTM.from_yaml(path("unary_to_binary"))
    for n in range(1, 65):
        result = tm.run("1" * n, max_steps=100_000)
        assert result.accepted and result.final_tape.strip("B") == f"{n:b}", n


def test_binary_compare_with_different_lengths():
    tm = SingleTapeTM.from_yaml(path("binary_compare"))
    for a in words("01", 5, 1):
        for b in words("01", 5, 1):
            assert tm.run(f"{a}#{b}").accepted == (int(a, 2) > int(b, 2)), (a, b)


def test_string_copy():
    tm = SingleTapeTM.from_yaml(path("string_copy"))
    for w in words("ab", 7):
        result = tm.run(w)
        assert result.accepted and result.final_tape.strip("B") == f"{w}#{w}", w


def test_balanced_parentheses():
    def balanced(s):
        depth = 0
        for c in s:
            depth += 1 if c == "(" else -1
            if depth < 0:
                return False
        return depth == 0

    tm = SingleTapeTM.from_yaml(path("balanced_parentheses"))
    for w in words("()", 10):
        assert tm.run(w).accepted == balanced(w), w


def test_multi_tape_copy():
    tm = MultiTapeTM.from_yaml(path("multi_tape_copy"))
    for w in words("01", 7):
        result = tm.run(w)
        assert result.accepted and [t.strip("B") for t in result.final_tapes] == [w, w, w], w


def test_ntm_ends_with_01():
    tm = NondeterministicTM.from_yaml(path("ntm_ends_with_01"))
    for w in words("01", 8):
        assert tm.run(w).accepted == w.endswith("01"), w
