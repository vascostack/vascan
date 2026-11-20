import re
from importlib.resources import files
from .base import BaseModule
from ..models import Finding


def load_patterns():
    text = files("vascan.data").joinpath("secrets.txt").read_text(encoding="utf-8")
    pats = []
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            name, regex = line.split("=", 1)
            pats.append((name.strip(), re.compile(regex.strip())))
    return pats


class SecretsModule(BaseModule):
    name = "secrets"
    description = "Grep secret di body yang sudah dikumpulkan"
    active = False   

    def run(self, ctx):
        findings = []
        for url, body in ctx.get("bodies", {}).items():
            for name, rx in load_patterns():
                for m in rx.finditer(body):
                    findings.append(Finding("secrets", "high",
                        f"Possible {name}", evidence=m.group(0)[:120], url=url))
        return findings