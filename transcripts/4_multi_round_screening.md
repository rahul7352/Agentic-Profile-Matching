# Scenario 4_multi_round_screening: 100 → 10 → deep analysis → hire / no-hire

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
> Do a deep analysis of the top 10

<details><summary>Agent trace</summary>

```text
🧭 router: intent=deep_dive (rules)
🔬 Round 2 — fan-out: analysing 10 resumes in parallel (LangGraph Send)
   ↳ search_in_file verified 3 must-have claim(s) for Yusuf Sharma
   ↳ analysed Yusuf Sharma: depth 0.67, 0 red flag(s), 4 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Sofia Gupta
   ↳ analysed Sofia Gupta: depth 0.82, 0 red flag(s), 5 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Liam Reddy
   ↳ analysed Liam Reddy: depth 0.84, 0 red flag(s), 5 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Aarav Silva
   ↳ analysed Aarav Silva: depth 0.75, 1 red flag(s), 5 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Sara Joshi
   ↳ analysed Sara Joshi: depth 0.82, 0 red flag(s), 5 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Yusuf Haddad
   ↳ analysed Yusuf Haddad: depth 0.78, 0 red flag(s), 5 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Gaurav Kapoor
   ↳ analysed Gaurav Kapoor: depth 0.80, 1 red flag(s), 6 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Manish Saxena
   ↳ analysed Manish Saxena: depth 0.90, 0 red flag(s), 5 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for John Mitchell
   ↳ analysed John Mitchell: depth 0.81, 0 red flag(s), 4 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Divya Sharma
   ↳ analysed Divya Sharma: depth 0.91, 0 red flag(s), 5 interview Qs
🔬 collect_deep: re-ranked 10 candidates using deep evidence; order changed for 2
📝 generate_report: round=deep, 4196 chars
```
</details>

### Turn 2 — agent

## Round 2 — deep analysis of the top 10

| # | Candidate | Score | Yrs | Must-haves | Main gaps |
|---|---|---|---|---|---|
| 1 | John Mitchell (`cand_012`) | **0.78** | 5.8 | 4/4 | — |
| 2 | Aarav Silva (`cand_037`) | **0.77** | 5.8 | 4/4 | — |
| 3 | Sofia Gupta (`cand_086`) | **0.75** | 10.9 | 3/4 | GraphQL |
| 4 | Divya Sharma (`cand_045`) | **0.74** | 7.9 | 3/4 | TypeScript |
| 5 | Yusuf Sharma (`cand_063`) | **0.73** | 3.9 | 4/4 | Total experience ≥ 5 yrs |
| 6 | Sara Joshi (`cand_083`) | **0.73** | 5.8 | 3/4 | Jest |
| 7 | Yusuf Haddad (`cand_053`) | **0.73** | 5.7 | 3/4 | Jest |
| 8 | Manish Saxena (`cand_087`) | **0.72** | 8.9 | 3/4 | GraphQL |
| 9 | Liam Reddy (`cand_090`) | **0.72** | 6.8 | 3/4 | TypeScript |
| 10 | Gaurav Kapoor (`cand_031`) | **0.70** | 7.7 | 3/4 | GraphQL |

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

### 4. Divya Sharma — 0.74

7.9 yrs across 3 roles; recent role uses the target stack; clear seniority growth.

**Verified in resume text:** React: 13 matching line(s); TypeScript: 1 matching line(s); GraphQL: 4 matching line(s)

**Strengths:** React ≥ 3 yrs; GraphQL; Jest; Total experience ≥ 5 yrs

**Gaps:** TypeScript

### 5. Yusuf Sharma — 0.73

3.9 yrs across 2 roles; recent role uses the target stack; flat title progression.

**Verified in resume text:** React: 8 matching line(s); TypeScript: 2 matching line(s); GraphQL: 1 matching line(s)

**Strengths:** React ≥ 3 yrs; TypeScript; GraphQL; Jest

**Gaps:** Total experience ≥ 5 yrs

### 6. Sara Joshi — 0.73

5.8 yrs across 3 roles; recent role uses the target stack; clear seniority growth.

**Verified in resume text:** React: 12 matching line(s); TypeScript: 2 matching line(s); GraphQL: 2 matching line(s)

**Strengths:** React ≥ 3 yrs; TypeScript; GraphQL; Total experience ≥ 5 yrs

**Gaps:** Jest

### 7. Yusuf Haddad — 0.73

5.7 yrs across 3 roles; recent role uses the target stack; clear seniority growth.

**Verified in resume text:** React: 10 matching line(s); TypeScript: 3 matching line(s); GraphQL: 2 matching line(s)

**Strengths:** React ≥ 3 yrs; TypeScript; GraphQL; Total experience ≥ 5 yrs

