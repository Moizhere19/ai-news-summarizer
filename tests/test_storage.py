from news_summarizer.models import Article
from news_summarizer.storage import NewsStore


def test_news_store_deduplicates_articles(tmp_path) -> None:
    store = NewsStore(tmp_path / "news.sqlite3")
    article = Article(title="Story", url="https://example.com/story", source="Test", content="Text")

    assert store.save_article(article) is True
    assert store.save_article(article) is False
