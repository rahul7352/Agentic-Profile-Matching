# Scenario 10_verification_and_custom_skills: Claim verification in deep analysis; skills outside the taxonomy

### Turn 1 — user
> @data/jd_senior_react.txt

<details><summary>Agent trace</summary>

```text
🔧 read_file(path='C:\\MyWrkspc\\AirtribeProjects\\Agentic-Profile…) → 538 chars
📄 parse_jd: job description, 85 words, sections: overview, about the role, responsibilities, requirements, nice to have
🔧 extract_requirements(jd="Senior React Engineer\n\nAbout the role:\nWe ar…) → must=['react', 'typescript', 'graphql', 'jest'] nice=['next.js', 'aws', 'kubernetes'] years=5
🔧 list_files(directory='C:\\MyWrkspc\\AirtribeProjects\\Agentic-Profile…) → 100 resumes
🔧 rag_search(query='react reactjs react.js typescript graphql jest …, top_k=200) → 90 candidates (hybrid BM25 + tfidf vectors, RRF)
📊 Round 1 — scored 90 resumes deterministically (must/nice/experience/depth); kept top 10. #1 John Mitchell 0.76
📝 generate_report: round=screen, 1504 chars
```
</details>

### Turn 1 — agent

## Round 1 — screening results (requirements v1)

**Role:** Senior React Engineer

- **Must-have:** React, TypeScript, GraphQL, Jest
- **Skill experience:** React ≥ 3 yrs
- **Total experience:** ≥ 5 yrs
- **Nice-to-have:** Next.js, AWS, Kubernetes
- **Education:** Bachelor's degree

Searched **100** resumes → hybrid retrieval surfaced **90** → showing the top **10**.

| # | Candidate | Score | Yrs | Must-haves | Main gaps |
|---|---|---|---|---|---|
| 1 | John Mitchell (`cand_012`) | **0.76** | 5.8 | 4/4 | — |
| 2 | Aarav Silva (`cand_037`) | **0.76** | 5.8 | 4/4 | — |
| 3 | Sofia Gupta (`cand_086`) | **0.73** | 10.9 | 3/4 | GraphQL |
| 4 | Divya Sharma (`cand_045`) | **0.73** | 7.9 | 3/4 | TypeScript |
| 5 | Yusuf Sharma (`cand_063`) | **0.72** | 3.9 | 4/4 | Total experience ≥ 5 yrs |
| 6 | Sara Joshi (`cand_083`) | **0.72** | 5.8 | 3/4 | Jest |
| 7 | Manish Saxena (`cand_087`) | **0.71** | 8.9 | 3/4 | GraphQL |
| 8 | Yusuf Haddad (`cand_053`) | **0.70** | 5.7 | 3/4 | Jest |
| 9 | Liam Reddy (`cand_090`) | **0.70** | 6.8 | 3/4 | TypeScript |
| 10 | Gaurav Kapoor (`cand_031`) | **0.70** | 7.7 | 3/4 | GraphQL |

- **John Mitchell** — strengths: React ≥ 3 yrs; TypeScript; GraphQL. Gaps: —.

- **Aarav Silva** — strengths: React ≥ 3 yrs; TypeScript; GraphQL. Gaps: —.

- **Sofia Gupta** — strengths: React ≥ 3 yrs; TypeScript; Jest. Gaps: GraphQL.

_Try: “compare the top 3”, “why did #1 outrank #2?”, “make Kubernetes a must-have”, “deep analysis of the top 10”, “final recommendation”._

### Turn 2 — user
> deep analysis of the top 3

<details><summary>Agent trace</summary>

```text
🧭 router: intent=deep_dive (rules)
🔬 Round 2 — fan-out: analysing 3 resumes in parallel (LangGraph Send)
   ↳ search_in_file verified 3 must-have claim(s) for John Mitchell
   ↳ analysed John Mitchell: depth 0.81, 0 red flag(s), 4 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Sofia Gupta
   ↳ analysed Sofia Gupta: depth 0.82, 0 red flag(s), 5 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Aarav Silva
   ↳ analysed Aarav Silva: depth 0.75, 1 red flag(s), 5 interview Qs
🔬 collect_deep: re-ranked 3 candidates using deep evidence
📝 generate_report: round=deep, 1394 chars
```
</details>

### Turn 2 — agent

## Round 2 — deep analysis of the top 3

| # | Candidate | Score | Yrs | Must-haves | Main gaps |
|---|---|---|---|---|---|
| 1 | John Mitchell (`cand_012`) | **0.78** | 5.8 | 4/4 | — |
| 2 | Aarav Silva (`cand_037`) | **0.77** | 5.8 | 4/4 | — |
| 3 | Sofia Gupta (`cand_086`) | **0.75** | 10.9 | 3/4 | GraphQL |

### 1. John Mitchell — 0.78

5.8 yrs across 3 roles; recent role uses the target stack; clear seniority growth.

