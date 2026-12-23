# Scenario 5_borderline_suggestions: Strict bar → borderline candidates get improvement suggestions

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
> make Kubernetes and AWS must-haves and require at least 8 years

<details><summary>Agent trace</summary>

```text
🧭 router: intent=refine (rules)
✏️ requirements v1 → v2: total experience set to ≥ 8 yrs; **Kubernetes** is now a must-have; **AWS** is now a must-have
🔧 list_files(directory='C:\\MyWrkspc\\AirtribeProjects\\Agentic-Profile…) → 100 resumes
🔧 rag_search(query='react reactjs react.js typescript graphql jest …, top_k=200) → 90 candidates (hybrid BM25 + tfidf vectors, RRF)
📊 Round 1 — scored 90 resumes deterministically (must/nice/experience/depth); kept top 10. #1 Sofia Gupta 0.61
📝 generate_report: round=screen, 3174 chars
```
</details>

### Turn 2 — agent

## Round 1 — screening results (requirements v2)

**Requirement changes:** total experience set to ≥ 8 yrs; **Kubernetes** is now a must-have; **AWS** is now a must-have

**Ranking changes after requirements v1 → v2:**
- ⬆️ **Sofia Gupta** #3 → #1 (score -0.12) — new requirement **Kubernetes** ⚠️ (+0.03; Listed in skills/summary but no role or project evidence); new requirement **AWS** ⚠️ (+0.03; Listed in skills/summary but no role or project evidence)
- ⬆️ **Divya Sharma** #4 → #2 (score -0.13) — new requirement **Kubernetes** ⚠️ (+0.03; Listed in skills/summary but no role or project evidence); new requirement **AWS** ❌ (+0.00; No mention found)
- ⬆️ **Sara Joshi** #6 → #3 (score -0.14) — new requirement **Kubernetes** ⚠️ (+0.03; Related skill only: Docker); new requirement **AWS** ❌ (+0.00; No mention found)
- ⬆️ **Manish Saxena** #7 → #4 (score -0.14) — new requirement **Kubernetes** ❌ (+0.00; No mention found); new requirement **AWS** ❌ (+0.00; No mention found)
- ⬆️ **Siddharth Lopez** enters the top 10 at #5 (0.57)
- ⬆️ **Mohit Agarwal** enters the top 10 at #6 (0.56)
- ⬆️ **Rahul Bose** enters the top 10 at #7 (0.56)
- ⬆️ **Kunal Joshi** enters the top 10 at #8 (0.56)
- ⬇️ **John Mitchell** #1 → #10 (score -0.21) — new requirement **Kubernetes** ❌ (+0.00; No mention found); new requirement **AWS** ❌ (+0.00; No mention found)
- ⬇️ **Aarav Silva** #2 → out of the top 10
- ⬇️ **Yusuf Sharma** #5 → out of the top 10
- ⬇️ **Yusuf Haddad** #8 → out of the top 10
- ⬇️ **Gaurav Kapoor** #10 → out of the top 10

**Role:** Senior React Engineer

- **Must-have:** React, TypeScript, GraphQL, Jest, Kubernetes, AWS
- **Skill experience:** React ≥ 3 yrs
- **Total experience:** ≥ 8 yrs
- **Nice-to-have:** Next.js
- **Education:** Bachelor's degree

Searched **100** resumes → hybrid retrieval surfaced **90** → showing the top **10**.

