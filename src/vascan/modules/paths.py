import concurrent.futures as cf
from importlib.resources import files
from urllib.parse import urljoin, urlparse
from .base import BaseModule
from ..models import Finding


def load_paths() -> list[str]:
    text = files("vascan.data").joinpath("paths.txt").read_text(encoding="utf-8")
    return [l.strip() for l in text.splitlines() if l.strip() and not l.startswith("#")]


def get_origin(url: str) -> str:
    """Ambil scheme://host dari URL — buang path."""
    p = urlparse(url)
    return f"{p.scheme}://{p.netloc}"


class PathsModule(BaseModule):
    name = "paths"
    description = "Probe path sensitif (.env, .git, backup)"
    active = True

    def run(self, ctx):
        findings = []
        base = get_origin(ctx["url"]).rstrip("/") + "/"
        http, log = ctx["http"], ctx["log"]
        paths = load_paths()

        def probe(p):
            url = urljoin(base, p)
            try:
                r = http.get(url, allow_redirects=False)
                return p, url, r.status_code, r.text[:5000]
            except Exception:
                return p, url, 0, ""

        with cf.ThreadPoolExecutor(max_workers=8) as ex:
            for p, url, code, body in ex.map(probe, paths):
                if code == 200:
                    if p in (".env", ".git/config", "wp-config.php"):
                        sev = "high"
                    else:
                        sev = "medium"
                    title = f"[200] /{p} (EXPOSED)"
                elif code == 403:
                    sev = "info"
                    title = f"[403] /{p} (diblokir)"
                elif code in (301, 302):
                    sev = "low"
                    title = f"[{code}] /{p} (redirect)"
                else:
                    continue  

                log.info(f"[paths] [{code}] /{p}")
                findings.append(Finding(
                    "paths", sev, title,
                    evidence=body[:300],
                    url=url,
                    extra={"status": code, "path": p},
                ))
                if code == 200:
                    ctx.setdefault("bodies", {})[url] = body

        return findings