**Gaps:** Jest

### 8. Manish Saxena — 0.72

8.9 yrs across 3 roles; recent role uses the target stack; clear seniority growth.

**Verified in resume text:** React: 12 matching line(s); TypeScript: 4 matching line(s); GraphQL: 1 matching line(s)

**Strengths:** React ≥ 3 yrs; TypeScript; Jest; Total experience ≥ 5 yrs

**Gaps:** GraphQL

### 9. Liam Reddy — 0.72

6.8 yrs across 3 roles; recent role uses the target stack; clear seniority growth.

**Verified in resume text:** React: 11 matching line(s); TypeScript: 0 matching line(s); GraphQL: 2 matching line(s)

**Strengths:** React ≥ 3 yrs; GraphQL; Jest; Total experience ≥ 5 yrs

**Gaps:** TypeScript

### 10. Gaurav Kapoor — 0.70

7.7 yrs across 3 roles; recent role uses the target stack; clear seniority growth.

**Red flags:** Employment gap of ~26 months (2021–2023)

**Verified in resume text:** React: 10 matching line(s); TypeScript: 3 matching line(s); GraphQL: 1 matching line(s)

**Strengths:** React ≥ 3 yrs; TypeScript; Jest; Total experience ≥ 5 yrs

**Gaps:** GraphQL

_Next: “final recommendation”, “interview questions for <name>”, or ask for a full report on someone._

### Turn 3 — user
> Give me the final recommendation

<details><summary>Agent trace</summary>

```text
🧭 router: intent=final (rules)
⚖️ final_gate: deep analyses ready
⚖️ Round 3 — decisions: 8 hire, 2 borderline, 0 no-hire
📝 generate_report: round=final, 2324 chars
```
</details>

### Turn 3 — agent

## Round 3 — final hire / no-hire recommendations (requirements v1)

| Decision | Candidate | Score | Confidence | Why |
|---|---|---|---|---|
| 🟢 HIRE | John Mitchell (`cand_012`) | 0.78 | 64% | score 0.78; strong evidence on the must-haves: React ≥ 3 yrs, TypeScript, GraphQL, Jest |
| 🟢 HIRE | Aarav Silva (`cand_037`) | 0.77 | 63% | score 0.77; strong evidence on the must-haves: React ≥ 3 yrs, TypeScript, GraphQL, Jest |
| 🟢 HIRE | Sofia Gupta (`cand_086`) | 0.75 | 60% | score 0.75; only partial evidence for: GraphQL; strong evidence on the must-haves: React ≥ 3 yrs, TypeScript, Jest |
| 🟢 HIRE | Divya Sharma (`cand_045`) | 0.74 | 58% | score 0.74; only partial evidence for: TypeScript; strong evidence on the must-haves: React ≥ 3 yrs, GraphQL, Jest |
| 🟢 HIRE | Yusuf Sharma (`cand_063`) | 0.73 | 57% | score 0.73; strong evidence on the must-haves: React ≥ 3 yrs, TypeScript, GraphQL, Jest |
| 🟢 HIRE | Sara Joshi (`cand_083`) | 0.73 | 57% | score 0.73; only partial evidence for: Jest; strong evidence on the must-haves: React ≥ 3 yrs, TypeScript, GraphQL |
| 🟢 HIRE | Yusuf Haddad (`cand_053`) | 0.73 | 56% | score 0.73; only partial evidence for: Jest; strong evidence on the must-haves: React ≥ 3 yrs, TypeScript, GraphQL |
| 🟢 HIRE | Manish Saxena (`cand_087`) | 0.72 | 56% | score 0.72; only partial evidence for: GraphQL; strong evidence on the must-haves: React ≥ 3 yrs, TypeScript, Jest |
| 🟡 BORDERLINE | Liam Reddy (`cand_090`) | 0.72 | 66% | score 0.72; only partial evidence for: TypeScript |
| 🟡 BORDERLINE | Gaurav Kapoor (`cand_031`) | 0.70 | 64% | score 0.70; only partial evidence for: GraphQL |

**Liam Reddy — borderline; what would tip it to a hire:**
- Build demonstrable, production-level experience with TypeScript and show it in role bullets (currently: related skill only: javascript).

**Gaurav Kapoor — borderline; what would tip it to a hire:**
- Build demonstrable, production-level experience with GraphQL and show it in role bullets (currently: listed in skills/summary but no role or project evidence).

**Summary:** 8 hire(s) — John Mitchell, Aarav Silva, Sofia Gupta, Divya Sharma, Yusuf Sharma, Sara Joshi, Yusuf Haddad, Manish Saxena; 2 borderline; 0 no-hire. Final decisions rest with the hiring team; scores use job-relevant evidence only (no name, age, gender or photo).
