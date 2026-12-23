"""Milestone 2 stand-in: hybrid (BM25 + TF-IDF vector) search over resumes, fused with RRF.

`rag_search(query, top_k)` is the only function the agent depends on. If you have
your own Milestone 2 pipeline (rag_pipeline.py), wrap it in a function with this
signature and the rest of the agent keeps working. The dense side uses TF-IDF
cosine so everything runs offline; swap in OpenAI/Cohere embeddings in `_dense_scores`
if you want true semantic retrieval.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path

from tools import fs_tools

_INDEX: dict = {}
BACKEND = "tfidf"  # which dense backend served the last search: "cohere" or "tfidf"
_TOKEN = re.compile(r"[a-z0-9#+.]+")


def _tok(text: str) -> list[str]:
    return [t.strip(".") for t in _TOKEN.findall(text.lower()) if t.strip(".")]


def _chunks(text: str) -> list[tuple[str, str]]:
    """Structure-aware chunking: one chunk per section / per role."""
    from resume_parser import split_sections

    head, secs = split_sections(text)
    out = [("header", head)]
    for name, body in secs.items():
        if name == "experience":
            cur: list[str] = []
            for line in body.splitlines():
                if re.search(r"(19|20)\d{2}", line) and not line.lstrip().startswith(("-", "•", "*")) and cur:
                    out.append(("experience", "\n".join(cur)))
                    cur = []
                cur.append(line)
            if cur:
                out.append(("experience", "\n".join(cur)))
        else:
            out.append((name, body))
    return [(s, t) for s, t in out if t.strip()]


def _ngrams(tokens: list[str]) -> list[str]:
    return tokens + [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]


class _PureTfidf:
    """Pure-Python sublinear (1, 2)-gram TF-IDF fallback when sklearn DLLs are unavailable."""

    def __init__(self, texts: list[str]) -> None:
        n = len(texts)
        docs = [_ngrams(_tok(t)) for t in texts]
        df = Counter(term for d in docs for term in set(d))
        self.idf = {t: math.log((1 + n) / (1 + c)) + 1.0 for t, c in df.items()}
        self.vecs: list[dict[str, float]] = []
        for d in docs:
            tf = Counter(d)
            v = {t: (1.0 + math.log(c)) * self.idf[t] for t, c in tf.items()}
            norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
            self.vecs.append({t: x / norm for t, x in v.items()})

    def scores(self, query: str) -> list[float]:
        tf = Counter(_ngrams(_tok(query)))
        q = {t: (1.0 + math.log(c)) * self.idf[t] for t, c in tf.items() if t in self.idf}
        norm = math.sqrt(sum(x * x for x in q.values())) or 1.0
        q = {t: x / norm for t, x in q.items()}
        return [sum(v.get(t, 0.0) * w for t, w in q.items()) for v in self.vecs]


def build_index(directory: str = "data/resumes") -> dict:
    files = fs_tools.list_files(directory)
    chunks, skipped = [], []
    for f in files:
        try:
            text = fs_tools.read_file(f)
        except Exception:  # corrupt / unsupported file: skip it rather than fail the whole index
            skipped.append(Path(f).name)
            continue
        for sec, txt in _chunks(text):
            chunks.append({"cid": Path(f).stem, "path": f, "section": sec, "text": txt, "tokens": _tok(txt)})
    df = Counter(t for c in chunks for t in set(c["tokens"]))
    avgdl = sum(len(c["tokens"]) for c in chunks) / max(1, len(chunks))
    texts = [c["text"] for c in chunks]
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer

        vec = TfidfVectorizer(tokenizer=_tok, lowercase=False, ngram_range=(1, 2), sublinear_tf=True, token_pattern=None)
        mat = vec.fit_transform(texts)
    except (ImportError, OSError):
        vec, mat = _PureTfidf(texts), None
    emb = _cohere_embed_chunks(texts)
    idx = {"skipped": skipped, "emb": emb, "chunks": chunks, "df": df, "avgdl": avgdl, "vec": vec, "mat": mat, "n": len(chunks), "dir": directory,
           "sig": _signature(directory)}
    _INDEX[directory] = idx
    return idx


def _cohere_on() -> bool:
    from llm import llm

    return llm.provider == "cohere"


def _cohere_embed(texts: list[str], input_type: str):
    """Cohere embeddings (embed-v4.0 by default). Returns a unit-normalised float matrix or None on any failure."""
    import numpy as np
    from llm import cohere_client
    import os

    try:
        co, out = cohere_client(), []
        for i in range(0, len(texts), 96):  # API batch limit
            r = co.embed(texts=texts[i:i + 96], model=os.getenv("COHERE_EMBED_MODEL", "embed-v4.0"),
                         input_type=input_type, embedding_types=["float"])
            out += r.embeddings.float_
        m = np.array(out, dtype="float32")
        return m / np.clip(np.linalg.norm(m, axis=1, keepdims=True), 1e-9, None)
    except Exception:
        return None


def _cohere_embed_chunks(texts: list[str]):
    return _cohere_embed(texts, "search_document") if _cohere_on() else None


def _signature(directory: str) -> tuple:
    return tuple((p, Path(p).stat().st_mtime) for p in fs_tools.list_files(directory))


def _get_index(directory: str) -> dict:
    idx = _INDEX.get(directory)
    if idx is None or idx["sig"] != _signature(directory):
        idx = build_index(directory)
    return idx


def _bm25(idx: dict, q_tokens: list[str], k1: float = 1.5, b: float = 0.75) -> list[float]:
    scores = []
    for c in idx["chunks"]:
        tf = Counter(c["tokens"])
        dl = len(c["tokens"]) or 1
        s = 0.0
        for t in set(q_tokens):
            if t in tf:
                n = idx["df"][t]
                idf = math.log(1 + (idx["n"] - n + 0.5) / (n + 0.5))
                s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * dl / idx["avgdl"]))
        scores.append(s)
    return scores


def _dense_scores(idx: dict, query: str) -> list[float]:
    global BACKEND
    if idx.get("emb") is not None:
        qe = _cohere_embed([query], "search_query")
        if qe is not None:
            BACKEND = "cohere"
            return (idx["emb"] @ qe[0]).tolist()
    BACKEND = "tfidf"
    if idx["mat"] is None:
        return idx["vec"].scores(query)
    qv = idx["vec"].transform([query])
    return (idx["mat"] @ qv.T).toarray().ravel().tolist()


def _rank(scores: list[float]) -> dict[int, int]:
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    return {i: r for r, i in enumerate(order) if scores[i] > 0}


def skipped_files(directory: str = "data/resumes") -> list[str]:
    """Files that could not be read when the index was built (so the UI can warn the recruiter)."""
    return list(_get_index(directory)["skipped"])


def rag_search(query: str, top_k: int = 20, directory: str = "data/resumes") -> list[dict]:
    """Hybrid search. Returns the best `top_k` resumes: {candidate_id, path, score, section, snippet}."""
    idx = _get_index(directory)
    bm, dn = _bm25(idx, _tok(query)), _dense_scores(idx, query)
    rb, rd = _rank(bm), _rank(dn)
    fused = {i: 1 / (60 + rb[i]) + 1 / (60 + rd[i]) if i in rb and i in rd else 1 / (60 + rb.get(i, rd.get(i, 10**6)))
             for i in set(rb) | set(rd)}
    best: dict[str, dict] = {}
    for i, s in sorted(fused.items(), key=lambda kv: -kv[1]):
        c = idx["chunks"][i]
        if c["cid"] not in best:  # document-level = best chunk
            snippet = next((l.strip() for l in c["text"].splitlines() if set(_tok(l)) & set(_tok(query))), c["text"][:120])
            best[c["cid"]] = {"candidate_id": c["cid"], "path": c["path"], "score": round(s, 5),
                              "section": c["section"], "snippet": snippet[:140]}
    return sorted(best.values(), key=lambda d: -d["score"])[:top_k]
