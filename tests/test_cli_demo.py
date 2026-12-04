import json

from news_summarizer.cli import main


def test_demo_generates_fictional_markdown_without_touching_live_database(monkeypatch, tmp_path, capsys):
    database = tmp_path / "database.sqlite"
    monkeypatch.setenv("NEWS_DATABASE", str(database))
    assert main(["demo"]) == 0
    output = capsys.readouterr().out
    assert "# News Digest" in output
    assert "Fictional Portfolio Demo" in output
    assert not database.exists()


def test_demo_writes_valid_json(tmp_path):
    output = tmp_path / "sample" / "digest.json"
    assert main(["demo", "--format", "json", "--output", str(output)]) == 0
    [story] = json.loads(output.read_text(encoding="utf-8"))
    assert story["source_url"].startswith("https://example.invalid/news-demo/")


def test_fetch_summarize_digest_pipeline(monkeypatch, tmp_path, capsys):
    import ollama

    from news_summarizer import cli
    from news_summarizer.models import Article

    article = Article(title="Offline test", url="https://example.com/integration", source="Test Feed", content="Local test.")
    monkeypatch.setenv("NEWS_DATABASE", str(tmp_path / "integration.sqlite"))
    monkeypatch.setattr(cli, "fetch_feed", lambda url: [article])

    def model_response(*, model, messages, format):
        assert format == "json"
        assert json.loads(messages[1]["content"])["source_url"] == article.url
        return ollama.ChatResponse(message=ollama.Message(role="assistant", content=json.dumps({
            "headline": "Integration headline",
            "summary": "The mock feed was processed.",
            "key_points": ["SQLite retained the summary."],
            "source_url": article.url,
        })))

    monkeypatch.setattr(ollama, "chat", model_response)
    assert main(["fetch", "--source", "Hacker News"]) == 0
    assert json.loads(capsys.readouterr().out)["new_articles"] == 1
    assert main(["fetch", "--source", "Hacker News"]) == 0
    assert json.loads(capsys.readouterr().out)["new_articles"] == 0
    assert main(["summarize"]) == 0
    assert json.loads(capsys.readouterr().out)["summarized"] == 1
    assert main(["digest", "--format", "json"]) == 0
    [entry] = json.loads(capsys.readouterr().out)
    assert entry["source_url"] == article.url
    assert entry["headline"] == "Integration headline"
