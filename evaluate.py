"""Offline evaluation against the synthetic ground truth.

Compares the agent's Round-1 screen with a naive keyword-count baseline on:
  precision@10 (relevant = ≥3 yrs of *role-evidenced* React), nDCG@10 (graded: TypeScript evidence = 2).
Run: python evaluate.py
"""
from __future__ import annotations

import json
import math
import os
import re
from pathlib import Path

os.environ.setdefault("MATCHING_AGENT_OFFLINE", "1")
from matching_agent import MatchingSession
from tools import fs_tools
import agent_tools as at


def ndcg(ranked: list[str], gt: dict, k: int = 10) -> float:
    dcg = sum((2 ** gt[c]["relevance"] - 1) / math.log2(i + 2) for i, c in enumerate(ranked[:k]))
    ideal = sorted((v["relevance"] for v in gt.values()), reverse=True)[:k]
    idcg = sum((2 ** r - 1) / math.log2(i + 2) for i, r in enumerate(ideal))
    return dcg / idcg if idcg else 0.0


def main() -> dict:
    gt = json.loads((Path(__file__).parent / "data/ground_truth.json").read_text())
    s = MatchingSession()
    s.start("Find me candidates with React and 3+ years of React experience")
    agent = [c["candidate_id"] for c in s.state["shortlist"]]
    # deeper view: rank the whole retrieved pool (not only the top 10) to expose keyword-stuffer behaviour
    from schemas import Requirements
    from scoring import score_candidate
    req = Requirements(**s.state["requirements"])
    pool_rank = [c.candidate_id for c in sorted((score_candidate(at.resume_path(c), req) for c in s.state["candidate_pool"]), key=lambda c: -c.total)]
    base_scores = {Path(f).stem: len(re.findall(r"react", fs_tools.read_file(f), re.I)) for f in fs_tools.list_files(at.RESUME_DIR)}
    baseline = sorted(base_scores, key=lambda c: -base_scores[c])[:10]
    out = {"retrieval recall (relevant resumes in pool)": f"{sum(gt[c]['relevance'] > 0 for c in s.state['candidate_pool'])}/{sum(v['relevance'] > 0 for v in gt.values())}"}
    base30 = sorted(base_scores, key=lambda c: -base_scores[c])[:30]
    for name, ranked, r30 in (("keyword baseline", baseline, base30), ("matching agent (round 1)", agent, pool_rank[:30])):
        out[name] = {"precision@10": sum(gt[c]["relevance"] > 0 for c in ranked) / 10, "ndcg@10": round(ndcg(ranked, gt), 3),
                     "precision@30": round(sum(gt[c]["relevance"] > 0 for c in r30) / 30, 3),
                     "stuffers_in_top30": sum(gt[c]["archetype"] == "react_stuffer" for c in r30)}
    s.send("final recommendation")
    recs = s.state["recommendations"]
    hires = [c for c, r in recs.items() if r["decision"] == "HIRE"]
    out["final round"] = {"hires": len(hires), "hires_truly_relevant": sum(gt[c]["relevance"] > 0 for c in hires),
                          "no_hire_but_relevant": sum(gt[c]["relevance"] > 0 for c, r in recs.items() if r["decision"] == "NO-HIRE")}
    return out


if __name__ == "__main__":
    res = main()
    print(json.dumps(res, indent=2))
    print("\n| Method | precision@10 | nDCG@10 | precision@30 | keyword-stuffers in top 30 |\n|---|---|---|---|---|")
    for k in ("keyword baseline", "matching agent (round 1)"):
        v = res[k]
        print(f"| {k} | {v['precision@10']:.1f} | {v['ndcg@10']:.3f} | {v['precision@30']:.2f} | {v['stuffers_in_top30']} |")
