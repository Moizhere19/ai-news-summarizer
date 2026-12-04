# AI News Summarizer

A local-first command-line tool that reads RSS/Atom feeds, deduplicates articles by URL in SQLite, and asks Ollama to summarize them. It exports Markdown or JSON digests without a paid API.

`RSS → normalization → SQLite → Ollama → Markdown or JSON`

## Try it offline

From the repository root with Python 3.11 or newer:

```powershell
$env:PYTHONPATH = "src"
python -B -m news_summarizer.cli demo
python -B -m news_summarizer.cli demo --format json
```

On macOS or Linux:

```sh
PYTHONPATH=src python -B -m news_summarizer.cli demo
```

The demo uses fictional input and a fixed example response. It does not contact Ollama, fetch a feed, or open the database. See the generated [Markdown sample](examples/sample-digest.md) and [JSON sample](examples/sample-digest.json).

## Set up real articles

Install Python 3.11 or newer and [Ollama](https://ollama.com/). Open a shell at the repository root. These PowerShell commands use the virtual environment directly, so no activation is required:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
ollama pull qwen2.5:7b
.\.venv\Scripts\news-summarizer.exe sources
.\.venv\Scripts\news-summarizer.exe fetch
.\.venv\Scripts\news-summarizer.exe summarize
.\.venv\Scripts\news-summarizer.exe digest --output output/digest.md
.\.venv\Scripts\news-summarizer.exe digest --format json --output output/digest.json
.\.venv\Scripts\python.exe -m pytest -q
```

On macOS or Linux, use `.venv/bin/python` and `.venv/bin/news-summarizer` in place of the Windows executables. Keep the Ollama service running for `summarize`. To use a smaller installed model, set `OLLAMA_MODEL` to its exact name before running that command.

| Setting | Default | Purpose |
| --- | --- | --- |
| `OLLAMA_MODEL` | `qwen2.5:7b` | Installed Ollama model to use |
| `NEWS_DATABASE` | `data/news.sqlite3` | Local SQLite database path |
| `NEWS_MAX_CONTENT_CHARS` | `12000` | Maximum article characters passed to the model |

The tool summarizes the text supplied by the feed, which may be an excerpt. Keep the linked original article for fact-checking; the tool checks summary structure and link consistency, not factual accuracy. A real fetch requires internet access. The offline demo does not prove that a particular model is installed or that a given third-party feed is online.

## Repository layout

- `src/news_summarizer/`: CLI, feed normalization, storage, Ollama adapter, and digest renderers.
- `tests/`: normalization, deduplication, output, and Ollama response tests.
- `examples/`: generated fictional samples; real databases and digests are gitignored.
