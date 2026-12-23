# Scenario 3_iterative_refinement: Mid-conversation requirement changes with ranking-change explanations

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
> make Kubernetes a must-have

<details><summary>Agent trace</summary>

```text
🧭 router: intent=refine (rules)
✏️ requirements v1 → v2: **Kubernetes** is now a must-have
🔧 list_files(directory='C:\\MyWrkspc\\AirtribeProjects\\Agentic-Profile…) → 100 resumes
🔧 rag_search(query='react reactjs react.js kubernetes k8s', top_k=200) → 70 candidates (hybrid BM25 + tfidf vectors, RRF)
📊 Round 1 — scored 70 resumes deterministically (must/nice/experience/depth); kept top 10. #1 Siddharth Lopez 0.79
📝 generate_report: round=screen, 2524 chars
```
</details>

### Turn 2 — agent

## Round 1 — screening results (requirements v2)

**Requirement changes:** **Kubernetes** is now a must-have

**Ranking changes after requirements v1 → v2:**
- ⬆️ **Siddharth Lopez** #3 → #1 (score -0.19) — new requirement **Kubernetes** ⚠️ (+0.10; Listed in skills/summary but no role or project evidence)
- ⬆️ **Divya Sharma** #5 → #2 (score -0.19) — new requirement **Kubernetes** ⚠️ (+0.10; Listed in skills/summary but no role or project evidence)
- ⬇️ **Sofia Gupta** #1 → #3 (score -0.21) — new requirement **Kubernetes** ⚠️ (+0.10; Listed in skills/summary but no role or project evidence)
- ⬆️ **Liam Reddy** enters the top 10 at #4 (0.77)
- ⬆️ **Amit Desai** enters the top 10 at #5 (0.76)
- ⬇️ **Daniel Chopra** #4 → #6 (score -0.21) — new requirement **Kubernetes** ⚠️ (+0.09; Related skill only: Docker)
- ⬆️ **Kunal Joshi** enters the top 10 at #7 (0.76)
- ⬆️ **Yusuf Haddad** enters the top 10 at #8 (0.76)
- ⬆️ **Sara Joshi** enters the top 10 at #9 (0.75)
- ⬆️ **Rohan Sharma** enters the top 10 at #10 (0.74)
- ⬇️ **Manish Saxena** #2 → out of the top 10
- ⬇️ **Mohit Agarwal** #6 → out of the top 10
- ⬇️ **Gaurav Kapoor** #7 → out of the top 10

**Role:** Candidate search

- **Must-have:** React, Kubernetes
- **Total experience:** ≥ 3 yrs

Searched **100** resumes → hybrid retrieval surfaced **70** → showing the top **10**.

| # | Candidate | Score | Yrs | Must-haves | Main gaps |
|---|---|---|---|---|---|
| 1 | Siddharth Lopez (`cand_010`) | **0.79** | 8.6 | 1/2 | Kubernetes |
| 2 | Divya Sharma (`cand_045`) | **0.78** | 7.9 | 1/2 | Kubernetes |
| 3 | Sofia Gupta (`cand_086`) | **0.78** | 10.9 | 1/2 | Kubernetes |
| 4 | Liam Reddy (`cand_090`) | **0.77** | 6.8 | 1/2 | Kubernetes |
| 5 | Amit Desai (`cand_046`) | **0.76** | 8.9 | 1/2 | Kubernetes |
| 6 | Daniel Chopra (`cand_047`) | **0.76** | 8.1 | 1/2 | Kubernetes |
| 7 | Kunal Joshi (`cand_093`) | **0.76** | 6.7 | 1/2 | Kubernetes |
| 8 | Yusuf Haddad (`cand_053`) | **0.76** | 5.7 | 1/2 | Kubernetes |
| 9 | Sara Joshi (`cand_083`) | **0.75** | 5.8 | 1/2 | Kubernetes |
| 10 | Rohan Sharma (`cand_052`) | **0.74** | 5.8 | 1/2 | Kubernetes |

- **Siddharth Lopez** — strengths: React; Total experience ≥ 3 yrs. Gaps: Kubernetes.

- **Divya Sharma** — strengths: React; Total experience ≥ 3 yrs. Gaps: Kubernetes.

- **Sofia Gupta** — strengths: React; Total experience ≥ 3 yrs. Gaps: Kubernetes.

_Try: “compare the top 3”, “why did #1 outrank #2?”, “make Kubernetes a must-have”, “deep analysis of the top 10”, “final recommendation”._

### Turn 3 — user
> actually drop the years requirement and make Docker nice to have

<details><summary>Agent trace</summary>

```text
🧭 router: intent=refine (rules)
✏️ requirements v2 → v3: removed the years-of-experience requirement; **Docker** is now nice-to-have
🔧 list_files(directory='C:\\MyWrkspc\\AirtribeProjects\\Agentic-Profile…) → 100 resumes
🔧 rag_search(query='react reactjs react.js kubernetes k8s docker', top_k=200) → 88 candidates (hybrid BM25 + tfidf vectors, RRF)
📊 Round 1 — scored 88 resumes deterministically (must/nice/experience/depth); kept top 10. #1 Hannah Haddad 0.64
📝 generate_report: round=screen, 2380 chars
```
</details>

