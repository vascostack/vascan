# src/vascan/modules/extract.py
"""
Modul ekstraksi info dari response/body.
PASIF — tidak request sendiri, hanya analisis body yang sudah dikumpulkan.
"""
import re
from .base import BaseModule
from ..models import Finding

PATTERNS = {
    "env_vite": re.compile(r'VITE_[A-Z0-9_]+'),
    "env_react": re.compile(r'REACT_APP_[A-Z0-9_]+'),
    "env_next": re.compile(r'NEXT_PUBLIC_[A-Z0-9_]+'),
    "firebase_key": re.compile(r'AIza[0-9A-Za-z_-]{35}'),
    "aws_key": re.compile(r'AKIA[0-9A-Z]{16}'),
    "stripe_key": re.compile(r'sk_live_[0-9a-zA-Z]{24,}'),
    "github_token": re.compile(r'ghp_[0-9a-zA-Z]{36}'),
    "jwt": re.compile(r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+'),
    "data_enc": re.compile(r'"data_enc"\s*:\s*"([^"]+)"'),
    "nonce": re.compile(r'"nonce"\s*:\s*"([^"]+)"'),
    "libsodium_key": re.compile(r'VITE_LIBSODIUM_KEY["\s:=]+["\']?([A-Za-z0-9+/=]{20,})'),
    "mongodb": re.compile(r'mongodb(?:\+srv)?://[^\s"\'<>]+'),
    "postgres": re.compile(r'postgres(?:ql)?://[^\s"\'<>]+'),
    "redis": re.compile(r'redis://[^\s"\'<>]+'),
    "firebaseio": re.compile(r'[a-z0-9-]+\.firebaseio\.com'),
    "email": re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}'),
    "base64_long": re.compile(r'[A-Za-z0-9+/]{60,}={0,2}'),
    "internal_url": re.compile(r'https?://(?:localhost|127\.0\.0\.1|internal|admin|dev|staging)[^\s"\'<>]*'),
}

SEVERITY_MAP = {
    "firebase_key": ("high", "Firebase API key terdeteksi"),
    "aws_key": ("high", "AWS Access Key terdeteksi"),
    "stripe_key": ("high", "Stripe Secret Key terdeteksi"),
    "github_token": ("high", "GitHub token terdeteksi"),
    "libsodium_key": ("high", "Libsodium encryption key terdeteksi di frontend"),
    "mongodb": ("high", "MongoDB connection string terdeteksi"),
    "postgres": ("high", "PostgreSQL connection string terdeteksi"),
    "redis": ("medium", "Redis connection string terdeteksi"),
    "jwt": ("medium", "JWT token terdeteksi"),
    "env_vite": ("info", "VITE_ environment variable terdeteksi"),
    "env_react": ("info", "REACT_APP_ environment variable terdeteksi"),
    "env_next": ("info", "NEXT_PUBLIC_ environment variable terdeteksi"),
    "data_enc": ("info", "Field data_enc (ciphertext) terdeteksi"),
    "nonce": ("info", "Field nonce terdeteksi"),
    "firebaseio": ("info", "Firebase Realtime Database URL terdeteksi"),
    "internal_url": ("low", "URL internal/dev/staging terdeteksi"),
    "email": ("low", "Email address terdeteksi"),
    "base64_long": ("info", "String base64 panjang terdeteksi (kemungkinan key/ciphertext)"),
}

class ExtractModule(BaseModule):
    name = "extract"
    description = "Ekstrak info menarik dari response (env vars, keys, data_enc, nonce)"
    active = False  

    def run(self, ctx):
        findings = []
        log = ctx["log"]
        bodies = dict(ctx.get("bodies", {}))
        bodies.update(ctx.get("response_bodies", {}))   

        if not bodies:
            log.debug("[extract] tidak ada body, skip")
            return findings

        for url, body in bodies.items():
            if not body or len(body) < 20:
                continue

            log.info(f"[extract] analisis {url} ({len(body)} bytes)")

            for name, regex in PATTERNS.items():
                matches = regex.findall(body)
                if not matches:
                    continue
                unique = list(dict.fromkeys(matches))[:10]

                sev, title = SEVERITY_MAP.get(name, ("info", f"{name} terdeteksi"))
                if name in ("data_enc", "nonce"):
                    evidence = f"{name}: {unique[0][:60]}..."
                else:
                    evidence = ", ".join(str(m)[:80] for m in unique[:5])

                log.info(f"[extract] {title}: {evidence[:100]}")

                findings.append(Finding(
                    module="extract",
                    severity=sev,
                    title=title,
                    url=url,
                    detail=f"Ditemukan {len(unique)} kemunculan pola '{name}'. "
                           f"Periksa apakah ada data sensitif yang bocor.",
                    evidence=evidence,
                    extra={"pattern": name, "count": len(matches), "samples": unique[:5]},
                ))

        return findings