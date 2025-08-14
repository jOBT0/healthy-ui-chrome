import pytest

def test_fetch_headlines_success(monkeypatch):
    from healthy_ui_backend import news as mod

    # Provide fake client via module-level 'api'
    class FakeNewsClient:
        def get_top_headlines(self, q, language="en", page_size=10):
            assert language == "en" and page_size == 10
            return {"articles": [{"title": f"Top about {q}"}]}

    monkeypatch.setenv("NEWS_API_KEY", "dummy")
    monkeypatch.setattr(mod, "api", FakeNewsClient())

    out = mod.fetch_headlines(["reddit", "health"])
    assert set(out.keys()) == {"reddit", "health"}
    assert out["reddit"][0]["title"].startswith("Top about reddit")


def test_fetch_headlines_missing_key(monkeypatch):
    from healthy_ui_backend import news as mod
    monkeypatch.delenv("NEWS_API_KEY", raising=False)
    # If api client isn't created, function should raise
    monkeypatch.setattr(mod, "api", None)
    with pytest.raises(RuntimeError):
        mod.fetch_headlines(["anything"])