| # | Candidate | Score | Yrs | Must-haves | Main gaps |
|---|---|---|---|---|---|
| 1 | Sofia Gupta (`cand_086`) | **0.61** | 10.9 | 3/6 | GraphQL, Kubernetes… |
| 2 | Divya Sharma (`cand_045`) | **0.60** | 7.9 | 3/6 | TypeScript, Kubernetes… |
| 3 | Sara Joshi (`cand_083`) | **0.58** | 5.8 | 3/6 | Jest, Kubernetes… |
| 4 | Manish Saxena (`cand_087`) | **0.57** | 8.9 | 3/6 | GraphQL, Kubernetes… |
| 5 | Siddharth Lopez (`cand_010`) | **0.57** | 8.6 | 3/6 | GraphQL, Kubernetes… |
| 6 | Mohit Agarwal (`cand_013`) | **0.56** | 8.9 | 3/6 | TypeScript, Kubernetes… |
| 7 | Rahul Bose (`cand_044`) | **0.56** | 7.9 | 3/6 | Jest, Kubernetes… |
| 8 | Kunal Joshi (`cand_093`) | **0.56** | 6.7 | 3/6 | GraphQL, Kubernetes… |
| 9 | Liam Reddy (`cand_090`) | **0.55** | 6.8 | 3/6 | TypeScript, Kubernetes… |
| 10 | John Mitchell (`cand_012`) | **0.55** | 5.8 | 4/6 | Kubernetes, AWS… |

- **Sofia Gupta** — strengths: React ≥ 3 yrs; TypeScript; Jest. Gaps: GraphQL, Kubernetes, AWS.

- **Divya Sharma** — strengths: React ≥ 3 yrs; GraphQL; Jest. Gaps: TypeScript, Kubernetes, AWS….

- **Sara Joshi** — strengths: React ≥ 3 yrs; TypeScript; GraphQL. Gaps: Jest, Kubernetes, AWS….

_Try: “compare the top 3”, “why did #1 outrank #2?”, “make Kubernetes a must-have”, “deep analysis of the top 10”, “final recommendation”._

### Turn 3 — user
> final recommendation

<details><summary>Agent trace</summary>

```text
🧭 router: intent=final (rules)
⚖️ final_gate: running Round 2 first
🔬 Round 2 — fan-out: analysing 10 resumes in parallel (LangGraph Send)
   ↳ search_in_file verified 3 must-have claim(s) for Mohit Agarwal
   ↳ analysed Mohit Agarwal: depth 0.80, 0 red flag(s), 7 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Divya Sharma
   ↳ analysed Divya Sharma: depth 0.91, 0 red flag(s), 7 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Rahul Bose
   ↳ analysed Rahul Bose: depth 0.80, 0 red flag(s), 7 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Liam Reddy
   ↳ analysed Liam Reddy: depth 0.84, 0 red flag(s), 7 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Manish Saxena
   ↳ analysed Manish Saxena: depth 0.90, 0 red flag(s), 7 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Siddharth Lopez
   ↳ analysed Siddharth Lopez: depth 0.89, 0 red flag(s), 7 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Sara Joshi
   ↳ analysed Sara Joshi: depth 0.82, 0 red flag(s), 7 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Sofia Gupta
   ↳ analysed Sofia Gupta: depth 0.82, 0 red flag(s), 7 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for John Mitchell
   ↳ analysed John Mitchell: depth 0.81, 0 red flag(s), 6 interview Qs
   ↳ search_in_file verified 3 must-have claim(s) for Kunal Joshi
   ↳ analysed Kunal Joshi: depth 0.79, 0 red flag(s), 7 interview Qs
🔬 collect_deep: re-ranked 10 candidates using deep evidence; order changed for 6
⚖️ Round 3 — decisions: 0 hire, 5 borderline, 5 no-hire
📝 generate_report: round=final, 4568 chars
```
</details>

### Turn 3 — agent

## Round 3 — final hire / no-hire recommendations (requirements v2)

