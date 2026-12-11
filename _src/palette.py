"""Palette. Source: the brand colours of nine well-known chains (Bitcoin orange, Ethereum periwinkle, IOTA teal, Polkadot pink,
NEO green, a Tron-style alarm red, VeChain sky, Stellar violet, Litecoin silver), assigned to the nine topics by hue only, not by
meaning. Nudged and filtered until the minimum pairwise CIE76 delta-E is at least 30 and each hue holds 3:1 on the night ground.
Light-ground ink variants are darkened until they hold 4.5:1 on the paper. check.py recomputes all of it."""
import math

NIGHT, NIGHT2, PAPER, INK = "#0a0e17", "#121826", "#f6f4ee", "#121722"
HUES = {"bitcoin": "#F7931A", "ethereum": "#6F86F0", "consensus": "#00E0CA", "scaling": "#E6007A", "privacy": "#58BF00",
        "security": "#FF3B4A", "platforms": "#15BDFF", "industry": "#9B5CFF", "foundations": "#A6A9AA"}
SIGNAL = "#FFFFFF"

def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
def hexof(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(x))) for x in c)
def lum(h):
    r, g, b = (_lin(x) for x in rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b
def contrast(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True)
    return (x + 0.05) / (y + 0.05)
def lab(h):
    r, g, b = (_lin(x) for x in rgb(h))
    X = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047; Y = 0.2126 * r + 0.7152 * g + 0.0722 * b; Z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(Y) - 16, 500 * (f(X) - f(Y)), 200 * (f(Y) - f(Z))
def delta_e(a, b):
    return math.dist(lab(a), lab(b))
def mix(a, b, t):
    return hexof([x * (1 - t) + y * t for x, y in zip(rgb(a), rgb(b))])
def ink(h, need=4.5):
    ground = wash(h)
    c = h
    for i in range(40):
        if contrast(c, ground) >= need:
            return c
        c = mix(c, "#000000", 0.07)
    return c
def wash(h):
    return mix(PAPER, h, 0.12)
