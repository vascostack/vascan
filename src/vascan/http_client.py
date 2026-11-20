import time, threading
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

requests.packages.urllib3.disable_warnings()
class RateLimiter:
    def __init__(self, rate: float = 5):
        self.interval = 1.0 / rate
        self.lock = threading.Lock()
        self.next_time = time.monotonic()
    def wait(self):
        with self.lock:
            now = time.monotonic()
            if now < self.next_time:
                time.sleep(self.next_time - now)
            self.next_time = time.monotonic() + self.interval

class HttpClient:
    def __init__(self, rate=5, timeout=10, proxy=None, user_agent=None):
        self.timeout = timeout
        self.limiter = RateLimiter(rate)
        self.session = requests.Session()
        self.session.headers["User-Agent"] = user_agent or "vascan/0.1"
        if proxy:
            self.session.proxies = {"http": proxy, "https": proxy}
        retry = Retry(total=2, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504])
        self.session.mount("https://", HTTPAdapter(max_retries=retry))
        self.session.mount("http://", HTTPAdapter(max_retries=retry))
    def request(self, method, url, **kw):
        self.limiter.wait()
        kw.setdefault("timeout", self.timeout)
        kw.setdefault("verify", False)
        kw.setdefault("allow_redirects", True)
        return self.session.request(method, url, **kw)
    def get(self, url, **kw):
        return self.request("GET", url, **kw)