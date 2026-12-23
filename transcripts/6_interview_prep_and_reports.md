# Scenario 6_interview_prep_and_reports: Interview questions and a detailed match report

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
> interview questions for #1

<details><summary>Agent trace</summary>

```text
🧭 router: intent=interview refs=['cand_012'] (rules)
🔧 generate_interview_questions(candidate_id='cand_012') → 4 questions
```
</details>

### Turn 2 — agent

### Screening questions — John Mitchell
1. **[depth check]** Walk me through the hardest React problem you solved at Polaris Travel. What trade-offs did you make, and how did you measure success?  
   _Listen for:_ Specific decisions, metrics, ownership — not just tool names.
2. **[depth check]** How do you test, debug and monitor TypeScript code in production? Give a concrete example at Nimbus Labs.  
   _Listen for:_ Specific decisions, metrics, ownership — not just tool names.
3. **[behavioural]** Tell me about a time you disagreed with a technical decision on your team. How did you handle it?  
   _Listen for:_ Data-driven persuasion, willingness to commit after the decision.
4. **[role-specific]** How would you structure and test a feature end-to-end using React, TypeScript, GraphQL? What would you monitor after release?  
   _Listen for:_ Architecture, testing strategy, observability.

### Turn 3 — user
> tell me about the third candidate

<details><summary>Agent trace</summary>

```text
🧭 router: intent=candidate refs=['cand_086'] (rules)
📄 candidate report for Sofia Gupta
```
</details>

### Turn 3 — agent

# Sofia Gupta (`cand_086`) — rank #3

**Match score: 0.73** · 10.9 yrs experience · breakdown: must-have coverage 0.41, nice-to-have coverage 0.04, experience 0.18, depth of evidence 0.10

## Requirement-by-requirement

| Requirement | Status | Evidence | Pts |
|---|---|---|---|
| React ≥ 3 yrs | ✅ | 7.9 yrs with React — Senior Frontend Engineer @ Meridian Bank Tech (2025–Present): “Migrated legacy pages to React, improving Lighthouse performance… | 0.117 |
| TypeScript | ✅ | Senior Frontend Engineer @ Meridian Bank Tech (2025–Present): “Built and maintained a React and TypeScript component library adopted by 37 product… | 0.125 |
| GraphQL | ⚠️ | Listed in skills/summary but no role or project evidence | 0.044 |
| Jest | ✅ | Senior Frontend Engineer @ Meridian Bank Tech (2025–Present): “Raised front-end test coverage from 63% to 80% using Jest” | 0.125 |
| Next.js | ❌ | No mention found | 0.000 |
| AWS | ⚠️ | Listed in skills/summary but no role or project evidence | 0.018 |
| Kubernetes | ⚠️ | Listed in skills/summary but no role or project evidence | 0.018 |
| Total experience ≥ 5 yrs | ✅ | 10.9 yrs from dated roles (summary claims 8+) | 0.182 |
| Depth of evidence | ✅ | 8 skill mentions across 9 relevant bullets; 100% quantified impact; 7.9 yrs with the target skills; seniority senior | 0.105 |

## Strengths

- React ≥ 3 yrs: 7.9 yrs with React — Senior Frontend Engineer @ Meridian Bank Tech (2025–Present): “Migrated legacy pages to React, improving Lighthouse performance score from 53 to 96”

- TypeScript: Senior Frontend Engineer @ Meridian Bank Tech (2025–Present): “Built and maintained a React and TypeScript component library adopted by 37 product teams, cutting UI delivery time by”

- Jest: Senior Frontend Engineer @ Meridian Bank Tech (2025–Present): “Raised front-end test coverage from 63% to 80% using Jest”

- Total experience ≥ 5 yrs: 10.9 yrs from dated roles (summary claims 8+)

## Gaps

- GraphQL: Listed in skills/summary but no role or project evidence

- (nice-to-have) Next.js: No mention found
