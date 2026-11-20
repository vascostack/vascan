import argparse, sys
from rich.console import Console
from . import __version__
from .banner import print_banner
from .http_client import HttpClient
from .logger import setup_logger, console
from .modules.headers import HeadersModule
from .modules.cors import CorsModule  
from .modules.paths import PathsModule
from .modules.secrets import SecretsModule
from .modules.extract import ExtractModule

from . import report

ALL_MODULES = [
    HeadersModule(),
    CorsModule(),      
    PathsModule(),
    SecretsModule(),
     ExtractModule(),  
]

def load_targets(args) -> list[str]:
    if args.targets:
        with open(args.targets, encoding="utf-8") as f:
            return [l.strip() for l in f if l.strip() and not l.startswith("#")]
    if args.url:
        return [args.url]
    if not sys.stdin.isatty():
        return [l.strip() for l in sys.stdin if l.strip()]
    sys.exit("Butuh target: --url, --targets, atau stdin")
def main():
    ap = argparse.ArgumentParser(
        prog="vascan",
        description="Vasco's recon & misconfig scanner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("--url", help="satu target URL")
    ap.add_argument("--targets", help="file daftar URL")
    ap.add_argument("--rate", type=float, default=5, help="req/detik (default 5)")
    ap.add_argument("--out", default="report", help="prefix output (default: report)")
    ap.add_argument("--proxy", help="proxy HTTP/SOCKS")
    ap.add_argument("--ua", help="custom User-Agent")
    ap.add_argument("--active", action="store_true", help="aktifkan modul path+secret")
    ap.add_argument("--i-have-permission", action="store_true",
                    help="konfirmasi target in-scope (wajib untuk --active)")
    ap.add_argument("--log", help="simpan log ke file")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--no-banner", action="store_true", help="sembunyikan banner")
    args = ap.parse_args()
    if not args.no_banner:
        print_banner(console, version=f"v{__version__}")
    log = setup_logger(logfile=args.log, verbose=args.verbose)
    if args.active and not args.i_have_permission:
        log.error("Modul aktif butuh --i-have-permission. Verifikasi scope dulu!")
        sys.exit(2)

    http = HttpClient(rate=args.rate, proxy=args.proxy, user_agent=args.ua)
    targets = load_targets(args)
    log.info(f"Target: {len(targets)}")

    modules = [m for m in ALL_MODULES if (not m.active) or args.active]

    all_findings = []
    for url in targets:
        console.rule(f"[bold red]{url}[/bold red]", style="red")
        ctx = {"url": url, "http": http, "log": log}
        for mod in modules:
            log.info(f"→ modul: {mod.name}")
            try:
                all_findings.extend(mod.run(ctx))
            except Exception as e:
                log.exception(f"[{mod.name}] error: {e}")

    if all_findings:
        report.print_terminal(all_findings, console)
    else:
        console.print("[yellow]Tidak ada temuan.[/yellow]")

    report.to_json(all_findings, f"{args.out}.json")
    report.to_html(all_findings, f"{args.out}.html")
    console.print(f"[bold green]✓ {args.out}.json | {args.out}.html[/bold green]")


if __name__ == "__main__":
    main()