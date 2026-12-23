"""Bir çalıştırmanın adımlarını PNG karelerine ya da GIF animasyonuna çevirir."""

import os
from typing import List, Optional

from PIL import Image, ImageDraw, ImageFont

from .tm_engine import RunResult

CELL, WIDTH, HEIGHT, S = 56, 840, 236, 2  # S: kenarlar pürüzsüz olsun diye iki kat büyük çizim
BG, PAPER, INK, MUTED = "#16324f", "#f4efe2", "#16324f", "#9fb6cc"
HEAD, GOOD, BAD = "#ffb627", "#7ddf9a", "#ff8a7a"


def _font(size: int) -> ImageFont.ImageFont:
    return ImageFont.load_default(size * S)


def _draw(result: RunResult, index: int, title: str) -> Image.Image:
    config, last = result.history[index], index == len(result.history) - 1
    img = Image.new("RGB", (WIDTH * S, HEIGHT * S), BG)
    d = ImageDraw.Draw(img)
    d.text((28 * S, 20 * S), title, font=_font(20), fill="white")
    d.text(((WIDTH - 28) * S, 23 * S), f"step {index} / {result.steps}", font=_font(16), fill=MUTED, anchor="ra")

    # Kafa hep ortada durur, altından şerit kayar
    center, top = WIDTH // 2, 92
    for offset in range(-WIDTH // CELL, WIDTH // CELL + 1):
        i = config.head_position + offset
        symbol = config.tape[i] if 0 <= i < len(config.tape) else ""
        x = center - CELL // 2 + offset * CELL
        is_head = offset == 0
        d.rectangle([x * S, top * S, (x + CELL) * S, (top + CELL) * S], fill=HEAD if is_head else PAPER, outline=BG, width=2 * S)
        if symbol:
            d.text(((x + CELL / 2) * S, (top + CELL / 2) * S), symbol, font=_font(26), fill=INK, anchor="mm")
    d.polygon([((center - 11) * S, 72 * S), ((center + 11) * S, 72 * S), (center * S, 87 * S)], fill=HEAD)

    label, color = f"state: {config.state}", "white"
    if last:
        label, color = f"{config.state}  ({result.reason})", GOOD if result.accepted else BAD
    d.text((center * S, 188 * S), label, font=_font(20), fill=color, anchor="mm")
    return img.resize((WIDTH, HEIGHT), Image.LANCZOS)


def save_frames(result: RunResult, output_dir: str, title: str = "", limit: Optional[int] = None) -> List[str]:
    """Her adımı ayrı bir PNG olarak kaydeder ve dosya yollarını döndürür."""
    os.makedirs(output_dir, exist_ok=True)
    paths = []
    for i in range(len(result.history[:limit])):
        paths.append(os.path.join(output_dir, f"frame_{i:03}.png"))
        _draw(result, i, title).save(paths[-1])
    return paths


def save_gif(result: RunResult, path: str, title: str = "", ms: int = 260) -> str:
    """Çalıştırmayı GIF animasyonu olarak kaydeder."""
    frames = [_draw(result, i, title).quantize(64) for i in range(len(result.history))]
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=[ms] * (len(frames) - 1) + [2200], loop=0)
    return path
