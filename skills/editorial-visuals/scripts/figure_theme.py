"""Reusable 2992 px Matplotlib Editorial Design System for Course Kit.

Portable import snippet (resolves global, workspace-plugin, or repo-root installs):
    import sys
    from pathlib import Path
    _roots = [Path.cwd(), *Path(__file__).resolve().parents]
    _found = next(
        (
            cand
            for base in _roots
            for cand in (
                base / ".agents/skills/editorial-visuals/scripts",
                base / ".claude/skills/editorial-visuals/scripts",
                base / ".agents/plugins/course-kit/skills/editorial-visuals/scripts",
                base / "course-kit/skills/editorial-visuals/scripts",
            )
            if cand.exists()
        ),
        Path.home() / ".gemini/config/plugins/course-kit/skills/editorial-visuals/scripts",
    )
    if _found.exists():
        sys.path.insert(0, str(_found.resolve()))
    from figure_theme import (
        INK, SUB, BLUE, BLUE_BG, BLUE_BD, GREEN, GREEN_BG, GREEN_BD,
        AMBER, AMBER_BG, AMBER_BD, CORAL, CORAL_BG, CORAL_BD,
        apply_editorial_theme, create_canvas, draw_header,
        draw_card, draw_badge, connect_points, save_editorial_figure,
    )
"""

from __future__ import annotations

import struct
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

# Typography & Neutral Surfaces
INK = "#111827"
CHARCOAL = "#1F2937"
SUB = "#4B5563"
MUTED = "#6B7280"
SLATE = "#334155"
BORDER = "#CBD5E1"
LIGHT_BG = "#F8FAFC"
HEADER_BG = "#F1F5F9"

# Semantic Accent Tokens
BLUE = "#0B66C3"
BLUE_BG = "#EFF6FF"
BLUE_BD = "#93C5FD"

GREEN = "#15803D"
GREEN_BG = "#F0FDF4"
GREEN_BD = "#86EFAC"

AMBER = "#B45309"
AMBER_SOLID = "#D97706"
AMBER_BG = "#FFFBEB"
AMBER_BD = "#FCD34D"

CORAL = "#C83E1D"
CORAL_BG = "#FEF2F2"
CORAL_BD = "#FCA5A5"


def apply_editorial_theme() -> None:
    """Configure clean sans-serif editorial defaults and prevent tight-bbox width cropping."""
    plt.rcParams["font.sans-serif"] = ["Arial", "Helvetica Neue", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["figure.facecolor"] = "white"
    plt.rcParams["axes.facecolor"] = "white"
    plt.rcParams["savefig.bbox"] = "standard"


def create_canvas(height: float = 6.2, width_in: float = 13.6, dpi: int = 220):
    """Create a normalized [0, 1] x [0, 1] borderless canvas (13.6 * 220 = 2992 px wide)."""
    apply_editorial_theme()
    fig, ax = plt.subplots(figsize=(width_in, height), dpi=dpi)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    return fig, ax


def draw_header(ax, title: str, subtitle: str, x: float = 0.035, y_title: float = 0.948) -> None:
    """Render standardized top-left editorial title and 1-line takeaway subtitle."""
    ax.text(x, y_title, title, fontsize=18.5, fontweight="bold", color=INK, va="top")
    ax.text(x, y_title - 0.056, subtitle, fontsize=11.2, color=SUB, va="top")


def draw_card(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    bg: str = "#FFFFFF",
    bd: str = BORDER,
    lw: float = 1.25,
    radius: float = 0.013,
    accent: str | None = None,
    accent_w: float = 0.0065,
    ls: str = "-",
) -> FancyBboxPatch:
    """Draw a rounded card with an optional cleanly inset left vertical accent bar."""
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=bg,
        edgecolor=bd,
        linewidth=lw,
        linestyle=ls,
        zorder=2,
    )
    ax.add_patch(patch)
    if accent:
        inset = min(radius * 0.85, h * 0.16)
        bar = FancyBboxPatch(
            (x + 0.0025, y + inset),
            accent_w,
            max(h - 2 * inset, 0.01),
            boxstyle=f"round,pad=0,rounding_size={accent_w * 0.45}",
            facecolor=accent,
            edgecolor="none",
            zorder=3,
        )
        ax.add_patch(bar)
    return patch


def draw_badge(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    fg: str = BLUE,
    bg: str = BLUE_BG,
    bd: str = BLUE_BD,
    fontsize: float = 7.8,
) -> None:
    """Draw a compact pill tag centered on (x + w/2, y + h/2)."""
    draw_card(ax, x, y, w, h, bg=bg, bd=bd, lw=0.9, radius=min(h * 0.35, 0.009))
    ax.text(x + w / 2, y + h / 2, label, fontsize=fontsize, fontweight="bold", color=fg, ha="center", va="center", zorder=4)


def connect_points(
    ax,
    xy_start: tuple[float, float],
    xy_end: tuple[float, float],
    color: str = SLATE,
    lw: float = 1.6,
    style: str = "-|>",
    rad: float = 0.0,
    ls: str = "-",
    mutation_scale: float = 13,
) -> FancyArrowPatch:
    """Draw a clean vector connector arrow between two normalized canvas points."""
    arrow = FancyArrowPatch(
        xy_start,
        xy_end,
        arrowstyle=style,
        connectionstyle=f"arc3,rad={rad}",
        color=color,
        linewidth=lw,
        linestyle=ls,
        mutation_scale=mutation_scale,
        zorder=4,
    )
    ax.add_patch(arrow)
    return arrow


def read_png_dimensions(png_path: Path) -> tuple[int, int]:
    """Read (width, height) from a PNG file's binary IHDR chunk without external dependencies."""
    with png_path.open("rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{png_path} is not a valid PNG file")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def save_editorial_figure(fig, out_path: str | Path, expected_width_px: int = 2992, dpi: int = 220) -> tuple[int, int]:
    """Save figure at exact fixed pixel width (forcing bbox_inches=None) and assert PNG width."""
    dest = Path(out_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest, dpi=dpi, facecolor="white", bbox_inches=None)
    plt.close(fig)
    w, h = read_png_dimensions(dest)
    if w != expected_width_px:
        raise AssertionError(f"{dest}: expected width {expected_width_px} px, got {w} px")
    return w, h
