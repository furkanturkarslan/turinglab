"""Belirsiz (nondeterministic) Turing makinesi motoru.

Hesaplama ağacı genişlik öncelikli (BFS) gezilir. Derinlik öncelikli arama, sonsuza giden
bir dala takılıp kabul eden başka bir dalı hiç göremeyebilirdi.
"""

from collections import deque
from dataclasses import dataclass, field
from typing import Any, Dict, List, Tuple

from ._common import MOVES, check_move, load_yaml, require


@dataclass
class NTMRunResult:
    """reason: accept, exhausted (bütün dallar bitti), depth_limit ya da branch_limit."""

    accepted: bool
    reason: str
    accepting_path: List[str] = field(default_factory=list)  # en kısa kabul yolundaki durumlar
    explored: int = 0


class NondeterministicTM:
    def __init__(self, data: Dict[str, Any]):
        require(data, "start_state")
        self.name = data.get("name", "unnamed")
        self.description = data.get("description", "")
        self.start_state = data["start_state"]
        self.accept_states = set(data.get("accept_states") or [])
        self.blank = str(data.get("blank", "B"))
        self.transitions: Dict[Tuple[str, str], List[Tuple[str, str, str]]] = {}
        for t in data.get("transitions") or []:
            try:
                rules = [(c["next"], str(c["write"]), check_move(c["move"])) for c in t["choices"]]
                self.transitions.setdefault((t["state"], str(t["read"])), []).extend(rules)
            except (KeyError, TypeError) as e:
                raise ValueError(f"Eksik geçiş kuralı: {t}") from e

    @classmethod
    def from_yaml(cls, path: str) -> "NondeterministicTM":
        return cls(load_yaml(path))

    def run(self, input_str: str, max_depth: int = 50, max_branches: int = 1000) -> NTMRunResult:
        queue = deque([(self.start_state, dict(enumerate(input_str)), 0, [self.start_state])])
        branches = explored = 0
        cut = False

        while queue:
            state, tape, head, path = queue.popleft()
            explored += 1
            if state in self.accept_states:
                return NTMRunResult(True, "accept", path, explored)
            choices = self.transitions.get((state, tape.get(head, self.blank)), [])
            if choices and len(path) > max_depth:
                cut = True
                continue
            for target, write, move in choices:
                branches += 1
                if branches > max_branches:
                    return NTMRunResult(False, "branch_limit", [], explored)
                queue.append((target, {**tape, head: write}, head + MOVES[move], path + [target]))

        return NTMRunResult(False, "depth_limit" if cut else "exhausted", [], explored)
