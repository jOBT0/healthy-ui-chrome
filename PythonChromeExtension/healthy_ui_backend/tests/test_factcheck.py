import json
from types import SimpleNamespace
import pytest

# We mock requests.get used inside factcheck.fetch_claims
def test_fetch_claims_success(monkeypatch):
    from healthy_ui_backend import factcheck

    monkeypatch.setenv("GOOGLE_API_KEY", "dummy-key")

    # Fake HTTP response object
    class FakeResp:
        def __init__(self, payload): self._payload = payload
        def json(self): return self._payload

    captured = {}

    def fake_get(url, params=None, timeout=20):
        # Assert the function builds expected params
        assert "query" in params and params["key"] == "dummy-key"
        captured["query"] = params["query"]
        # Return a claim-like shape
        return FakeResp({"claims": [{"text": "sample-claim", "languageCode": "en"}]})

    monkeypatch.setattr(factcheck, "requests", SimpleNamespace(get=fake_get))

    out = factcheck.fetch_claims(["global warming"])
    assert "global warming" in out
    assert isinstance(out["global warming"], list)
    assert out["global warming"][0]["text"] == "sample-claim"
    assert captured["query"] == "global warming"


def test_fetch_claims_missing_key(monkeypatch):
    from healthy_ui_backend import factcheck
    # Ensure key not set
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        factcheck.fetch_claims(["anything"])
