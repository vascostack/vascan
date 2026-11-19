# src/vascan/banner.py
"""Banner ASCII merah untuk vascan."""
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

BANNER = r"""
 __     __    _    ____   ____    _    _   _
 \ \   / /   / \  / ___| / ___|  / \  | \ | |
  \ \ / /   / _ \ \___ \| |     / _ \ |  \| |
   \ V /   / ___ \ ___) | |___ / ___ \| |\  |
    \_/   /_/   \_\____/ \____/_/   \_\_| \_|
"""

TAGLINE = "Vasco's recon & misconfig scanner"
VERSION = "v0.1.0"


def print_banner(console: Console | None = None, version: str = VERSION) -> None:
    """Cetak banner merah + tagline + version."""
    console = console or Console()

    logo = Text(BANNER, style="bold bright_red")   

    sub = Text()
    sub.append(TAGLINE, style="red")
    sub.append("  ·  ", style="dim red")
    sub.append(version, style="bold white")

    console.print(logo, highlight=False)
    console.print(Panel(sub, border_style="red", padding=(0, 2)), highlight=False)