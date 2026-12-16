"""Deterministic SVG preview of a widget spec.

This is an approximation of the SwiftUI rendering, not a pixel-exact copy.
"""

from __future__ import annotations

import math
from typing import Any
from xml.sax.saxutils import escape, quoteattr

from droplet_api.bindings import apply, resolve
from droplet_api.hydration import State, Units, progress
from droplet_api.palette import resolve_color

STATES: dict[str, State] = {
    "empty": State(0, 2450, 0, 0),
    "half": State(1225, 2450, 2, 5),
    "done": State(2450, 2450, 7, 10),
}
SIZES = {"small": (170.0, 170.0), "medium": (364.0, 170.0), "large": (364.0, 382.0)}
TEXT_PX = {"title": 22.0, "headline": 17.0, "body": 14.0, "caption": 11.0, "number": 34.0}
PAD = 14.0
RING_SIZE = 96.0

GLYPHS: dict[str, str] = {
    "drop": "M12 2 C12 2 5 10 5 15 A7 7 0 0 0 19 15 C19 10 12 2 12 2 Z",
    "flame.fill": "M12 2 C13 7 18 9 18 15 A6 6 0 0 1 6 15 C6 12 8 10 9 8 C10 10 11 10 12 2 Z",
    "star.fill": "M12 2 L15 9 L22 9.5 L16.5 14 L18.5 21 L12 17 L5.5 21 L7.5 14 L2 9.5 L9 9 Z",
    "checkmark.circle.fill": "M12 2 A10 10 0 1 0 12.01 2 Z",
    "plus.circle.fill": "M12 2 A10 10 0 1 0 12.01 2 Z",
    "cup.and.saucer.fill": "M4 6 H17 V14 A4 4 0 0 1 13 18 H8 A4 4 0 0 1 4 14 Z M2 21 H20 V22 H2 Z",
    "figure.walk": "M13 3 A2 2 0 1 1 12.99 3 Z M11 8 L15 8 L17 14 L15 15 L14 12 L13 21 L11 21 L11 15 L9 21 L7 20 L10 8 Z",
    "heart.fill": "M12 21 C3 14 2 9 5 6 C8 3 11 5 12 7 C13 5 16 3 19 6 C22 9 21 14 12 21 Z",
    "sun.max.fill": "M12 6 A6 6 0 1 0 12.01 6 Z M11 0 H13 V4 H11 Z M11 20 H13 V24 H11 Z",
    "moon.fill": "M20 14 A9 9 0 1 1 10 4 A7 7 0 0 0 20 14 Z",
    "bolt.fill": "M13 2 L5 13 H11 L10 22 L19 10 H13 Z",
}
GLYPHS["drop.fill"] = GLYPHS["drop"]

Measure = tuple[float, float, bool, bool]


def _num(value: float) -> str:
    return f"{value:.2f}"


