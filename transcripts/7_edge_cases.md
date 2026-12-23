# Scenario 7_edge_cases: Vague input, unknown request, premature commands

### Turn 1 — user
> hello there

<details><summary>Agent trace</summary>

```text
📄 parse_jd: short search query, 2 words, sections: overview
🔧 extract_requirements(jd='hello there') → must=[] nice=[] years=—
❓ no criteria found — asking the user to clarify
```
</details>

### Turn 1 — agent

I couldn't find any searchable requirements (skills, years of experience) in that. Paste a job description, describe the role (e.g. “React, TypeScript, 4+ years”), or load one from a file with `@data/jd_senior_react.txt` (also `jd_devops.txt`, `jd_java_backend.txt`).

### Turn 2 — user
> compare the top 3

<details><summary>Agent trace</summary>

```text
🧭 router: intent=chat (rules)
```
</details>

### Turn 2 — agent

I don't have a shortlist yet. Paste a job description (or a short search like “React, 3+ years”) and I'll build one.

### Turn 3 — user
> I need a Node.js developer with 4+ years of experience

<details><summary>Agent trace</summary>

```text
🧭 router: intent=new_search (rules)
🔧 extract_requirements(jd='I need a Node.js developer with 4+ years of exp…) → must=['node.js'] years=4
✏️ requirements v1 → v2: new search: Node.js, ≥4 yrs
🔧 list_files(directory='C:\\MyWrkspc\\AirtribeProjects\\Agentic-Profile…) → 100 resumes
🔧 rag_search(query='node.js nodejs node', top_k=200) → 6 candidates (hybrid BM25 + tfidf vectors, RRF)
↩️ retrieval returned few hits — widening to the full corpus
📊 Round 1 — scored 100 resumes deterministically (must/nice/experience/depth); kept top 10. #1 Mohit Agarwal 0.91
📝 generate_report: round=screen, 1372 chars
```
</details>

### Turn 3 — agent

## Round 1 — screening results (requirements v2)

**Requirement changes:** new search: Node.js, ≥4 yrs

**Role:** Node

- **Must-have:** Node.js
- **Total experience:** ≥ 4 yrs

Searched **100** resumes → hybrid retrieval surfaced **100** → showing the top **10**.

| # | Candidate | Score | Yrs | Must-haves | Main gaps |
|---|---|---|---|---|---|
| 1 | Mohit Agarwal (`cand_013`) | **0.91** | 8.9 | 1/1 | — |
| 2 | Rahul Bose (`cand_044`) | **0.91** | 7.9 | 1/1 | — |
| 3 | Yusuf Haddad (`cand_053`) | **0.90** | 5.7 | 1/1 | — |
| 4 | Rohan Sharma (`cand_052`) | **0.90** | 5.8 | 1/1 | — |
| 5 | Lucas Sharma (`cand_039`) | **0.88** | 4.5 | 1/1 | — |
| 6 | Sneha Desai (`cand_034`) | **0.85** | 3.3 | 1/1 | Total experience ≥ 4 yrs |
| 7 | Priya Nair (`cand_059`) | **0.24** | 12.9 | 0/1 | Node.js |
| 8 | Hannah Das (`cand_030`) | **0.24** | 10.9 | 0/1 | Node.js |
| 9 | Sofia Gupta (`cand_086`) | **0.24** | 10.9 | 0/1 | Node.js |
| 10 | Sneha Ghosh (`cand_080`) | **0.23** | 9.9 | 0/1 | Node.js |

- **Mohit Agarwal** — strengths: Node.js; Total experience ≥ 4 yrs. Gaps: —.

- **Rahul Bose** — strengths: Node.js; Total experience ≥ 4 yrs. Gaps: —.

- **Yusuf Haddad** — strengths: Node.js; Total experience ≥ 4 yrs. Gaps: —.

_Try: “compare the top 3”, “why did #1 outrank #2?”, “make Kubernetes a must-have”, “deep analysis of the top 10”, “final recommendation”._

### Turn 4 — user
> what's the weather like?

<details><summary>Agent trace</summary>

```text
🧭 router: intent=chat (rules)
```
</details>

### Turn 4 — agent

I can: **refine** requirements (“make Kubernetes a must-have”, “drop GraphQL”, “at least 5 years”), **compare** (“compare the top 3 side by side”), **explain** (“why did John rank higher than Jane?”, “what changed?”), **go deeper** (“deep analysis of the top 10”), **prepare interviews** (“interview questions for #2”), **decide** (“final recommendation”), or say **done** to save reports.
