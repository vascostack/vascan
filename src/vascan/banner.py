"""Banner vascan: logo blok + gradient bersih + info runtime."""
from __future__ import annotations

import platform

from rich.console import Console, Group
from rich.padding import Padding
from rich.table import Table
from rich.text import Text

THEMES: dict[str, list[str]] = {
    "inferno":   ["#ff1744", "#ff6d00", "#ffd600"],
    "cyberpunk": ["#ff00c8", "#7a00ff", "#00e5ff"],
    "ocean":     ["#00e5ff", "#2979ff", "#7c4dff"],
    "matrix":    ["#00ff9c", "#00c853", "#1b5e20"],
    "rainbow":   ["#ff0055", "#ff8800", "#ffee00", "#00e676", "#00b0ff", "#d500f9"],
    "red":       ["#ff6b6b", "#ff2e2e", "#b31212"],
}
THEME = "inferno"

TEXT = "#f2f2f2"
MUTED = "#7a7a7a"

LOGO = [
    "██╗   ██╗ █████╗ ███████╗ ██████╗ █████╗ ███╗   ██╗",
    "██║   ██║██╔══██╗██╔════╝██╔════╝██╔══██╗████╗  ██║",
    "██║   ██║███████║███████╗██║     ███████║██╔██╗ ██║",
    "╚██╗ ██╔╝██╔══██║╚════██║██║     ██╔══██║██║╚██╗██║",
    " ╚████╔╝ ██║  ██║███████║╚██████╗██║  ██║██║ ╚████║",
    "  ╚═══╝  ╚═╝  ╚═╝╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═══╝",
]

TAGLINE = "Vasco's recon & misconfig scanner"
VERSION = "v0.1.0"
MODULES = ["recon", "misconfig", "report"]
FOOTER = "Gunakan hanya pada sistem milikmu atau dengan izin tertulis."

def _rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _color_at(stops: list[str], t: float) -> str:
    t = max(0.0, min(1.0, t))
    pos = t * (len(stops) - 1)
    i = min(int(pos), len(stops) - 2)
    f = pos - i
    a, b = _rgb(stops[i]), _rgb(stops[i + 1])
    r, g, bl = (round(a[k] + (b[k] - a[k]) * f) for k in range(3))
    return f"#{r:02x}{g:02x}{bl:02x}"


def _gradient(s: str, stops: list[str], bold: bool = True) -> Text:
    out = Text(no_wrap=True)
    n = max(len(s) - 1, 1)
    for i, ch in enumerate(s):
        c = _color_at(stops, i / n)
        out.append(ch, style=f"bold {c}" if bold else c)
    return out

def _logo(stops: list[str]) -> Text:
    """Gradient per kolom, jadi garis vertikal huruf tetap rapi."""
    width = max(len(line) for line in LOGO)
    out = Text(no_wrap=True)
    for y, line in enumerate(LOGO):
        for x, ch in enumerate(line.ljust(width)):
            if ch == " ":
                out.append(" ")
            else:
                out.append(ch, style=f"bold {_color_at(stops, x / (width - 1))}")
        if y < len(LOGO) - 1:
            out.append("\n")
    return out
def _chips(stops: list[str]) -> Text:
    """Label modul: [ recon ] [ misconfig ] [ report ]."""
    out = Text(no_wrap=True)
    n = max(len(MODULES) - 1, 1)
    for i, name in enumerate(MODULES):
        c = _color_at(stops, i / n)
        out.append(f" {name} ", style=f"bold #111111 on {c}")
        out.append(" ")
    return out


def _meta(version: str, stops: list[str]) -> Table:
    grid = Table.grid(padding=(0, 3))
    for _ in range(3):
        grid.add_column()

    def cell(label: str, value: str, color: str) -> Text:
        t = Text(no_wrap=True)
        t.append("▍", style=color)
        t.append(f"{label} ", style=MUTED)
        t.append(value, style=f"bold {TEXT}")
        return t

    grid.add_row(
        cell("version", version, _color_at(stops, 0.0)),
        cell("python", platform.python_version(), _color_at(stops, 0.5)),
        cell("os", platform.system(), _color_at(stops, 1.0)),
    )
    return grid


def print_banner(
    console: Console | None = None,
    version: str = VERSION,
    theme: str = THEME,
) -> None:
    """Cetak banner vascan."""
    console = console or Console()
    stops = THEMES.get(theme, THEMES[THEME])
    width = max(len(line) for line in LOGO)

    tagline = Text(no_wrap=True)
    tagline.append("▸ ", style=_color_at(stops, 0.0))
    tagline.append(TAGLINE, style=f"bold {TEXT}")

    body = Group(
        _logo(stops),
        Text(""),
        tagline,
        _gradient("─" * width, stops, bold=False),
        _meta(version, stops),
        Text(""),
        _chips(stops),
        Text(""),
        Text(f"⚠ {FOOTER}", style=f"italic {MUTED}", no_wrap=True),
    )

    console.print(Padding(body, (1, 2)), highlight=False)