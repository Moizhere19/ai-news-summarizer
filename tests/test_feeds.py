from news_summarizer.feeds import parse_feed_entries


def test_parse_feed_entries_normalizes_rss_items() -> None:
    entries = parse_feed_entries(
        {
            "feed": {"title": "Tech Brief"},
            "entries": [
                {
                    "title": "Local models improve",
                    "link": "https://example.com/story",
                    "summary": "A short article summary.",
                    "published": "Tue, 19 Sep 2026 10:00:00 GMT",
                }
            ],
        }
    )

    assert entries[0].title == "Local models improve"
    assert entries[0].url == "https://example.com/story"
    assert entries[0].source == "Tech Brief"
    assert entries[0].content == "A short article summary."