### Turn 3 — agent

## Round 1 — screening results (requirements v3)

**Requirement changes:** removed the years-of-experience requirement; **Docker** is now nice-to-have

**Ranking changes after requirements v2 → v3:**
- ⬆️ **Hannah Haddad** enters the top 10 at #1 (0.64)
- ⬆️ **Hannah Das** enters the top 10 at #2 (0.63)
- ⬆️ **Kunal Tanaka** enters the top 10 at #3 (0.63)
- ⬆️ **Sara Joshi** #9 → #4 (score -0.12) — new requirement **Docker** ⚠️ (+0.07; Listed in skills/summary but no role or project evidence); dropped **Total experience ≥ 3 yrs** (-0.21)
- ⬆️ **Daniel Chopra** #6 → #5 (score -0.14) — new requirement **Docker** ⚠️ (+0.07; Listed in skills/summary but no role or project evidence); dropped **Total experience ≥ 3 yrs** (-0.22)
- ⬆️ **Mohit Joshi** enters the top 10 at #6 (0.61)
- ⬆️ **Aditya Iyer** enters the top 10 at #7 (0.61)
- ⬆️ **Sneha Verma** enters the top 10 at #8 (0.60)
- ⬆️ **Neha Walker** enters the top 10 at #9 (0.60)
- ⬆️ **Mohit Agarwal** enters the top 10 at #10 (0.60)
- ⬇️ **Siddharth Lopez** #1 → out of the top 10
- ⬇️ **Divya Sharma** #2 → out of the top 10
- ⬇️ **Sofia Gupta** #3 → out of the top 10

**Role:** Candidate search

- **Must-have:** React, Kubernetes
- **Nice-to-have:** Docker

Searched **100** resumes → hybrid retrieval surfaced **88** → showing the top **10**.

| # | Candidate | Score | Yrs | Must-haves | Main gaps |
|---|---|---|---|---|---|
| 1 | Hannah Haddad (`cand_073`) | **0.64** | 7.9 | 1/2 | React |
| 2 | Hannah Das (`cand_030`) | **0.63** | 10.9 | 1/2 | React |
| 3 | Kunal Tanaka (`cand_072`) | **0.63** | 6.3 | 1/2 | React |
| 4 | Sara Joshi (`cand_083`) | **0.63** | 5.8 | 1/2 | Kubernetes |
| 5 | Daniel Chopra (`cand_047`) | **0.62** | 8.1 | 1/2 | Kubernetes |
| 6 | Mohit Joshi (`cand_067`) | **0.61** | 5.9 | 1/2 | React |
| 7 | Aditya Iyer (`cand_082`) | **0.61** | 4.8 | 1/2 | Kubernetes |
| 8 | Sneha Verma (`cand_041`) | **0.60** | 3.9 | 1/2 | Kubernetes |
| 9 | Neha Walker (`cand_008`) | **0.60** | 4.7 | 1/2 | React |
| 10 | Mohit Agarwal (`cand_013`) | **0.60** | 8.9 | 1/2 | Kubernetes |

- **Hannah Haddad** — strengths: Kubernetes. Gaps: React.

- **Hannah Das** — strengths: Kubernetes. Gaps: React.

- **Kunal Tanaka** — strengths: Kubernetes. Gaps: React.

_Try: “compare the top 3”, “why did #1 outrank #2?”, “make Kubernetes a must-have”, “deep analysis of the top 10”, “final recommendation”._

### Turn 4 — user
> Why did the ranking change?

<details><summary>Agent trace</summary>

```text
🧭 router: intent=explain (rules)
🧮 explain_node: ranking diff between requirement versions
```
</details>

### Turn 4 — agent

**Ranking changes after requirements v2 → v3:**
- ⬆️ **Hannah Haddad** enters the top 10 at #1 (0.64)
- ⬆️ **Hannah Das** enters the top 10 at #2 (0.63)
- ⬆️ **Kunal Tanaka** enters the top 10 at #3 (0.63)
- ⬆️ **Sara Joshi** #9 → #4 (score -0.12) — new requirement **Docker** ⚠️ (+0.07; Listed in skills/summary but no role or project evidence); dropped **Total experience ≥ 3 yrs** (-0.21)
- ⬆️ **Daniel Chopra** #6 → #5 (score -0.14) — new requirement **Docker** ⚠️ (+0.07; Listed in skills/summary but no role or project evidence); dropped **Total experience ≥ 3 yrs** (-0.22)
- ⬆️ **Mohit Joshi** enters the top 10 at #6 (0.61)
- ⬆️ **Aditya Iyer** enters the top 10 at #7 (0.61)
- ⬆️ **Sneha Verma** enters the top 10 at #8 (0.60)
- ⬆️ **Neha Walker** enters the top 10 at #9 (0.60)
- ⬆️ **Mohit Agarwal** enters the top 10 at #10 (0.60)
- ⬇️ **Siddharth Lopez** #1 → out of the top 10
- ⬇️ **Divya Sharma** #2 → out of the top 10
- ⬇️ **Sofia Gupta** #3 → out of the top 10