**Verified in resume text:** React: 10 matching line(s); TypeScript: 2 matching line(s); GraphQL: 2 matching line(s)

**Strengths:** React ≥ 3 yrs; TypeScript; GraphQL; Jest

**Gaps:** —

### 2. Aarav Silva — 0.77

5.8 yrs across 3 roles; recent role uses the target stack; clear seniority growth.

**Red flags:** Employment gap of ~26 months (2021–2023)

**Verified in resume text:** React: 8 matching line(s); TypeScript: 3 matching line(s); GraphQL: 2 matching line(s)

**Strengths:** React ≥ 3 yrs; TypeScript; GraphQL; Jest

**Gaps:** —

### 3. Sofia Gupta — 0.75

10.9 yrs across 3 roles; recent role uses the target stack; clear seniority growth.

**Verified in resume text:** React: 8 matching line(s); TypeScript: 2 matching line(s); GraphQL: 1 matching line(s)

**Strengths:** React ≥ 3 yrs; TypeScript; Jest; Total experience ≥ 5 yrs

**Gaps:** GraphQL

_Next: “final recommendation”, “interview questions for <name>”, or ask for a full report on someone._

### Turn 3 — user
> make Elixir a must-have

<details><summary>Agent trace</summary>

```text
🧭 router: intent=refine (rules)
✏️ requirements v1 → v2: **Elixir** is now a must-have
🔧 list_files(directory='C:\\MyWrkspc\\AirtribeProjects\\Agentic-Profile…) → 100 resumes
🔧 rag_search(query='react reactjs react.js typescript graphql jest …, top_k=200) → 90 candidates (hybrid BM25 + tfidf vectors, RRF)
📊 Round 1 — scored 90 resumes deterministically (must/nice/experience/depth); kept top 10. #1 John Mitchell 0.66
📝 generate_report: round=screen, 2079 chars
```
</details>

### Turn 3 — agent

## Round 1 — screening results (requirements v2)

**Requirement changes:** **Elixir** is now a must-have

**Ranking changes after requirements v1 → v2:**
- ⬆️ **Divya Sharma** enters the top 10 at #4 (0.64)
- ⬆️ **Sara Joshi** enters the top 10 at #5 (0.63)
- ⬆️ **Manish Saxena** enters the top 10 at #6 (0.63)
- ⬆️ **Yusuf Haddad** enters the top 10 at #7 (0.62)
- ⬆️ **Yusuf Sharma** enters the top 10 at #8 (0.62)
- ⬆️ **Liam Reddy** enters the top 10 at #9 (0.62)
- ⬆️ **Gaurav Kapoor** enters the top 10 at #10 (0.61)

**Role:** Senior React Engineer

- **Must-have:** React, TypeScript, GraphQL, Jest, Elixir
- **Skill experience:** React ≥ 3 yrs
- **Total experience:** ≥ 5 yrs
- **Nice-to-have:** Next.js, AWS, Kubernetes
- **Education:** Bachelor's degree

Searched **100** resumes → hybrid retrieval surfaced **90** → showing the top **10**.

| # | Candidate | Score | Yrs | Must-haves | Main gaps |
|---|---|---|---|---|---|
| 1 | John Mitchell (`cand_012`) | **0.66** | 5.8 | 4/5 | Elixir |
| 2 | Aarav Silva (`cand_037`) | **0.66** | 5.8 | 4/5 | Elixir |
| 3 | Sofia Gupta (`cand_086`) | **0.65** | 10.9 | 3/5 | GraphQL, Elixir |
| 4 | Divya Sharma (`cand_045`) | **0.64** | 7.9 | 3/5 | TypeScript, Elixir |
| 5 | Sara Joshi (`cand_083`) | **0.63** | 5.8 | 3/5 | Jest, Elixir |
| 6 | Manish Saxena (`cand_087`) | **0.63** | 8.9 | 3/5 | GraphQL, Elixir |
| 7 | Yusuf Haddad (`cand_053`) | **0.62** | 5.7 | 3/5 | Jest, Elixir |
| 8 | Yusuf Sharma (`cand_063`) | **0.62** | 3.9 | 4/5 | Elixir, Total experience ≥ 5 yrs |
| 9 | Liam Reddy (`cand_090`) | **0.62** | 6.8 | 3/5 | TypeScript, Elixir |
| 10 | Gaurav Kapoor (`cand_031`) | **0.61** | 7.7 | 3/5 | GraphQL, Elixir |

- **John Mitchell** — strengths: React ≥ 3 yrs; TypeScript; GraphQL. Gaps: Elixir.

- **Aarav Silva** — strengths: React ≥ 3 yrs; TypeScript; GraphQL. Gaps: Elixir.

- **Sofia Gupta** — strengths: React ≥ 3 yrs; TypeScript; Jest. Gaps: GraphQL, Elixir.

_Try: “compare the top 3”, “why did #1 outrank #2?”, “make Kubernetes a must-have”, “deep analysis of the top 10”, “final recommendation”._
