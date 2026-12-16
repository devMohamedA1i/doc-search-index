"""Compact static JSON inverted search index for client-side docs search."""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

STOPWORDS = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "of",
    "to",
    "in",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "for",
    "on",
    "with",
    "as",
    "by",
    "at",
    "from",
    "this",
    "that",
    "it",
    "its",
    "into",
    "your",
    "you",
    "our",
    "their",
}
TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return [t for t in TOKEN_RE.findall(str(text).lower()) if t not in STOPWORDS and len(t) > 1]


def build_index(documents):
    docs = []
    postings = defaultdict(lambda: defaultdict(list))
    for idx, doc in enumerate(documents or []):
        title = str(doc.get("title", ""))
        body = str(doc.get("body", doc.get("text", "")))
        docs.append(
            {"id": idx, "title": title, "url": doc.get("url", ""), "tokens": len(tokenize(body))}
        )
        for field, text in (("title", title), ("body", body)):
            tokens = tokenize(text)
            positions = defaultdict(list)
            for pos, token in enumerate(tokens):
                positions[token].append(pos)
            for token, places in positions.items():
                postings[token][idx].append({"field": field, "positions": places})
    terms = {
        term: {str(doc_id): entries for doc_id, entries in sorted(docs_map.items())}
        for term, docs_map in sorted(postings.items())
    }
    return {"documents": docs, "terms": terms, "doc_count": len(docs)}


def search_index(index, query, limit=10):
    query_terms = tokenize(query)
    if not query_terms:
        return []
    scores = Counter()
    for term in query_terms:
        postings = index.get("terms", {}).get(term, {})
        for doc_id, entries in postings.items():
            weight = 0
            for entry in entries:
                weight += 3 if entry["field"] == "title" else 1
                weight += len(entry["positions"])
            scores[int(doc_id)] += weight
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return [
        {
            "id": doc_id,
            "score": score,
            "title": index["documents"][doc_id]["title"],
            "url": index["documents"][doc_id]["url"],
        }
        for doc_id, score in ranked[:limit]
    ]


def build_from_markdown(root):
    documents = []
    for path in sorted(Path(root).rglob("*.md")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        title_match = re.search(r"^#\s+(.+)$", text, re.M)
        documents.append(
            {
                "title": title_match.group(1).strip() if title_match else path.stem,
                "body": text,
                "url": str(path.relative_to(root)),
            }
        )
    return build_index(documents)


def save_index(index, path):
    Path(path).write_text(json.dumps(index, sort_keys=True), encoding="utf-8")
    return Path(path)


def load_index(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
