"""Aynı işi (kopyalama) yapan iki makineyi çalıştırıp gerçek adım sayılarını grafiğe döker."""

import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from turinglab import MultiTapeTM, SingleTapeTM  # noqa: E402

single = SingleTapeTM.from_yaml(os.path.join(ROOT, "machines", "string_copy.yaml"))
multi = MultiTapeTM.from_yaml(os.path.join(ROOT, "machines", "multi_tape_copy.yaml"))
lengths = list(range(0, 51, 5))
single_steps = [single.run("ab" * (n // 2) + "a" * (n % 2), 100_000).steps for n in lengths]
multi_steps = [multi.run("01" * (n // 2) + "0" * (n % 2), 100_000).steps for n in lengths]
for row in zip(lengths, single_steps, multi_steps):
    print("n=%d  single=%d  multi=%d" % row)

fig, ax = plt.subplots(figsize=(8, 4.2), dpi=130)
for steps, label, color, dy in ((single_steps, "Single tape", "#16324f", -4), (multi_steps, "3 tapes", "#d97706", 7)):
    ax.plot(lengths, steps, color=color, lw=2.4, marker="o", ms=5)
    ax.annotate(f"{label}: {steps[-1]:,} steps", (lengths[-1], steps[-1]), (-12, dy), textcoords="offset points", ha="right", color=color, weight="bold")
ax.set(xlabel="Input length (n)", ylabel="Steps", title="Copying a string: measured steps")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(os.path.join(ROOT, "docs", "comparison.png"))
