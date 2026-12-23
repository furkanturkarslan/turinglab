"""Motorların sınır durumları: hatalı tanımlar, sınırlar, görselleştirici ve komut satırı."""

import os
import subprocess
import sys

import pytest

from turinglab import MultiTapeTM, NondeterministicTM, SingleTapeTM

ROOT = os.path.dirname(os.path.dirname(__file__))


def machine(*transitions, **extra):
    return {"states": ["a", "b", "no"], "start_state": "a", "accept_states": ["b"], "transitions": list(transitions), **extra}


def rule(state="a", read="1", next="b", write="1", move="R"):
    return {"state": state, "read": read, "next": next, "write": write, "move": move}


@pytest.mark.parametrize("bad", [
    machine(rule(move="X")),            # geçersiz hareket
    machine(rule(next="yok")),          # tanımsız durum
    machine(rule(), rule(write="0")),   # aynı girdi için iki kural
    machine({"state": "a"}),            # eksik kural
])
def test_invalid_definitions(bad):
    with pytest.raises(ValueError):
        SingleTapeTM(bad)


def test_reject_state():
    result = SingleTapeTM(machine(rule(next="no"), reject_states=["no"])).run("1")
    assert (result.accepted, result.reason) == (False, "reject")


def test_head_can_move_left_of_the_input():
    result = SingleTapeTM(machine(rule(next="b", move="L"))).run("1")
    assert result.accepted and result.final_tape == "B1" and result.history[-1].head_position == 0


def test_history_and_timeout():
    result = SingleTapeTM(machine(rule(next="a", move="-"))).run("1", max_steps=7)
    assert (result.reason, result.steps, len(result.history)) == ("timeout", 7, 8)


def test_multi_tape_rule_length():
    with pytest.raises(ValueError):
        MultiTapeTM({"num_tapes": 2, "start_state": "a", "transitions": [rule(read=["1"], write=["1"], move=["R"])]})


def ntm(*choices):
    return NondeterministicTM({"start_state": "a", "accept_states": ["b"], "transitions": [{"state": "a", "read": "B", "choices": list(choices)}]})


def test_ntm_finds_accepting_branch_next_to_infinite_one():
    loop, accept = {"next": "a", "write": "B", "move": "-"}, {"next": "b", "write": "B", "move": "-"}
    assert ntm(loop, accept).run("").accepting_path == ["a", "b"]
    assert ntm(loop).run("", max_depth=5).reason == "depth_limit"
    assert ntm(loop, loop).run("", max_branches=20).reason == "branch_limit"


def test_visualizer(tmp_path):
    from PIL import Image

    from turinglab.visualizer import save_frames, save_gif

    result = SingleTapeTM.from_yaml(os.path.join(ROOT, "machines", "unary_to_binary.yaml")).run("11")
    assert len(save_frames(result, str(tmp_path / "frames"))) == len(result.history)
    with Image.open(save_gif(result, str(tmp_path / "run.gif"))) as gif:
        assert gif.is_animated


def cli(*args):
    return subprocess.run([sys.executable, "-m", "turinglab", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")


def test_command_line():
    ok = cli("machines/unary_to_binary.yaml", "11111")
    assert ok.returncode == 0 and "tape: 101" in ok.stdout
    assert cli("machines/balanced_parentheses.yaml", "(()").returncode == 1
    assert cli("machines/ntm_ends_with_01.yaml", "1101").returncode == 0
    missing = cli("yok.yaml")
    assert missing.returncode == 2 and "error" in missing.stderr
