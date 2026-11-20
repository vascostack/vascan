import responses
from vascan.modules.headers import HeadersModule

@responses.activate
def test_missing_hsts(http):
    responses.add(responses.GET, "https://x.test", headers={}, status=200)
    ctx = {"url": "https://x.test", "http": http, "log": __import__("logging").getLogger("t")}
    findings = HeadersModule().run(ctx)
    titles = [f.title for f in findings]
    assert any("HSTS" in t for t in titles)
@responses.activate
def test_cors_wildcard(http):
    responses.add(responses.GET, "https://x.test",
                  headers={"Access-Control-Allow-Origin": "*"}, status=200)
    ctx = {"url": "https://x.test", "http": http, "log": __import__("logging").getLogger("t")}
    findings = HeadersModule().run(ctx)
    assert any(f.severity == "medium" for f in findings)