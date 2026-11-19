"""Logger terpusat: console (rich) + file log."""
import logging
from pathlib import Path
from rich.logging import RichHandler
from rich.console import Console

console = Console()


def setup_logger(logfile: str | None = None, verbose: bool = False) -> logging.Logger:
    logger = logging.getLogger("vascan")
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    logger.handlers.clear()
    ch = RichHandler(console=console, rich_tracebacks=True, show_time=False, show_path=False)
    ch.setLevel(logging.DEBUG if verbose else logging.INFO)
    logger.addHandler(ch)

    if logfile:
        Path(logfile).parent.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(logfile, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        fh.setLevel(logging.DEBUG)
        logger.addHandler(fh)

    return logger