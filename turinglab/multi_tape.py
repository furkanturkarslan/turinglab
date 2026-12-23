"""k şeritli Turing makinesi motoru. Girdi ilk şeride yazılır, her şeridin kendi kafası vardır."""

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

from ._common import MOVES, Tape, check_move, load_yaml, require, tape_bounds, tape_to_string


@dataclass
class MultiTapeRunResult:
    accepted: bool
    reason: str
    final_tapes: List[str]
    steps: int


class MultiTapeTM:
    def __init__(self, config_data: Dict[str, Any]):
        require(config_data, "start_state", "num_tapes")
        self.name = config_data.get("name", "unnamed")
        self.description = config_data.get("description", "")
        self.k = int(config_data["num_tapes"])
        self.start_state = config_data["start_state"]
        self.accept_states = set(config_data.get("accept_states") or [])
        self.blank = str(config_data.get("blank", "B"))

        self.transitions: Dict[Tuple[str, Tuple[str, ...]], Tuple[str, List[str], List[str]]] = {}
        for t in config_data.get("transitions") or []:
            try:
                read, write = [str(s) for s in t["read"]], [str(s) for s in t["write"]]
                move = [check_move(m) for m in t["move"]]
                key, target = (t["state"], tuple(read)), t["next"]
            except (KeyError, TypeError) as e:
                raise ValueError(f"Eksik geçiş kuralı: {t}") from e
            if not len(read) == len(write) == len(move) == self.k:
                raise ValueError(f"read, write ve move {self.k} elemanlı olmalı: {t}")
            self.transitions[key] = (target, write, move)

    @classmethod
    def from_yaml(cls, file_path: str) -> "MultiTapeTM":
        return cls(load_yaml(file_path))

    def run(self, input_string: str, max_steps: int = 1000) -> MultiTapeRunResult:
        tapes: List[Tape] = [dict(enumerate(input_string))] + [{} for _ in range(self.k - 1)]
        heads, state, step = [0] * self.k, self.start_state, 0

        while True:
            symbols = tuple(t.get(h, self.blank) for t, h in zip(tapes, heads))
            rule = self.transitions.get((state, symbols))
            if state in self.accept_states:
                reason = "accept"
            elif rule is None:
                reason = "no_transition"
            elif step >= max_steps:
                reason = "timeout"
            else:
                state, writes, moves = rule
                for i in range(self.k):
                    tapes[i][heads[i]] = writes[i]
                    heads[i] += MOVES[moves[i]]
                step += 1
                continue
            final = [tape_to_string(t, *tape_bounds(t, h), self.blank) for t, h in zip(tapes, heads)]
            return MultiTapeRunResult(reason == "accept", reason, final, step)
