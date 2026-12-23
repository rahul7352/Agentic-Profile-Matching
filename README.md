# LangGraph Resume-Matching Agent (Milestone 3)

A conversational hiring assistant built as a **LangGraph state machine**. It reads a job description, searches 100 resumes
(PDF/DOCX/TXT) with the file-system tools (M1) and hybrid RAG search (M2), ranks candidates with **explainable, evidence-backed
scores**, lets the recruiter refine requirements mid-conversation, and runs a 3-round screen ending in hire / no-hire recommendations.

```bash
pip install -r requirements.txt
python generate_data.py                      # (already included) 100 synthetic resumes + ground truth
streamlit run app.py                         # chat UI with live agent trace
python chat_cli.py --jd data/jd_senior_react.txt --trace      # or the CLI
pytest -q                                    # 32 tests incl. 10 conversation flows
python run_scenarios.py                      # regenerates transcripts/*.md
python evaluate.py                           # precision@k / nDCG vs a keyword baseline
python make_diagram.py                       # regenerates docs/state_machine.png
```
No API key needed. For the demo, use **Cohere**:

```bash
export COHERE_API_KEY=...            # that's it; Cohere is auto-selected
# optional: COHERE_MODEL=command-a-03-2025   COHERE_EMBED_MODEL=embed-v4.0   (OPENAI_API_KEY also supported via LLM_PROVIDER=openai)
streamlit run app.py                 # sidebar shows: “LLM-assisted (cohere: command-a-03-2025)”
```
With Cohere on, the LLM routes intents, extracts requirements, judges depth in Round 2, writes interview questions, and the hybrid search uses **Cohere embeddings** (the agent trace shows `BM25 + cohere vectors`). Every LLM/embedding call has a deterministic fallback, so a rate limit never breaks the conversation.

## Rubric map

| Requirement | Where |
|---|---|
| **A1 State design** (history, JD understanding, shortlist + reasoning) | `schemas.AgentState`: `messages`, `requirements` (+`previous_requirements`), `shortlist` (rows with evidence), `ranking_history`, `analyses`, `recommendations` |
| **A2 Workflow** START→Parse JD→Extract→Search→Rank→Report→Human feedback→END | `matching_agent.build_graph()`; diagram below |
| **A3 Tools**: file tools, RAG, `extract_requirements`, `compare_candidates`, `generate_interview_questions` | `agent_tools.TOOLS` (typed LangChain `@tool`s), `tools/fs_tools.py`, `tools/rag_tools.py` |
| **B1 Conversational interface** (“React and 3+ yrs”, “compare top 3”, “why John > Jane?”) | `classify_intent` router (`intents.py`; LLM-first, rule fallback), pronoun/ordinal references (“his gaps”, “the third candidate”), resume lookups (“does John have AWS?”), reject/restore candidates, tool-using agent loop for free-form questions + `chat_cli.py` / `app.py` |
| **B2 Iterative refinement** + re-rank + explain | `apply_refinement` → `search_resumes` → `rank_candidates`; `reporting.explain_change` attributes every rank move to a requirement |
| **C1 Multi-round** 100→10→deep→hire/no-hire | Round 1 `rank_candidates`; Round 2 `deep_dispatch ⇒ analyze_candidate ×N (Send) → collect_deep`; Round 3 `final_recommendation` |
| **C2 Explainability** reports, strengths/gaps, suggestions for borderline | `reporting.py`; per-row evidence quotes; `agent_tools.decide()` → improvement suggestions |

## State machine
![state machine](docs/state_machine.png)

(`docs/state_machine.mmd` has the Mermaid export; `docs/state_machine.svg` is vector.) `human_feedback` uses LangGraph `interrupt()` with a `MemorySaver` checkpointer, so the conversation is a real resumable graph, not a `while` loop.

## Key design decisions
1. **Explainability by construction.** `total = Σ row.contribution`; each requirement row = weight × satisfaction with a quoted resume line as evidence. “Why did John outrank Jane?” and “why did the ranking change?” are exact contribution diffs.
2. **Evidence tiers, not keyword counts.** Role evidence (1.0) > project (0.6) > skills-list only (0.35) > related skill (0.3) > none. Years come from dated roles (merged intervals), so keyword stuffers (“10+ yrs React” in the summary, Java roles) get no credit and are flagged. `ReactJS`/`React.js` count; React Native doesn’t.
3. **Deterministic backbone + LLM where it adds value.** Reproducible tests and demo; the LLM only routes, extracts, judges depth and phrases. Any failure falls back automatically.
4. **Cheap first, deep later.** Round 1 uses no per-resume LLM calls; Round 2 spends effort on 10 resumes in parallel; Round 3 applies explicit thresholds (HIRE ≥0.72 with no missing must-have and ≤1 partial; NO-HIRE <0.50 or ≥2 missing).
5. **Untrusted input.** Resumes may contain text aimed at AI screeners; it is flagged, stripped before any LLM call, and a flagged candidate cannot be auto-recommended. File loading is confined to the project folder.
6. **Fairness guardrail.** Scoring uses job-relevant evidence only; name, age, gender, photo are never inputs; LLM prompts forbid inferring protected attributes. Decisions are recommendations for a human.

## Results (synthetic data, ground truth known)
Relevant = ≥3 years of *role-evidenced* React (32 of 100 resumes); dataset includes keyword-stuffers, wording variants, React-Native-only, career gaps, undated and adjacent-framework resumes.

| Method | precision@10 | nDCG@10 | precision@30 | stuffers in top 30 |
|---|---|---|---|---|
| keyword-count baseline | 0.90 | 0.548 | 0.90 | 0 |
| **matching agent (Round 1)** | **1.00** | **0.755** | **1.00** | 0 |

Retrieval recall matters: at top-50 the hybrid search surfaced only 19/32 relevant resumes, so retrieval depth is now recall-oriented (200) and the cheap scorer does the precise filtering.
`transcripts/` contains the 10 scenario conversations (with traces); `reports/` is where “done” writes the final and per-candidate reports.

## Review
`REVIEW.md` is an independent code review with a rubric scorecard, 11 findings (corrupt-file crash, prompt injection, path traversal, unused file tool, pronoun follow-ups, …), the fixes, and the gaps that remain.

## Limitations / honest notes
- `tools/fs_tools.py` and `tools/rag_tools.py` are drop-in stand-ins for your Milestone 1/2 code (same function names). Swap in your own implementations if you prefer; the agent only depends on `read_file/list_files/write_file/search_in_file` and `rag_search(query, top_k)`.
- The dense half of hybrid search is TF-IDF cosine (offline). Replace `_dense_scores` with OpenAI/Cohere embeddings for true semantic matching.
- The Cohere/OpenAI calls could not be made from the offline build environment. The Cohere paths (chat with JSON mode, embed) were checked against the SDK v7 method signatures and tested with a fake client (`tests/test_cohere_mock.py`); a first real call may need a model-name tweak via `COHERE_MODEL`/`COHERE_EMBED_MODEL`.
- The skill taxonomy is a curated list (~50 skills). Unknown skills supplied via the LLM path pass through as plain keywords.
- The 100 resumes are synthetic. Real resumes (multi-column PDFs, scanned images) need better parsing/OCR.
