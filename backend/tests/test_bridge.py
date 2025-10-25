import json
from types import SimpleNamespace
import pytest

def test_send_to_scoring_success(monkeypatch):
    from healthy_ui_backend.bridge import send_to_scoring

    captured = {}
    class FakeResp:
        def __init__(self, js): self._js = js
        def raise_for_status(self): pass
        def json(self): return self._js

    def fake_post(url, json=None, timeout=10):
        captured["url"] = url
        captured["json"] = json
        return FakeResp({"risk": "High", "score": 0.82})

    import healthy_ui_backend.bridge as bridge_mod
    monkeypatch.setattr(bridge_mod, "requests", SimpleNamespace(post=fake_post))

    payload = {"subreddit": "r/health", "post": "sample", "comments": ["a", "b"]}
    out = send_to_scoring("http://scorer/api/score", payload)
    assert out["risk"] == "High" and out["score"] == 0.82
    assert captured["url"] == "http://scorer/api/score"
    assert captured["json"]["subreddit"] == "r/health"

def test_send_to_scoring_bad_payload_type():
    from healthy_ui_backend.bridge import send_to_scoring
    with pytest.raises(ValueError):
        send_to_scoring("http://scorer/api/score", ["not-a-dict"])
        