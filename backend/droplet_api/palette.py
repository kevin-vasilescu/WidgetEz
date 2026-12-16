"""Token palettes for the preview renderer and the WCAG contrast check."""

from __future__ import annotations

PALETTES: dict[str, dict[str, str]] = {
    "light": {
        "background": "#FFFFFF", "surface": "#F3F4F6", "primary": "#111827",
        "secondary": "#4B5563", "accent": "#1D4ED8", "water": "#0369A1",
        "success": "#15803D", "warning": "#B45309", "track": "#D1D5DB",
    },
    "dark": {
        "background": "#0B1220", "surface": "#1F2937", "primary": "#F9FAFB",
        "secondary": "#D1D5DB", "accent": "#93C5FD", "water": "#7DD3FC",
        "success": "#86EFAC", "warning": "#FCD34D", "track": "#4B5563",
    },
}


def resolve_color(value: str, theme: str) -> str:
    """Return a #RRGGBB string for a token or a hex color."""
    return PALETTES[theme].get(value, value).upper()


def _channel(value: int) -> float:
    s = value / 255
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def luminance(color: str) -> float:
    """WCAG relative luminance of a #RRGGBB color."""
    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio between two #RRGGBB colors."""
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)
