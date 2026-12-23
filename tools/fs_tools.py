"""Milestone 1 file-system tools (read_file, list_files, write_file, search_in_file).

Supports PDF / DOCX / TXT resumes. If you already have your own Milestone 1
`fs_tools.py` with the same function names, drop it in here — the agent only
depends on these four function signatures.
"""
from __future__ import annotations

import fnmatch
import re
from functools import lru_cache
from pathlib import Path

SUPPORTED = {".txt", ".md", ".pdf", ".docx"}


def list_files(directory: str = "data/resumes", pattern: str = "*") -> list[str]:
    """List resume files in `directory` (non-recursive) matching a glob `pattern`."""
    d = Path(directory)
    if not d.is_dir():
        raise FileNotFoundError(f"Directory not found: {directory}")
    files = [p for p in sorted(d.iterdir()) if p.is_file() and p.suffix.lower() in SUPPORTED
             and fnmatch.fnmatch(p.name, pattern)]
    return [str(p) for p in files]


@lru_cache(maxsize=512)
def _read_cached(path: str, mtime: float) -> str:
    p = Path(path)
    ext = p.suffix.lower()
    if ext in {".txt", ".md"}:
        return p.read_text(encoding="utf-8", errors="replace")
    if ext == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(p))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    if ext == ".docx":
        from docx import Document

        doc = Document(str(p))
        return "\n".join(par.text for par in doc.paragraphs)
    raise ValueError(f"Unsupported file type: {ext}")


def read_file(path: str) -> str:
    """Read a PDF, DOCX or TXT file and return its plain text."""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    return _read_cached(str(p), p.stat().st_mtime)


def write_file(path: str, content: str) -> str:
    """Write text to `path` (creating parent folders). Returns the path written."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return str(p)


def search_in_file(path: str, query: str, context: int = 1) -> list[dict]:
    """Case-insensitive search inside a file; returns matching lines with `context` lines around."""
    lines = read_file(path).splitlines()
    pat = re.compile(re.escape(query), re.I)
    hits = []
    for i, line in enumerate(lines):
        if pat.search(line):
            lo, hi = max(0, i - context), min(len(lines), i + context + 1)
            hits.append({"line_no": i + 1, "line": line.strip(), "context": "\n".join(lines[lo:hi])})
    return hits
