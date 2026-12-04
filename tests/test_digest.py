from news_summarizer.digest import render_json, render_markdown
from news_summarizer.models import Article, Summary


def test_digest_renderers_include_source_links_and_key_points() -> None:
    items = [
        (
            Article(title="Original title", url="https://example.com/story", source="Tech Brief", content="Text"),
            Summary(
                headline="Local models improve",
                summary="A concise summary.",
                key_points=["Models are faster"],
                source_url="https://example.com/story",
            ),
        )
    ]

    markdown = render_markdown(items)
    payload = render_json(items)

    assert "[Local models improve](https://example.com/story)" in markdown
    assert "- Models are faster" in markdown
    assert payload[0]["source_url"] == "https://example.com/story"