class _Renderer:
    def __init__(self, values: dict[str, str], prog: float, theme: str) -> None:
        self.values = values
        self.prog = prog
        self.theme = theme
        self.parts: list[str] = []

    def color(self, node: dict[str, Any], key: str, default: str) -> str:
        return resolve_color(str(node.get(key, default)), self.theme)

    def value(self, node: dict[str, Any]) -> float:
        v = node["value"]
        return self.prog if v == "progress" else float(v)

    def text_of(self, node: dict[str, Any]) -> str:
        return apply(str(node["text"]), self.values)

    def measure(self, node: dict[str, Any], avail_w: float) -> Measure:
        kind = node["type"]
        if kind == "text":
            px = TEXT_PX[node.get("style", "body")]
            return (len(self.text_of(node)) * px * 0.58, px * 1.25, False, False)
        if kind == "ring":
            return (RING_SIZE, RING_SIZE, False, False)
        if kind == "bar":
            return (0.0, float(node.get("height", 12)), True, False)
        if kind == "icon":
            size = float(node.get("size", 20))
            return (size, size, False, False)
        if kind == "spacer":
            return (0.0, 0.0, True, True)
        if kind == "button":
            cw, ch, fw, fh = self.measure(node["child"], avail_w)
            return (cw + 16, ch + 10, fw, fh)
        sizes = [self.measure(c, avail_w) for c in node["children"]]
        gap = float(node.get("spacing", 8)) * max(0, len(sizes) - 1)
        fw, fh = any(s[2] for s in sizes), any(s[3] for s in sizes)
        if kind == "vstack":
            return (max(s[0] for s in sizes), sum(s[1] for s in sizes) + gap, fw, fh)
        return (sum(s[0] for s in sizes) + gap, max(s[1] for s in sizes), fw, fh)

    def draw(self, node: dict[str, Any], x: float, y: float, w: float, h: float) -> None:
        kind = node["type"]
        out = self.parts
        if kind == "text":
            px = TEXT_PX[node.get("style", "body")]
            weight = {"regular": 400, "medium": 500, "bold": 700}[node.get("weight", "regular")]
            if node.get("style") == "number":
                weight = max(weight, 600)
            out.append(
                f'<text x="{_num(x)}" y="{_num(y + px)}" font-size="{_num(px)}" font-weight="{weight}" '
                f'font-family="Helvetica, Arial, sans-serif" fill="{self.color(node, "color", "primary")}">'
                f"{escape(self.text_of(node))}</text>"
            )
        elif kind == "ring":
            self.draw_ring(node, x, y, w, h)
        elif kind == "bar":
            height = float(node.get("height", 12))
            top = y + (h - height) / 2
            r = height / 2
            out.append(
                f'<rect x="{_num(x)}" y="{_num(top)}" width="{_num(w)}" height="{_num(height)}" '
                f'rx="{_num(r)}" fill="{self.color(node, "track", "track")}"/>'
            )
            fill = max(0.0, min(1.0, self.value(node))) * w
            if fill > 0:
                out.append(
                    f'<rect x="{_num(x)}" y="{_num(top)}" width="{_num(fill)}" height="{_num(height)}" '
                    f'rx="{_num(r)}" fill="{self.color(node, "color", "water")}"/>'
                )
        elif kind == "icon":
            size = float(node.get("size", 20))
            label = quoteattr(str(node["symbol"]))
            out.append(
                f'<g role="img" aria-label={label} transform="translate({_num(x)} {_num(y)}) '
                f'scale({_num(size / 24)})"><path d="{GLYPHS[node["symbol"]]}" '
                f'fill="{self.color(node, "color", "primary")}"/></g>'
            )
        elif kind == "button":
            label = quoteattr(str(node["action"]))
            out.append(
                f'<g role="button" aria-label={label}><rect x="{_num(x)}" y="{_num(y)}" width="{_num(w)}" '
                f'height="{_num(h)}" rx="8" fill="none" stroke="{resolve_color("track", self.theme)}"/>'
            )
            self.draw_centered(node["child"], x + 8, y + 5, w - 16, h - 10)
            out.append("</g>")
        elif kind in ("vstack", "hstack"):
            self.draw_stack(node, x, y, w, h)

    def draw_centered(self, node: dict[str, Any], x: float, y: float, w: float, h: float) -> None:
        mw, mh, fw, fh = self.measure(node, w)
        cw = w if fw else min(mw, w)
        ch = h if fh else min(mh, h)
        self.draw(node, x + (w - cw) / 2, y + (h - ch) / 2, cw, ch)

    def draw_ring(self, node: dict[str, Any], x: float, y: float, w: float, h: float) -> None:
        thick = float(node.get("thickness", 10))
        cx, cy = x + w / 2, y + h / 2
        r = RING_SIZE / 2 - thick / 2
        out = self.parts
        out.append(
            f'<circle cx="{_num(cx)}" cy="{_num(cy)}" r="{_num(r)}" fill="none" '
            f'stroke="{self.color(node, "track", "track")}" stroke-width="{_num(thick)}"/>'
        )
        p = max(0.0, min(1.0, self.value(node)))
        stroke = self.color(node, "color", "water")
        if p >= 1.0:
            out.append(
                f'<circle cx="{_num(cx)}" cy="{_num(cy)}" r="{_num(r)}" fill="none" '
                f'stroke="{stroke}" stroke-width="{_num(thick)}"/>'
            )
        elif p > 0:
            angle = p * 2 * math.pi
            ex, ey = cx + r * math.sin(angle), cy - r * math.cos(angle)
            large = 1 if p > 0.5 else 0
            out.append(
                f'<path d="M{_num(cx)} {_num(cy - r)} A{_num(r)} {_num(r)} 0 {large} 1 {_num(ex)} {_num(ey)}" '
                f'fill="none" stroke="{stroke}" stroke-width="{_num(thick)}" stroke-linecap="round"/>'
            )
        if "child" in node:
            inner = RING_SIZE - 2 * thick
            self.draw_centered(node["child"], cx - inner / 2, cy - inner / 2, inner, inner)

    def draw_stack(self, node: dict[str, Any], x: float, y: float, w: float, h: float) -> None:
        vertical = node["type"] == "vstack"
        kids = node["children"]
        sizes = [self.measure(c, w) for c in kids]
        gap = float(node.get("spacing", 8))
        main_total = sum(s[1] if vertical else s[0] for s in sizes) + gap * (len(kids) - 1)
        flex = [s[3] if vertical else s[2] for s in sizes]
        spare = max(0.0, (h if vertical else w) - main_total)
        share = spare / sum(flex) if any(flex) else 0.0
        align = node.get("align", "leading" if vertical else "center")
        pos = y if vertical else x
        for child, (mw, mh, fw, fh), is_flex in zip(kids, sizes, flex, strict=True):
            main = (mh if vertical else mw) + (share if is_flex else 0.0)
            if vertical:
                cw = w if fw else min(mw, w)
                offset = {"leading": 0.0, "center": (w - cw) / 2, "trailing": w - cw}[align]
                self.draw(child, x + offset, pos, cw, main)
            else:
                ch = h if fh else min(mh, h)
                self.draw(child, pos, y + (h - ch) / 2, main, ch)
            pos += main + gap


def render_svg(
    spec: dict[str, Any], state_name: str = "half", units: Units = "metric", theme: str = "light"
) -> str:
    """Render a valid spec to an SVG string; identical input gives identical output.

    Args:
        spec: A spec that passed validation.
        state_name: "empty", "half" or "done".
        units: "metric" or "imperial".
        theme: "light" or "dark".
    """
    state = STATES[state_name]
    width, height = SIZES[spec["family"]]
    r = _Renderer(resolve(state, units), progress(state.intake_ml, state.goal_ml), theme)
    bg = resolve_color(spec["background"], theme)
    root = spec["root"]
    r.draw_centered(root, PAD, PAD, width - 2 * PAD, height - 2 * PAD)
    title = escape(f"{spec['name']} ({state_name}, {theme})")
    desc = escape(
        "Approximate preview of a WidgetEz widget spec, not a pixel-exact SwiftUI rendering. "
        f"Family {spec['family']}, intake {r.values['intake']} of {r.values['goal']}."
    )
    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{_num(width)}" height="{_num(height)}" '
        f'viewBox="0 0 {_num(width)} {_num(height)}" role="img">'
        f"<title>{title}</title><desc>{desc}</desc>"
        f'<rect width="{_num(width)}" height="{_num(height)}" rx="20" fill="{bg}"/>'
    )
    return head + "".join(r.parts) + "</svg>\n"
