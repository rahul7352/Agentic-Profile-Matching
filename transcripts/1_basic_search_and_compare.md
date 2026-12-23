# Scenario 1_basic_search_and_compare: Natural-language search → side-by-side comparison

### Turn 1 — user
> Find me candidates with React and 3+ years experience

<details><summary>Agent trace</summary>

```text
📄 parse_jd: short search query, 9 words, sections: overview
🔧 extract_requirements(jd='Find me candidates with React and 3+ years expe…) → must=['react'] nice=[] years=3
🔧 list_files(directory='C:\\MyWrkspc\\AirtribeProjects\\Agentic-Profile…) → 100 resumes
🔧 rag_search(query='react reactjs react.js', top_k=200) → 65 candidates (hybrid BM25 + tfidf vectors, RRF)
📊 Round 1 — scored 65 resumes deterministically (must/nice/experience/depth); kept top 10. #1 Sofia Gupta 0.99
📝 generate_report: round=screen, 1288 chars
```
</details>

### Turn 1 — agent

## Round 1 — screening results (requirements v1)

**Role:** Candidate search

- **Must-have:** React
- **Total experience:** ≥ 3 yrs

Searched **100** resumes → hybrid retrieval surfaced **65** → showing the top **10**.

| # | Candidate | Score | Yrs | Must-haves | Main gaps |
|---|---|---|---|---|---|
| 1 | Sofia Gupta (`cand_086`) | **0.99** | 10.9 | 1/1 | — |
| 2 | Manish Saxena (`cand_087`) | **0.98** | 8.9 | 1/1 | — |
| 3 | Siddharth Lopez (`cand_010`) | **0.98** | 8.6 | 1/1 | — |
| 4 | Daniel Chopra (`cand_047`) | **0.98** | 8.1 | 1/1 | — |
| 5 | Divya Sharma (`cand_045`) | **0.97** | 7.9 | 1/1 | — |
| 6 | Mohit Agarwal (`cand_013`) | **0.97** | 8.9 | 1/1 | — |
| 7 | Gaurav Kapoor (`cand_031`) | **0.97** | 7.7 | 1/1 | — |
| 8 | Daniel Novak (`cand_027`) | **0.97** | 7.5 | 1/1 | — |
| 9 | Manish Verma (`cand_089`) | **0.97** | 6.9 | 1/1 | — |
| 10 | Rahul Bose (`cand_044`) | **0.97** | 7.9 | 1/1 | — |

- **Sofia Gupta** — strengths: React; Total experience ≥ 3 yrs. Gaps: —.

- **Manish Saxena** — strengths: React; Total experience ≥ 3 yrs. Gaps: —.

- **Siddharth Lopez** — strengths: React; Total experience ≥ 3 yrs. Gaps: —.

_Try: “compare the top 3”, “why did #1 outrank #2?”, “make Kubernetes a must-have”, “deep analysis of the top 10”, “final recommendation”._

### Turn 2 — user
> Compare the top 3 matches side by side

<details><summary>Agent trace</summary>

```text
🧭 router: intent=compare refs=['cand_086', 'cand_087', 'cand_010'] (rules)
🔧 compare_candidates(candidate_ids=['cand_086', 'cand_087', 'cand_010']) → 3 candidates compared
```
</details>

### Turn 2 — agent

### Head-to-head comparison

| Dimension | Sofia Gupta (`cand_086`) | Manish Saxena (`cand_087`) | Siddharth Lopez (`cand_010`) |
|---|---|---|---|
| **Overall score** | **0.99** | **0.98** | **0.98** |
| Total experience | 10.9 yrs | 8.9 yrs | 8.6 yrs |
| React | ✅ | ✅ | ✅ |
| Total experience ≥ 3 yrs | ✅ 10.9 yrs | ✅ 8.9 yrs | ✅ 8.6 yrs |
| Depth of evidence | 0.95 | 0.97 | 0.96 |

**Sofia Gupta** and **Manish Saxena** are effectively tied (0.99 vs 0.98). Edges by dimension: experience → Sofia Gupta; depth → Manish Saxena.
