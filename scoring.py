"""Deterministic, explainable candidate scoring.

total = Σ row.contribution, where every row (requirement) carries its own
weight × satisfaction. That makes "why did John outrank Jane?" and "what changed
after I added Kubernetes?" exact arithmetic instead of LLM guesswork.
"""
from __future__ import annotations

import re

from resume_parser import (ParsedResume, display, mentions, parse_resume, skill_evidence)
from schemas import CandidateScore, Requirements, RequirementRow

TIER_VALUE = {"role": 1.0, "project": 0.6, "listed": 0.35, "related": 0.30, "none": 0.0}
TIER_STATUS = {"role": "met", "project": "partial", "listed": "partial", "related": "partial", "none": "missing"}


def meet_value(actual: float, need: float) -> float:
    """Meeting the bar scores 0.85; exceeding it (up to +300%) earns the last 0.15 — keeps rankings discriminating."""
    if need <= 0:
        return 1.0
    if actual < need:
        return round(0.85 * actual / need, 3)
    return round(0.85 + 0.15 * min(1.0, (actual - need) / (need * 3.0)), 3)


def normalize_requirements(req: Requirements) -> Requirements:
    """Keep requirement lists consistent: dedupe, skill_years ⊂ must_have, no skill in both lists."""
    must = list(dict.fromkeys(req.must_have))
    for s in req.skill_years:
        if s not in must:
            must.append(s)
    nice = [s for s in dict.fromkeys(req.nice_to_have) if s not in must]
    req.must_have, req.nice_to_have = must, nice
    return req


def depth_heuristic(res: ParsedResume, focus: list[str]) -> tuple[float, str]:
    roles = [r for r in res.roles if any(mentions(r.text, s) for s in focus)] if focus else res.roles
    bullets = [l for r in roles for l in r.lines if l]
    if not bullets:
        return 0.1, "no role evidence for the target skills"
    mention_ct = sum(mentions(l, s) for l in bullets for s in focus) if focus else len(bullets)
    density = min(1.0, mention_ct / (4.0 * max(1, len(focus))))
    quant = sum(1 for l in bullets if re.search(r"\d+\s*%|\$\s?\d|\d+[kKmM]\+?\b|\b\d{2,}\b", l)) / len(bullets)
    quant = min(1.0, quant / 0.5)
    recent = max(res.roles, key=lambda r: r.end).title.lower() if res.roles else ""
    senior = 1.0 if re.search(r"senior|lead|staff|principal|architect|manager|head", recent) else 0.5
    tenure_yrs = max((skill_evidence(res, s)["years"] for s in focus), default=res.years_total) if focus else res.years_total
    tenure = min(1.0, tenure_yrs / 10.0)
    score = round(0.35 * density + 0.25 * quant + 0.15 * senior + 0.25 * tenure, 3)
    return score, (f"{mention_ct} skill mentions across {len(bullets)} relevant bullets; {quant:.0%} quantified impact; "
                   f"{tenure_yrs:.1f} yrs with the target skills; seniority {'senior' if senior == 1 else 'mid/junior'}")


def active_weights(req: Requirements) -> dict[str, float]:
    w = req.weights
    act = {"depth": w.get("depth", 0.15)}
    if req.must_have:
        act["must"] = w.get("must", 0.5)
    if req.nice_to_have:
        act["nice"] = w.get("nice", 0.15)
    if req.min_years:
        act["experience"] = w.get("experience", 0.2)
    tot = sum(act.values()) or 1.0
    return {k: v / tot for k, v in act.items()}


def score_resume(res: ParsedResume, req: Requirements, retrieval_score: float = 0.0,
                 depth_override: tuple[float, str] | None = None) -> CandidateScore:
    req = normalize_requirements(req.model_copy(deep=True))
    aw = active_weights(req)
    rows: list[RequirementRow] = []
    skill_years_out: dict[str, float] = {}
    n_must = max(1, len(req.must_have))
    n_nice = max(1, len(req.nice_to_have))

    for s in req.must_have:
        ev = skill_evidence(res, s)
        skill_years_out[s] = ev["years"]
        need = req.skill_years.get(s)
        if need:
            val = meet_value(ev["years"], need) if ev["tier"] == "role" else TIER_VALUE[ev["tier"]] * 0.5
            status = "met" if ev["years"] >= need else ("partial" if ev["tier"] != "none" else "missing")
            ev_text = (f"{ev['years']:.1f} yrs with {display(s)} — {ev['evidence']}" if ev["tier"] == "role"
                       else ev["evidence"])
            label, key = f"{display(s)} ≥ {need} yrs", f"must:{s}"
        else:
            val, status, ev_text = TIER_VALUE[ev["tier"]], TIER_STATUS[ev["tier"]], ev["evidence"]
            label, key = display(s), f"must:{s}"
        rows.append(RequirementRow(key=key, label=label, kind="must", status=status, value=round(val, 3),
                                   contribution=round(aw["must"] * val / n_must, 4), evidence=ev_text))
    for s in req.nice_to_have:
        ev = skill_evidence(res, s)
        skill_years_out[s] = ev["years"]
        val = TIER_VALUE[ev["tier"]]
        rows.append(RequirementRow(key=f"nice:{s}", label=display(s), kind="nice", status=TIER_STATUS[ev["tier"]],
                                   value=val, contribution=round(aw["nice"] * val / n_nice, 4), evidence=ev["evidence"]))
    if req.min_years:
        val = meet_value(res.years_total, req.min_years)
        status = "met" if res.years_total >= req.min_years else ("partial" if res.years_total >= 0.6 * req.min_years else "missing")
        rows.append(RequirementRow(key="experience", label=f"Total experience ≥ {req.min_years} yrs", kind="experience",
                                   status=status, value=round(val, 3), contribution=round(aw["experience"] * val, 4),
                                   evidence=f"{res.years_total:.1f} yrs from dated roles"
                                            + (f" (summary claims {res.claimed_years:.0f}+)" if res.claimed_years else "")))
    focus = list(dict.fromkeys(req.must_have + req.nice_to_have))
    dval, dtxt = depth_override or depth_heuristic(res, focus)
    rows.append(RequirementRow(key="depth", label="Depth of evidence", kind="depth",
                               status="met" if dval >= 0.6 else "partial" if dval >= 0.35 else "missing",
                               value=dval, contribution=round(aw["depth"] * dval, 4), evidence=dtxt))
    total = round(sum(r.contribution for r in rows), 3)
    breakdown = {k: round(sum(r.contribution for r in rows if r.kind == k), 3) for k in ("must", "nice", "experience", "depth")}
    strengths = [f"{r.label}: {r.evidence}" for r in rows if r.status == "met" and r.kind in ("must", "experience")][:4]
    gaps = [f"{r.label}: {r.evidence}" for r in rows if r.status in ("missing", "partial") and r.kind in ("must", "experience")]
    gaps += [f"(nice-to-have) {r.label}: {r.evidence}" for r in rows if r.status == "missing" and r.kind == "nice"][:2]
    return CandidateScore(candidate_id=res.candidate_id, name=res.name, path=res.path, total=total, rows=rows,
                          breakdown=breakdown, years_total=res.years_total, skill_years=skill_years_out,
                          strengths=strengths, gaps=gaps, retrieval_score=round(retrieval_score, 4))


def score_candidate(path: str, req: Requirements, retrieval_score: float = 0.0, **kw) -> CandidateScore:
    return score_resume(parse_resume(path), req, retrieval_score, **kw)


def must_gap_count(cs: CandidateScore) -> int:
    return sum(1 for r in cs.rows if r.kind == "must" and r.status != "met")
