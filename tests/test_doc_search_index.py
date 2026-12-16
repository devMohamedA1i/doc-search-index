import json

from doc_search_index import build_index, search_index, tokenize
from doc_search_index.cli import main

DOCS = [
    {"title": "Caching Guide", "body": "Cache layers speed up reads.", "url": "cache.md"},
    {"title": "Databases", "body": "Indexes cache query plans.", "url": "db.md"},
]


def test_tokenize_and_search():
    assert tokenize("The Cache, CACHE!") == ["cache", "cache"]
    index = build_index(DOCS)
    hits = search_index(index, "cache")
    assert hits[0]["title"] == "Caching Guide"
    assert search_index(index, "the and of") == []
    assert search_index(index, "nonexistent") == []


def test_cli(tmp_path, capsys):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "a.md").write_text("# Alpha\n\nAll about caching layers.\n")
    index_path = tmp_path / "index.json"
    assert main(["build", str(docs), "-o", str(index_path)]) == 0
    capsys.readouterr()
    assert main(["search", str(index_path), "caching", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload and payload[0]["title"] == "Alpha"
