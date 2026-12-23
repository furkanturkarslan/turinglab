"""TuringLab: tek şeritli, çok şeritli ve belirsiz Turing makineleri için simülatör."""

from .multi_tape import MultiTapeRunResult, MultiTapeTM
from .ntm import NondeterministicTM, NTMRunResult
from .tm_engine import Configuration, RunResult, SingleTapeTM

__all__ = [
    "Configuration", "MultiTapeRunResult", "MultiTapeTM", "NTMRunResult",
    "NondeterministicTM", "RunResult", "SingleTapeTM",
]
__version__ = "1.0.0"
