import pytest
from vascan.http_client import HttpClient


@pytest.fixture
def http():
    return HttpClient(rate=1000)  