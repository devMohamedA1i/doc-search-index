"""CLI for doc-search-index."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import build_from_markdown, load_index, save_index, search_index


def build_parser():
    p = argparse.ArgumentParser(
        prog="doc-search-index", description="Build and query static search indexes."
    )
    sub = p.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="build an index from a docs tree")
    build.add_argument("root", type=Path)
    build.add_argument("--output", "-o", type=Path, required=True)
    search = sub.add_parser("search", help="query an index file")
    search.add_argument("index", type=Path)
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=10)
    search.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "build":
            index = build_from_markdown(args.root)
            save_index(index, args.output)
            print(json.dumps({"documents": index["doc_count"], "terms": len(index["terms"])}))
            return 0
        results = search_index(load_index(args.index), args.query, limit=args.limit)
        print(
            json.dumps(results, indent=2)
            if args.json
            else "\n".join(f"{r['score']} {r['title']} <{r['url']}>" for r in results)
            or "no results"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
