#!/usr/bin/env python3
"""Ratio de contraste WCAG 2.2 entre deux couleurs CSS (critère 1.4.3).

    uv run scripts/contrast.py '#777' '#fff'
    uv run scripts/contrast.py 'rgb(150,150,150)' white

Formats acceptés : #rgb, #rrggbb, #rrggbbaa (alpha ignoré), rgb()/rgba(), noms CSS courants.
Utilisé par l'agent a11y pour ne pas calculer les contrastes « de tête ».
"""
import re
import sys

NAMED = {
    "black": "000000", "white": "ffffff", "gray": "808080", "grey": "808080", "silver": "c0c0c0",
    "lightgray": "d3d3d3", "lightgrey": "d3d3d3", "darkgray": "a9a9a9", "darkgrey": "a9a9a9",
    "dimgray": "696969", "dimgrey": "696969", "gainsboro": "dcdcdc", "whitesmoke": "f5f5f5",
    "slategray": "708090", "lightslategray": "778899", "red": "ff0000", "green": "008000",
    "lime": "00ff00", "blue": "0000ff", "navy": "000080", "yellow": "ffff00", "orange": "ffa500",
    "maroon": "800000", "purple": "800080", "teal": "008080", "olive": "808000",
    "aqua": "00ffff", "cyan": "00ffff", "fuchsia": "ff00ff", "magenta": "ff00ff",
    "lightblue": "add8e6", "lightyellow": "ffffe0", "pink": "ffc0cb", "beige": "f5f5dc",
}


def parse(color: str) -> tuple[int, int, int]:
    c = color.strip().lower()
    if c in NAMED:
        c = "#" + NAMED[c]
    if m := re.fullmatch(r"#([0-9a-f]{3,4})", c):
        return tuple(int(ch * 2, 16) for ch in m.group(1)[:3])
    if m := re.fullmatch(r"#([0-9a-f]{6})([0-9a-f]{2})?", c):
        h = m.group(1)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    if m := re.fullmatch(r"rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)(?:[\s,/]+[\d.%]+)?\s*\)", c):
        return tuple(min(255, int(x)) for x in m.groups())
    raise ValueError(f"couleur non reconnue : {color!r}")


def luminance(rgb) -> float:
    def lin(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg: str, bg: str) -> float:
    l1, l2 = sorted((luminance(parse(fg)), luminance(parse(bg))), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    try:
        r = ratio(sys.argv[1], sys.argv[2])
    except ValueError as e:
        print(e)
        return 2
    ok = lambda t: "OK" if r >= t else "ÉCHEC"
    print(f"{sys.argv[1]} sur {sys.argv[2]} : ratio {r:.2f}:1 | "
          f"AA texte normal (4.5) {ok(4.5)} | AA grand texte (3.0) {ok(3.0)} | AAA (7.0) {ok(7.0)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
