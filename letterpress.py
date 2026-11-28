"""문자 안에 문자를 찍는 조판기. 색이 있는 픽셀은 인쇄한 ASCII 활자에서 온다."""
from __future__ import annotations

from functools import lru_cache
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


@lru_cache(maxsize=24)
def _font_face(style: str) -> tuple[str, int]:
    """Resolve an installed face; locate the Korean face of regional TTCs."""
    if style not in ("serif", "sans", "serif-bold", "sans-bold", "italic"):
        raise ValueError(f"Unknown type style: {style}")
    kind = style.split("-")[0]
    bold = style.endswith("-bold")
    env_var = "EMBRACE_" + kind.upper()
    override = os.environ.get(env_var)
    weight = "Bold" if bold else "Regular"
    if override:
        candidates = [Path(override).expanduser()]
    elif kind == "italic":
        candidates = [
            Path("/usr/share/fonts/opentype/urw-base35/P052-Italic.otf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"),
            Path("C:/Windows/Fonts/georgiai.ttf"),
            Path("/System/Library/Fonts/Supplemental/Georgia Italic.ttf"),
        ]
    else:
        serif = kind == "serif"
        family = "NotoSerifCJK" if serif else "NotoSansCJK"
        windows = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        candidates = [
            Path(f"/usr/share/fonts/opentype/noto/{family}-{weight}.ttc"),
            Path(f"/usr/share/fonts/google-noto-cjk/{family}-{weight}.ttc"),
            windows / ("batang.ttc" if serif else ("malgunbd.ttf" if bold else "malgun.ttf")),
            Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"),
            Path("/System/Library/Fonts/Supplemental/AppleGothic.ttf"),
        ]
    for candidate in candidates:
        if not candidate.is_file():
            continue
        if candidate.suffix.lower() in {".ttc", ".otc"}:
            for index in range(24):
                try:
                    family_name, _ = ImageFont.truetype(str(candidate), 16, index=index).getname()
                except OSError:
                    break
                if family_name.endswith(" KR"):
                    return str(candidate), index
        return str(candidate), 0
    raise OSError(
        f"Install the Noto CJK fonts or set {env_var} to a local font path. "
        f"Could not resolve the {style!r} typeface."
    )


@lru_cache(maxsize=48)
def _font(size: int, style: str) -> ImageFont.FreeTypeFont:
    path, index = _font_face(style)
    return ImageFont.truetype(path, size, index=index)


@lru_cache(maxsize=96)
def render_text_mask(text: str, size: int, style: str = "serif", tracking: float = 0) -> Image.Image:
    """Single line, tightly trimmed ink, mode L. Cached images are read-only to callers."""
    if size <= 0 or not math.isfinite(tracking):
        raise ValueError("Size must be positive and tracking finite")
    if "\n" in text or "\r" in text:
        raise ValueError("Set one line at a time")
    if not text.strip():
        return Image.new("L", (1, 1))
    face = _font(size, style)
    runs = list(text) if tracking else [text]
    positions = []
    boxes = []
    x = 0.0
    for run in runs:
        px = round(x)
        left, top, right, bottom = face.getbbox(run, anchor="ls")
        boxes.append((px + left, top, px + right, bottom))
        positions.append(px)
        x += face.getlength(run) + tracking
    x0 = min(b[0] for b in boxes)
    y0 = min(b[1] for b in boxes)
    x1 = max(b[2] for b in boxes)
    y1 = max(b[3] for b in boxes)
    mask = Image.new("L", (max(1, x1 - x0), max(1, y1 - y0)))
    draw = ImageDraw.Draw(mask)
    for run, px in zip(runs, positions):
        draw.text((px - x0, -y0), run, font=face, anchor="ls", fill=255)
    bounds = mask.getbbox()
    return mask.crop(bounds) if bounds else Image.new("L", (1, 1))


# Five-by-seven letterpress matrices. Every screen is made from these printable
# glyphs, even on machines whose installed monospaced fonts differ.
_MATRICES = {
    " ": ("00000",) * 7,
    ".": ("00000", "00000", "00000", "00000", "00000", "00100", "00100"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "11011", "11111", "11011", "11111", "11000", "01111"),
}


@lru_cache(maxsize=12)
def _typecase(pitch: int) -> np.ndarray:
    stamps = []
    for rows in _MATRICES.values():
        bits = np.array([[int(bit) * 255 for bit in row] for row in rows], dtype=np.uint8)
        stamp = Image.fromarray(bits).resize((pitch, pitch), Image.Resampling.LANCZOS)
        stamps.append(np.asarray(stamp))
    return np.stack(stamps)


@lru_cache(maxsize=96)
def _ascii_ink(text: str, size: int, style: str, tracking: float, pitch: int) -> Image.Image:
    mask = render_text_mask(text, size, style, tracking)
    if not text.strip():
        return mask
    # Latin captions at micro sizes are themselves fully printable ASCII.
    if text.isascii() and text.isprintable() and size <= 36:
        return mask
    pitch = min(pitch, max(2, size // 15))
    pixels = np.asarray(mask)
    height, width = pixels.shape
    padded = np.pad(pixels, ((0, -height % pitch), (0, -width % pitch)))
    ny, nx = padded.shape[0] // pitch, padded.shape[1] // pitch
    cells = padded.reshape(ny, pitch, nx, pitch)
    # A hint of peak coverage retains the thin cross strokes of Korean Myeongjo.
    density = (0.75 * cells.mean(axis=(1, 3)) + 0.25 * cells.max(axis=(1, 3))) / 255
    levels = np.digitize(density, [0.025, 0.09, 0.19, 0.31, 0.48, 0.73])
    stamps = _typecase(pitch)[levels]
    composed = stamps.transpose(0, 2, 1, 3).reshape(ny * pitch, nx * pitch)
    return Image.fromarray(composed).crop((0, 0, width, height))


def typeset_ascii(
    text: str, size: int, color: str | tuple[int, int, int],
    style: str = "serif", tracking: float = 0, pitch: int = 3,
) -> Image.Image:
    """Print a colored line on transparent paper. Pitch is measured in canvas pixels."""
    if not isinstance(pitch, int) or pitch < 2:
        raise ValueError("Pitch must be an integer of at least two pixels")
    alpha = _ascii_ink(text, size, style, tracking, pitch)
    result = Image.new("RGBA", alpha.size, color)
    result.putalpha(alpha)
    return result
