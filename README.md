# doc-search-index

Builds compact static JSON inverted search indexes (term postings with positions) for client-side documentation search. A Python package for document parsing, diffing, and publishing that runs locally, with a test suite designed to pass completely offline.

## Problem

Docs search without a server needs a tiny inverted index. This builder tokenizes Markdown, records title/body positions, and ranks hits with title-weighted scoring.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Build an index:

```bash
doc-search-index build docs/ --output search-index.json
```

3. Query it:

```bash
doc-search-index search search-index.json "caching layers" --json
```

## Architecture

Stopwords are stripped and terms lowercased; titles weigh 3× in scoring plus occurrence counts. The index saves as single-line sorted JSON suitable for shipping beside static assets.

## Usage

```python
from doc_search_index import build_index, search_index

index = build_index(docs)
print(search_index(index, "cache"))
```

CLI commands: `build ROOT --output FILE` and `search INDEX QUERY [--limit N] [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
