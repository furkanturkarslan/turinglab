"""Komut satırı: python -m turinglab machines/unary_to_binary.yaml 11111 --verbose"""

import argparse
import sys

from ._common import load_yaml
from .multi_tape import MultiTapeTM
from .ntm import NondeterministicTM
from .tm_engine import SingleTapeTM


def main() -> int:
    p = argparse.ArgumentParser(prog="turinglab", description="Turing machine simulator")
    p.add_argument("machine", help="machine definition (YAML)")
    p.add_argument("input", nargs="?", default="", help="input string (default: empty)")
    p.add_argument("--max-steps", type=int, default=10000)
    p.add_argument("--verbose", action="store_true", help="print every step (single-tape only)")
    p.add_argument("--gif", metavar="FILE", help="save the run as a GIF (single-tape only)")
    a = p.parse_args()

    try:
        data = load_yaml(a.machine)
        if any("choices" in t for t in data.get("transitions") or []):
            result = NondeterministicTM(data).run(a.input)
            detail = "path: " + " -> ".join(result.accepting_path) if result.accepted else ""
        elif "num_tapes" in data:
            result = MultiTapeTM(data).run(a.input, a.max_steps)
            detail = "\n".join(f"tape {i}: {t}" for i, t in enumerate(result.final_tapes, 1)) + f"\nsteps: {result.steps}"
        else:
            result = SingleTapeTM(data).run(a.input, a.max_steps, a.verbose)
            detail = f"tape: {result.final_tape.strip(str(data.get('blank', 'B')))}\nsteps: {result.steps}"
            if a.gif:
                from .visualizer import save_gif

                save_gif(result, a.gif, f"{data.get('name', '')}  input: {a.input}")
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(f"{'ACCEPTED' if result.accepted else 'REJECTED'} ({result.reason})")
    if detail:
        print(detail)
    return 0 if result.accepted else 1


if __name__ == "__main__":
    sys.exit(main())
