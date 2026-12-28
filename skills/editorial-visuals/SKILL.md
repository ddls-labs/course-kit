---
name: editorial-visuals
description: >-
  Design, render, and verify crisp 2992 px editorial diagrams and data charts for technical courses using a unified Matplotlib design system (rounded cards, semantic color hierarchy, clean vector connectors, zero label overlaps, and verbatim-matched bold "How to read" captions). Use whenever creating, redesigning, or auditing lesson figures.
---

# Editorial Visuals Studio (`2992 px` Standard)

A junior or career switcher should look at a lesson diagram for **2 seconds** and think *"Aha – I see the mechanism immediately"*, never *"What is this messy flowchart?"*

---

## 1. Non-Negotiable Visual Engineering Rules

1. **Uniform `2992 px` Width Across the Entire Course:**
   - Always render Matplotlib canvases at `figsize=(13.6, H)` and `dpi=220` **without** `bbox_inches="tight"` (`13.6 * 220 = 2992 px` exact width; pick `H` between `5.2` and `7.2`). Uniform pixel width prevents jarring font-size jumps between figures on LMS pages.
   - Import the ready-to-use primitives in [figure_theme.py](./scripts/figure_theme.py) (`apply_editorial_theme`, `create_canvas`, `draw_header`, `draw_card`, `draw_badge`, `connect_points`, `save_editorial_figure`).
2. **Semantic 4-Color Hierarchy on Clean White Canvas:**
   - **Blue (`#0B66C3` / `#EFF6FF`):** Neutral architecture, primary inputs, baseline cohort, standard flow.
   - **Green (`#15803D` / `#F0FDF4`):** Verified/improved pipeline, rescued true signal, passing contract gate.
   - **Amber (`#B45309` / `#FFFBEB`):** Caution, messy external feed, calibration shift, sensitivity check.
   - **Coral (`#C83E1D` / `#FEF2F2`):** Broken anti-pattern, leakage trap, prompt injection, silent production bug.
3. **Zero Visual Clutter or Pixel Defects:**
   - Never type raw ASCII arrows (`->`, `-->`) inside card labels; draw proper vector `FancyArrowPatch` connectors via `connect_points(...)` and verify arrow directions (e.g., downward `A -> B -> C` vs. upward).
   - Never use `plt.Circle` on unequal-aspect `[0, 1] x [0, 1]` axes where circles squash into ovals – either use rounded pill badges (`draw_badge`) or set `ax.set_aspect("equal")` on sub-axes.
   - When plotting real curves, histograms, or confidence intervals, compute coordinates directly from `data/raw/` inside the generator script so chart numbers and lesson text never diverge.
   - Leave generous breathing room around dashed reference lines, axis spines, and multi-line text so zero glyphs touch borders or curves.
4. **Mandatory High-Res Self-Inspection + `**How to read...:**` Guide:**
   - After generating any `.png`, **always** visually inspect the rendered image at high resolution. Fix every overlap or cramped margin immediately and re-inspect.
   - Follow **100% of figures** in Markdown immediately with a bold **`**How to read...:**`** guide paragraph whose numbers and labels match the PNG verbatim.

---

## 2. Running the Cross-Platform Figure Verifier

Run [check_figures.py](./scripts/check_figures.py) (zero external dependencies – inspects PNG `IHDR` binary headers directly on macOS, Linux, and Windows) to verify pixel widths, missing files, orphan PNGs, and bold captions across all lessons:

```bash
course-kit figures --repo-root .
```