| Decision | Candidate | Score | Confidence | Why |
|---|---|---|---|---|
| 🟡 BORDERLINE | Sofia Gupta (`cand_086`) | 0.63 | 57% | score 0.63; only partial evidence for: GraphQL, Kubernetes, AWS |
| 🟡 BORDERLINE | Divya Sharma (`cand_045`) | 0.61 | 55% | score 0.61; missing must-haves: AWS; only partial evidence for: TypeScript, Kubernetes |
| 🟡 BORDERLINE | Sara Joshi (`cand_083`) | 0.60 | 56% | score 0.60; missing must-haves: AWS; only partial evidence for: Jest, Kubernetes |
| 🟡 BORDERLINE | Mohit Agarwal (`cand_013`) | 0.58 | 58% | score 0.58; missing must-haves: AWS; only partial evidence for: TypeScript, Kubernetes |
| 🟡 BORDERLINE | Liam Reddy (`cand_090`) | 0.57 | 59% | score 0.57; missing must-haves: AWS; only partial evidence for: TypeScript, Kubernetes |
| 🔴 NO-HIRE | Rahul Bose (`cand_044`) | 0.58 | 68% | score 0.58; missing must-haves: Jest, Kubernetes, AWS |
| 🔴 NO-HIRE | Manish Saxena (`cand_087`) | 0.58 | 68% | score 0.58; missing must-haves: Kubernetes, AWS; only partial evidence for: GraphQL |
| 🔴 NO-HIRE | Siddharth Lopez (`cand_010`) | 0.58 | 68% | score 0.58; missing must-haves: GraphQL, AWS; only partial evidence for: Kubernetes |
| 🔴 NO-HIRE | Kunal Joshi (`cand_093`) | 0.58 | 68% | score 0.58; missing must-haves: GraphQL, AWS; only partial evidence for: Kubernetes |
| 🔴 NO-HIRE | John Mitchell (`cand_012`) | 0.57 | 66% | score 0.57; missing must-haves: Kubernetes, AWS |

**Sofia Gupta — borderline; what would tip it to a hire:**
- Build demonstrable, production-level experience with GraphQL and show it in role bullets (currently: listed in skills/summary but no role or project evidence).
- Build demonstrable, production-level experience with Kubernetes and show it in role bullets (currently: listed in skills/summary but no role or project evidence).
- Build demonstrable, production-level experience with AWS and show it in role bullets (currently: listed in skills/summary but no role or project evidence).

**Divya Sharma — borderline; what would tip it to a hire:**
- Build demonstrable, production-level experience with AWS and show it in role bullets (currently: no mention found).
- Build demonstrable, production-level experience with TypeScript and show it in role bullets (currently: listed in skills/summary but no role or project evidence).
- Build demonstrable, production-level experience with Kubernetes and show it in role bullets (currently: listed in skills/summary but no role or project evidence).
- Experience is below the bar (7.9 yrs from dated roles (summary claims 5+)); a stretch role or a 6–12 month probation/contract-to-hire could bridge it.

**Sara Joshi — borderline; what would tip it to a hire:**
- Build demonstrable, production-level experience with AWS and show it in role bullets (currently: no mention found).
- Build demonstrable, production-level experience with Jest and show it in role bullets (currently: listed in skills/summary but no role or project evidence).
- Build demonstrable, production-level experience with Kubernetes and show it in role bullets (currently: related skill only: docker).
- Experience is below the bar (5.8 yrs from dated roles (summary claims 5+)); a stretch role or a 6–12 month probation/contract-to-hire could bridge it.

**Mohit Agarwal — borderline; what would tip it to a hire:**
- Build demonstrable, production-level experience with AWS and show it in role bullets (currently: no mention found).
- Build demonstrable, production-level experience with TypeScript and show it in role bullets (currently: related skill only: javascript).
- Build demonstrable, production-level experience with Kubernetes and show it in role bullets (currently: related skill only: docker).

**Liam Reddy — borderline; what would tip it to a hire:**
- Build demonstrable, production-level experience with AWS and show it in role bullets (currently: no mention found).
- Build demonstrable, production-level experience with TypeScript and show it in role bullets (currently: related skill only: javascript).
- Build demonstrable, production-level experience with Kubernetes and show it in role bullets (currently: listed in skills/summary but no role or project evidence).
- Experience is below the bar (6.8 yrs from dated roles (summary claims 6+)); a stretch role or a 6–12 month probation/contract-to-hire could bridge it.

**Summary:** 0 hire(s); 5 borderline; 5 no-hire. Final decisions rest with the hiring team; scores use job-relevant evidence only (no name, age, gender or photo).
