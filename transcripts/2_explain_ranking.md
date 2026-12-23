# Scenario 2_explain_ranking: “Why did John rank higher than Jane?”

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
> Why did John rank higher than Jane?

<details><summary>Agent trace</summary>

```text
🧭 router: intent=explain refs=['cand_012', 'cand_025'] (rules)
🧮 explain_node: contribution deltas John Mitchell vs Jane Foster
```
</details>

### Turn 2 — agent

**John Mitchell** (#1, score 0.76) vs **Jane Foster** (#34, score 0.52) — gap **0.244**. The score is the sum of per-requirement contributions, so the gap decomposes exactly:
- **GraphQL** (+0.125 for John Mitchell): John Mitchell ✅ Senior Frontend Engineer @ Polaris Travel (2025–Present): “Integrated GraphQL APIs and… — Jane Foster ❌ No mention found
- **Total experience ≥ 5 yrs** (+0.067 for John Mitchell): John Mitchell ✅ 5.8 yrs from dated roles (summary claims 5+) — Jane Foster ⚠️ 3.1 yrs from dated roles (summary claims 3+)
- **Depth of evidence** (+0.037 for John Mitchell): John Mitchell ✅ 13 skill mentions across 8 relevant bullets; 100% quantified impact; 5.0 yrs with the target… — Jane Foster ⚠️ 5 skill mentions across 4 relevant bullets; 100% quantified impact; 2.2 yrs with the target…
- **React ≥ 3 yrs** (+0.031 for John Mitchell): John Mitchell ✅ 5.0 yrs with React — Senior Frontend Engineer @ Polaris Travel (2025–Present): “Migrated… — Jane Foster ⚠️ 2.2 yrs with React — Software Engineer (Frontend) @ Aurora Commerce (2024–Present): “Built and…
- **Kubernetes** (-0.015 for Jane Foster): John Mitchell ❌ No mention found — Jane Foster ⚠️ Related skill only: Docker
