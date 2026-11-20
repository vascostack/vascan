from .base import BaseModule
from ..models import Finding

REQUIRED = {
    "strict-transport-security": {
        "msg": "HSTS tidak ada (risiko downgrade HTTPS)",
        "fix": "Tambahkan header: Strict-Transport-Security: max-age=31536000; includeSubDomains",
    },
    "content-security-policy": {
        "msg": "CSP tidak ada (risiko XSS)",
        "fix": "Tambahkan Content-Security-Policy yang ketat, misalnya: default-src 'self'",
    },
    "x-content-type-options": {
        "msg": "X-Content-Type-Options tidak ada",
        "fix": "Tambahkan header: X-Content-Type-Options: nosniff",
    },
    "x-frame-options": {
        "msg": "X-Frame-Options tidak ada",
        "fix": "Tambahkan header: X-Frame-Options: DENY (atau SAMEORIGIN)",
    },
    "referrer-policy": {
        "msg": "Referrer-Policy tidak ada",
        "fix": "Tambahkan header: Referrer-Policy: strict-origin-when-cross-origin",
    },
}


class HeadersModule(BaseModule):
    name = "headers"
    description = "Memeriksa kesalahan konfigurasi header keamanan"
    active = False

    def run(self, ctx):
        findings = []
        url = ctx["url"]
        log = ctx["log"]

        try:
            r = ctx["http"].get(url)
        except Exception as e:
            log.warning(f"[headers] gagal terhubung: {e}")
            return findings

        h = {k.lower(): v for k, v in r.headers.items()}
        ctx.setdefault("raw_headers", {})[url] = dict(r.headers)
        ctx.setdefault("response_bodies", {})[url] = r.text[:50000]

        for hdr, meta in REQUIRED.items():
            if hdr not in h:
                findings.append(Finding(
                    module="headers",
                    severity="low",
                    title=meta["msg"],
                    url=url,
                    detail=meta["fix"],
                    extra={"header": hdr, "present": False},
                ))

        if h.get("access-control-allow-origin") == "*":
            findings.append(Finding(
                module="headers",
                severity="medium",
                title="CORS wildcard (ACAO: *)",
                url=url,
                detail="Batasi Access-Control-Allow-Origin ke origin spesifik, jangan pakai '*' bila memakai credentials.",
                evidence=f"Access-Control-Allow-Origin: {h.get('access-control-allow-origin')}",
                extra={"header": "access-control-allow-origin"},
            ))

        if "x-powered-by" in h:
            findings.append(Finding(
                module="headers",
                severity="low",
                title=f"X-Powered-By membocorkan: {h['x-powered-by']}",
                url=url,
                detail="Hapus header X-Powered-By untuk mengurangi informasi tech stack.",
                evidence=f"X-Powered-By: {h['x-powered-by']}",
            ))

        if "server" in h:
            findings.append(Finding(
                module="headers",
                severity="info",
                title=f"Banner server: {h['server']}",
                url=url,
                detail="Info saja — pertimbangkan untuk menyembunyikan versi server.",
                evidence=f"Server: {h['server']}",
            ))

        return findings