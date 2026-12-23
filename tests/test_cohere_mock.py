"""Exercise the Cohere code paths against a fake SDK client (no network)."""
import json
import types

import numpy as np
import pytest

import llm as llm_mod
from tools import rag_tools
import agent_tools as at


class FakeCo:
    calls = {"chat": 0, "embed": 0}

    def chat(self, model, messages, temperature=0, response_format=None, **kw):
        FakeCo.calls["chat"] += 1
        txt = json.dumps({"title": "Mock Role", "must_have": ["react", "k8s"], "nice_to_have": ["aws"], "min_years": 4,
                          "skill_years": {"react": 3}, "education": None}) if response_format else "plain answer"
        return types.SimpleNamespace(message=types.SimpleNamespace(content=[types.SimpleNamespace(text="```json\n" + txt + "\n```" if response_format else txt)]))

    def embed(self, texts, model, input_type, embedding_types):
        FakeCo.calls["embed"] += 1
        rng = np.random.default_rng(len(texts))
        return types.SimpleNamespace(embeddings=types.SimpleNamespace(float_=rng.normal(size=(len(texts), 8)).tolist()))


@pytest.fixture
def cohere_mode(monkeypatch):
    monkeypatch.delenv("MATCHING_AGENT_OFFLINE", raising=False)
    monkeypatch.setenv("COHERE_API_KEY", "test")
    monkeypatch.setenv("LLM_PROVIDER", "cohere")
    monkeypatch.setattr(llm_mod, "cohere_client", lambda: FakeCo())
    rag_tools._INDEX.clear()
    yield
    rag_tools._INDEX.clear()


def test_provider_and_json_parsing(cohere_mode):
    assert llm_mod.llm.provider == "cohere" and "cohere" in llm_mod.llm.label
    out = llm_mod.llm.json("sys", "user")
    assert out["must_have"] == ["react", "k8s"]  # code fences stripped
    assert llm_mod.llm.text("s", "u") == "plain answer"


def test_extract_requirements_uses_llm(cohere_mode):
    r = at.extract_requirements.invoke({"jd": "Find me React people"})
    assert r["must_have"] == ["react", "kubernetes"] and r["min_years"] == 4 and "LLM" in r["notes"][0]


def test_cohere_embeddings_in_hybrid_search(cohere_mode):
    hits = rag_tools.rag_search("react typescript", 5, at.RESUME_DIR)
    assert hits and rag_tools.BACKEND == "cohere" and FakeCo.calls["embed"] >= 2


def test_embedding_failure_falls_back(cohere_mode, monkeypatch):
    class Boom(FakeCo):
        def embed(self, *a, **k):
            raise RuntimeError("rate limited")

    monkeypatch.setattr(llm_mod, "cohere_client", lambda: Boom())
    rag_tools._INDEX.clear()
    assert rag_tools.rag_search("react", 3, at.RESUME_DIR) and rag_tools.BACKEND == "tfidf"
