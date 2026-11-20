from urllib.parse import urlparse
from .base import BaseModule
from ..models import Finding


class CorsModule(BaseModule):
    name = "cors"
    description = "Verifikasi CORS: origin whitelist, reflected, credentials, bypass"
    active = True

    COMMON_ORIGINS = [
        "https://localhost",
        "http://localhost:3000",
        "http://127.0.0.1",
        "null",
    ]

    def run(self, ctx):
        findings = []
        url = ctx["url"]
        http, log = ctx["http"], ctx["log"]
        host = urlparse(url).hostname or ""
        try:
            r0 = http.get(url)
            acao0 = r0.headers.get("access-control-allow-origin", "")
            acac0 = r0.headers.get("access-control-allow-credentials", "").lower()
            log.info(f"[cors] ACAO asli: {acao0 or '(kosong)'}")
        except Exception as e:
            log.warning(f"[cors] gagal: {e}")
            return findings

        if not acao0:
            log.debug(f"[cors] {url} tidak ada ACAO, skip")
            return findings
        evil = "https://evil-test-123.com"
        try:
            r1 = http.get(url, headers={"Origin": evil})
            acao1 = r1.headers.get("access-control-allow-origin", "")
            acac1 = r1.headers.get("access-control-allow-credentials", "").lower()
        except Exception:
            return findings

        if acao1 == evil:
            sev = "high" if acac1 == "true" else "high"
            findings.append(Finding(
                module="cors", severity=sev,
                title="CORS reflected origin (origin apa pun di-allow)",
                url=url,
                detail="Server membalas Origin attacker. Siapa pun bisa baca response "
                       "lewat browser. Fix: whitelist origin spesifik.",
                evidence=f"Origin: {evil}\nACAO: {acao1}\nACAC: {acac1}",
                extra={"acao": acao1, "acac": acac1, "type": "reflected"},
            ))
        elif acao1 == "*":
            if acac1 == "true":
                findings.append(Finding(
                    module="cors", severity="medium",
                    title="CORS wildcard + credentials (spec blokir, config salah)",
                    url=url,
                    detail="ACAO '*' + ACAC true. Spec browser blokir, tapi config salah.",
                    evidence=f"ACAO: *\nACAC: {acac1}",
                    extra={"acao": "*", "acac": acac1, "type": "wildcard"},
                ))
        else:
            log.info(f"[cors] ACAO spesifik: {acao1} — coba origin lain")
            findings.extend(self._probe_whitelist(url, http, log, acao1))

            findings.extend(self._probe_bypass(url, http, log, host, acao1))
        try:
            rn = http.get(url, headers={"Origin": "null"})
            acaon = rn.headers.get("access-control-allow-origin", "")
            if acaon == "null":
                findings.append(Finding(
                    module="cors", severity="medium",
                    title="CORS allow null origin",
                    url=url,
                    detail="Origin 'null' bisa dipakai sandboxed iframe untuk bypass.",
                    evidence="ACAO: null",
                    extra={"type": "null_origin"},
                ))
        except Exception:
            pass

        return findings

    def _probe_whitelist(self, url, http, log, known):
        """Cari origin lain yang di-whitelist."""
        findings = []
        candidates = list(self.COMMON_ORIGINS)
        host = urlparse(url).hostname or ""
        candidates += [
            f"https://{host}",
            f"http://{host}",
            f"https://www.{host}" if not host.startswith("www.") else host,
            f"https://api.{host}",
            f"https://admin.{host}",
            f"https://dev.{host}",
            f"https://staging.{host}",
        ]
        # buang yang sama dengan known
        candidates = [c for c in candidates if c != known]

        allowed = []
        for o in candidates:
            try:
                r = http.get(url, headers={"Origin": o})
                a = r.headers.get("access-control-allow-origin", "")
                if a == o:
                    allowed.append(o)
                    log.info(f"[cors] origin di-whitelist: {o}")
            except Exception:
                pass

        if allowed:
            findings.append(Finding(
                module="cors", severity="low",
                title=f"CORS whitelist: {len(allowed)} origin di-allow",
                url=url,
                detail=f"Origin yang di-allow: {', '.join(allowed)}. "
                       f"Cek apakah semuanya memang seharusnya.",
                evidence="\n".join(allowed),
                extra={"allowed": allowed},
            ))
        return findings

    def _probe_bypass(self, url, http, log, host, known):
        """Coba bypass whitelist dengan origin mirip."""
        findings = []
        if not host:
            return findings

        bypasses = [
            f"https://evil.{host}",          # subdomain
            f"https://{host}.evil.com",      # suffix
            f"https://evil{host}",           # prefix
            f"http://{host}",                # http downgrade
            f"https://{host}:443",           # port
        ]

        for b in bypasses:
            if b == known:
                continue
            try:
                r = http.get(url, headers={"Origin": b})
                a = r.headers.get("access-control-allow-origin", "")
                if a == b:
                    findings.append(Finding(
                        module="cors", severity="high",
                        title=f"CORS bypass via Origin: {b}",
                        url=url,
                        detail="Server reflect Origin bypass. Whitelist terlalu longgar "
                               "(pakai startswith/endswith, bukan exact-match).",
                        evidence=f"Origin: {b}\nACAO: {a}",
                        extra={"bypass": b},
                    ))
                    log.info(f"[cors] BYPASS! {b}")
            except Exception:
                pass
        return findings