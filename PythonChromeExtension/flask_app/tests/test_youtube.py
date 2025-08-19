from healthy_ui_backend import fetch_details

def test_fetch_details_smoke():
    data = fetch_details(["dQw4w9WgXcQ"])
    assert "videos" in data and data["videos"], "No video info returned"
