"""Tek şeritli, belirlenimci (deterministic) Turing makinesi motoru."""

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

from ._common import MOVES, Tape, check_move, load_yaml, require, tape_bounds, tape_to_string


@dataclass
class Configuration:
    """Makinenin tek bir andaki hali."""

    state: str
    tape: str
    head_position: int  # tape içindeki konum


@dataclass
class RunResult:
    """Bir çalıştırmanın sonucu. reason: accept, reject, no_transition ya da timeout."""

    accepted: bool
    reason: str
    final_tape: str
    steps: int
    history: List[Configuration]


class SingleTapeTM:
    """YAML ile tanımlanan tek şeritli Turing makinesi. Şerit iki yöne de sınırsızdır."""

    def __init__(self, config_data: Dict[str, Any]):
        require(config_data, "start_state", "states")
        self.name = config_data.get("name", "unnamed")
        self.description = config_data.get("description", "")
        self.states = set(config_data["states"])
        self.blank = str(config_data.get("blank", "B"))
        self.start_state = config_data["start_state"]
        self.accept_states = set(config_data.get("accept_states") or [])
        self.reject_states = set(config_data.get("reject_states") or [])

        # (durum, okunan) -> (yeni durum, yazılan, hareket): geçişi O(1) sürede bulur
        self.transitions: Dict[Tuple[str, str], Tuple[str, str, str]] = {}
        for t in config_data.get("transitions") or []:
            try:
                key = (t["state"], str(t["read"]))
                rule = (t["next"], str(t["write"]), check_move(t["move"]))
            except (KeyError, TypeError) as e:
                raise ValueError(f"Eksik geçiş kuralı: {t}") from e
            if key in self.transitions:
                raise ValueError(f"Aynı durum ve sembol için iki kural var: {key}")
            self.transitions[key] = rule

        used = {self.start_state} | self.accept_states | self.reject_states
        used |= {s for s, _ in self.transitions} | {r[0] for r in self.transitions.values()}
        if used - self.states:
            raise ValueError(f"states listesinde olmayan durum: {', '.join(sorted(used - self.states))}")

    @classmethod
    def from_yaml(cls, file_path: str) -> "SingleTapeTM":
        """Makineyi YAML dosyasından yükler. Hatalı dosyada ValueError fırlatır."""
        return cls(load_yaml(file_path))

    def run(self, input_string: str, max_steps: int = 1000, verbose: bool = False) -> RunResult:
        """Makineyi çalıştırır ve her adımı history listesine kaydeder."""
        # Seyrek (sparse) şerit: yalnızca yazılan hücreler tutulur, negatif konumlar da geçerlidir
        tape: Tape = dict(enumerate(input_string))
        head, state, step = 0, self.start_state, 0
        history: List[Configuration] = []

        while True:
            low, high = tape_bounds(tape, head)
            text = tape_to_string(tape, low, high, self.blank)
            position = head - low
            history.append(Configuration(state, text, position))
            rule = self.transitions.get((state, text[position]))

            if verbose:
                marked = f"{text[:position]}[{text[position]}]{text[position + 1:]}"
                print(f"Adım {step} | Durum: {state} | Şerit: {marked} | Hareket: {rule[2] if rule else '-'}")

            if state in self.accept_states:
                reason = "accept"
            elif state in self.reject_states:
                reason = "reject"
            elif rule is None:
                reason = "no_transition"
            elif step >= max_steps:
                reason = "timeout"
            else:
                state, tape[head], move = rule
                head += MOVES[move]
                step += 1
                continue
            return RunResult(reason == "accept", reason, text, step, history)
