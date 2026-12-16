"""Static inverted search index."""

from .core import build_from_markdown, build_index, load_index, save_index, search_index, tokenize

__version__ = "0.1.0"
__all__ = [
    "build_from_markdown",
    "build_index",
    "load_index",
    "save_index",
    "search_index",
    "tokenize",
]
