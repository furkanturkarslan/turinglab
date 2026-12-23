# TuringLab

A Turing machine simulator in Python. Machines are described in YAML files and run on one of three engines: single-tape, multi-tape or nondeterministic.

![Converting 11111 to binary, step by step](docs/unary_to_binary.gif)

*The `unary_to_binary` machine turning `11111` into `101`.*

## Features

- **Single-tape engine** with a tape that is unbounded in both directions and a full step history
- **Multi-tape engine** with any number of tapes and independent heads
- **Nondeterministic engine** that searches the computation tree breadth-first and returns the shortest accepting path
- **Visualizer** that saves a run as PNG frames or an animated GIF
- **Validation** of machine files, with a clear message for unknown states, invalid moves and conflicting rules
- A command-line interface

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/furkanturkarslan/turinglab.git
cd turinglab
pip install -r requirements.txt
python -m turinglab machines/unary_to_binary.yaml 11111
```

```
ACCEPTED (accept)
tape: 101
steps: 58
```

Add `--verbose` to print every step, or `--gif run.gif` to save an animation.

From Python:

```python
from turinglab import SingleTapeTM

tm = SingleTapeTM.from_yaml("machines/balanced_parentheses.yaml")
result = tm.run("(()())")
print(result.accepted, result.steps)
```

## Machines

| File | What it does | Engine |
| --- | --- | --- |
| `unary_to_binary.yaml` | Converts `11111` to `101` | Single-tape |
| `binary_compare.yaml` | Accepts `X#Y` when X is greater than Y | Single-tape |
| `string_copy.yaml` | Turns `abba` into `abba#abba` | Single-tape |
| `balanced_parentheses.yaml` | Accepts balanced parentheses | Single-tape |
| `multi_tape_copy.yaml` | Copies the input to two other tapes at once | 3 tapes |
| `ntm_ends_with_01.yaml` | Accepts strings that end with `01` | Nondeterministic |

## Why extra tapes help

Extra tapes do not let a Turing machine solve more problems, but they can make it faster. Copying 50 symbols takes 5,304 steps on one tape and 51 steps on three, because the single head has to walk back and forth for every symbol: 2n² + 6n + 4 steps instead of n + 1.

![Measured steps for one tape and three tapes](docs/comparison.png)

`docs/compare_steps.py` runs both machines and draws this chart.

## Writing your own machine

```yaml
name: "even_ones"
states: [even, odd, accept]
blank: "B"
start_state: even
accept_states: [accept]
transitions:
  - {state: even, read: "1", next: odd, write: "1", move: R}
  - {state: odd, read: "1", next: even, write: "1", move: R}
  - {state: even, read: "B", next: accept, write: "B", move: "-"}
```

`move` is `R`, `L` or `"-"` (stay). A machine rejects when it reaches a reject state or has no matching rule. For a multi-tape machine, add `num_tapes` and write `read`, `write` and `move` as lists. For a nondeterministic one, list the options under `choices`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests run each machine on every input up to a small length and compare the result with Python's own answer. For example, `binary_compare` is checked on all 3,844 pairs of binary strings of up to five digits.

## Background

This project started as my final assignment for the Theory of Computation course at Selçuk University and is published with the instructor's permission.
