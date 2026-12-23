"""Motorların ortak parçaları: YAML okuma, doğrulama ve şeridi metne çevirme."""

from typing import Any, Dict, Tuple

import yaml

MOVES = {"R": 1, "L": -1, "-": 0}
Tape = Dict[int, str]


def load_yaml(path: str) -> Dict[str, Any]:
    """YAML dosyasını okur. Dosya okunamıyorsa ya da bozuksa ValueError fırlatır."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as e:
        raise ValueError(f"YAML yükleme hatası: {e}") from e
    if not isinstance(data, dict):
        raise ValueError("Geçersiz YAML formatı: dosya boş ya da makine tanımı değil.")
    return data


def require(data: Dict[str, Any], *keys: str) -> None:
    """Zorunlu alanların dolu olduğunu denetler."""
    missing = [k for k in keys if not data.get(k)]
    if missing:
        raise ValueError(f"Geçersiz YAML formatı: eksik alan: {', '.join(missing)}")


def check_move(move: Any) -> str:
    """Kafa hareketinin R, L ya da - olduğunu denetler."""
    if move not in MOVES:
        raise ValueError(f"Geçersiz hareket: {move!r} (R, L ya da - olmalı)")
    return move


def tape_bounds(tape: Tape, head: int) -> Tuple[int, int]:
    """Yazılmış hücreleri ve kafayı içine alan en dar aralık."""
    return min(min(tape, default=head), head), max(max(tape, default=head), head)


def tape_to_string(tape: Tape, low: int, high: int, blank: str) -> str:
    return "".join(tape.get(i, blank) for i in range(low, high + 1))
