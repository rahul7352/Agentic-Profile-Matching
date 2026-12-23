"""Markdown report builders + ranking explanations (all numbers come from score rows, never from LLM prose)."""
from __future__ import annotations

from schemas import Requirements

ICON = {"met": "✅", "partial": "⚠️", "missing": "❌", "n/a": "–"}
DEC_ICON = {"HIRE": "🟢 HIRE", "NO-HIRE": "🔴 NO-HIRE", "BORDERLINE": "🟡 BORDERLINE"}
def trim(s: str, n: int) -> str:
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n].rsplit(" ", 1)[0].rstrip(",;:") + "…"


KIND_NAME = {"must": "must-have coverage", "nice": "nice-to-have coverage", "experience": "experience", "depth": "depth of evidence"}


def short_gaps(cs: dict, n: int = 2) -> str:
    g = [r["label"] for r in cs["rows"] if r["status"] != "met" and r["kind"] in ("must", "experience")]
    return ", ".join(g[:n]) + ("…" if len(g) > n else "") if g else "—"


def shortlist_table(shortlist: list[dict], limit: int = 10) -> str:
    out = ["| # | Candidate | Score | Yrs | Must-haves | Main gaps |", "|---|---|---|---|---|---|"]
    for i, c in enumerate(shortlist[:limit], 1):
        musts = [r for r in c["rows"] if r["kind"] == "must"]
        hit = f"{sum(r['status'] == 'met' for r in musts)}/{len(musts)}" if musts else "–"
        out.append(f"| {i} | {c['name']} (`{c['candidate_id']}`) | **{c['total']:.2f}** | {c['years_total']:.1f} | {hit} | {short_gaps(c)} |")
    return "\n".join(out)


def requirement_table(c: dict) -> str:
    out = ["| Requirement | Status | Evidence | Pts |", "|---|---|---|---|"]
    for r in c["rows"]:
        out.append(f"| {r['label']} | {ICON[r['status']]} | {trim(r['evidence'], 150)} | {r['contribution']:.3f} |")
    return "\n".join(out)


def screen_report(req: Requirements, shortlist: list[dict], pool_size: int, total_files: int, change_note: str = "") -> str:
    parts = [f"## Round 1 — screening results (requirements v{req.version})"]
    if change_note:
        parts.append(change_note)
    parts += [f"**Role:** {req.title}\n\n{req.summary()}",
              f"Searched **{total_files}** resumes → hybrid retrieval surfaced **{pool_size}** → showing the top **{min(10, len(shortlist))}**.",
              shortlist_table(shortlist)]
    top = shortlist[:3]
    for c in top:
        s = "; ".join(x.split(":")[0] for x in c["strengths"][:3]) or "—"
        parts.append(f"- **{c['name']}** — strengths: {s}. Gaps: {short_gaps(c, 3)}.")
    parts.append("_Try: “compare the top 3”, “why did #1 outrank #2?”, “make Kubernetes a must-have”, “deep analysis of the top 10”, “final recommendation”._")
    return "\n\n".join(parts)


def deep_report(req: Requirements, shortlist: list[dict], analyses: dict, change_note: str = "") -> str:
    parts = [f"## Round 2 — deep analysis of the top {len(shortlist)}"]
    if change_note:
        parts.append(change_note)
    parts.append(shortlist_table(shortlist, len(shortlist)))
    for i, c in enumerate(shortlist, 1):
        a = analyses.get(c["candidate_id"])
        if not a:
            continue
        block = [f"### {i}. {c['name']} — {c['total']:.2f}", a["summary"]]
        if a["red_flags"]:
            block.append("**Red flags:** " + "; ".join(a["red_flags"]))
        if a.get("verification"):
            block.append("**Verified in resume text:** " + "; ".join(a["verification"]))
        block.append("**Strengths:** " + ("; ".join(s.split(':')[0] for s in c['strengths']) or "—"))
        block.append(f"**Gaps:** {short_gaps(c, 4)}")
        parts.append("\n\n".join(block))
    parts.append("_Next: “final recommendation”, “interview questions for <name>”, or ask for a full report on someone._")
    return "\n\n".join(parts)


def candidate_report(c: dict, analysis: dict | None, rec: dict | None, rank: int | None = None) -> str:
    out = [f"# {c['name']} (`{c['candidate_id']}`)" + (f" — rank #{rank}" if rank else ""),
           f"**Match score: {c['total']:.2f}** · {c['years_total']:.1f} yrs experience · breakdown: " +
           ", ".join(f"{KIND_NAME[k]} {v:.2f}" for k, v in c["breakdown"].items() if v or k == 'depth')]
    if rec:
        out.append(f"**Recommendation: {DEC_ICON[rec['decision']]}** (confidence {rec['confidence']:.0%}) — {rec['rationale']}")
    if analysis:
        out.append(f"**Profile:** {analysis['summary']}")
        if analysis["timeline"]:
            out.append("**Timeline:** " + " → ".join(reversed(analysis["timeline"])))
        if analysis["red_flags"]:
            out.append("**Red flags:** " + "; ".join(analysis["red_flags"]))
        if analysis.get("verification"):
            out.append("**Verified in resume text:** " + "; ".join(analysis["verification"]))
    out += ["## Requirement-by-requirement", requirement_table(c)]
    out += ["## Strengths"] + ([f"- {s}" for s in c["strengths"]] or ["- (none highlighted)"])
    out += ["## Gaps"] + ([f"- {g}" for g in c["gaps"]] or ["- No gaps against the stated requirements"])
    if rec and rec["improvement_suggestions"]:
        out += ["## How this candidate could become a clear hire"] + [f"- {s}" for s in rec["improvement_suggestions"]]
    return "\n\n".join(out)


def final_report(req: Requirements, shortlist: list[dict], recs: dict) -> str:
    order = {"HIRE": 0, "BORDERLINE": 1, "NO-HIRE": 2}
    rows = sorted(recs.values(), key=lambda r: (order[r["decision"]], -r["score"]))
    table = ["| Decision | Candidate | Score | Confidence | Why |", "|---|---|---|---|---|"]
    for r in rows:
        table.append(f"| {DEC_ICON[r['decision']]} | {r['name']} (`{r['candidate_id']}`) | {r['score']:.2f} | {r['confidence']:.0%} | {trim(r['rationale'], 140)} |")
    out = [f"## Round 3 — final hire / no-hire recommendations (requirements v{req.version})", "\n".join(table)]
    for r in rows:
        if r["decision"] == "BORDERLINE" and r["improvement_suggestions"]:
            out.append(f"**{r['name']} — borderline; what would tip it to a hire:**\n" + "\n".join(f"- {s}" for s in r["improvement_suggestions"]))
    hires = [r["name"] for r in rows if r["decision"] == "HIRE"]
    out.append(f"**Summary:** {len(hires)} hire(s)" + (f" — {', '.join(hires)}" if hires else "") +
               f"; {sum(r['decision'] == 'BORDERLINE' for r in rows)} borderline; {sum(r['decision'] == 'NO-HIRE' for r in rows)} no-hire. "
               "Final decisions rest with the hiring team; scores use job-relevant evidence only (no name, age, gender or photo).")
    return "\n\n".join(out)


# ------------------------------------------------------------------ explanations
def explain_pair(a: dict, b: dict, rank_a, rank_b) -> str:
    """Why `a` is ranked relative to `b`, as exact contribution deltas."""
    hi, lo = (a, b) if a["total"] >= b["total"] else (b, a)
    hr, lr = (rank_a, rank_b) if hi is a else (rank_b, rank_a)
    lines = [f"**{hi['name']}** (#{hr}, score {hi['total']:.2f}) vs **{lo['name']}** (#{lr}, score {lo['total']:.2f}) — gap **{hi['total'] - lo['total']:.3f}**. "
             f"The score is the sum of per-requirement contributions, so the gap decomposes exactly:"]
    deltas = []
    lo_rows = {r["key"]: r for r in lo["rows"]}
    for r in hi["rows"]:
        o = lo_rows.get(r["key"])
        if not o:
            continue
        d = r["contribution"] - o["contribution"]
        if abs(d) >= 0.004:
            deltas.append((d, r, o))
    deltas.sort(key=lambda t: -abs(t[0]))
    for d, r, o in deltas[:5]:
        lines.append(f"- **{r['label']}** ({d:+.3f} {'for ' + hi['name'] if d > 0 else 'for ' + lo['name']}): "
                     f"{hi['name']} {ICON[r['status']]} {trim(r['evidence'], 95)} — {lo['name']} {ICON[o['status']]} {trim(o['evidence'], 95)}")
    if not deltas:
        lines.append("- Scores are effectively tied on every requirement; ordering is decided by retrieval relevance.")
    return "\n".join(lines)


def explain_change(old: dict | None, new_shortlist: list[dict], old_req: Requirements | None, new_req: Requirements, top: int = 10) -> str:
    """Narrate ranking movement after the requirements changed, attributing it to specific rows."""
    if not old:
        return ""
    old_rank = {c["candidate_id"]: i + 1 for i, c in enumerate(old["ranking"])}
    old_by = {c["candidate_id"]: c for c in old["ranking"]}
    lines = [f"**Ranking changes after requirements v{old['version']} → v{new_req.version}:**" if old["version"] != new_req.version
             else "**Ranking changes after your feedback:**"]
    moved, shifted_up, shifted_down = 0, 0, 0
    for i, c in enumerate(new_shortlist[:top], 1):
        cid = c["candidate_id"]
        prev = old_rank.get(cid)
        o = old_by.get(cid)
        if prev == i:
            continue
        delta_total = c["total"] - o["total"] if o else None
        why = ""
        if o:
            orows = {x["key"]: x for x in o["rows"]}
            nrows = {x["key"]: x for x in c["rows"]}
            bits = []
            for x in c["rows"]:
                if x["key"] not in orows:
                    bits.append(f"new requirement **{x['label']}** {ICON[x['status']]} ({x['contribution']:+.2f}; {trim(x['evidence'], 60)})")
            for k, x in orows.items():
                if k not in nrows:
                    bits.append(f"dropped **{x['label']}** ({-x['contribution']:+.2f})")
            if not bits:  # same requirements, different weights
                ch = sorted(((abs(x["contribution"] - orows[x["key"]]["contribution"]), x) for x in c["rows"] if x["key"] in orows), key=lambda t: -t[0])
                bits = [f"re-weighted **{x['label']}** ({x['contribution'] - orows[x['key']]['contribution']:+.2f})" for d, x in ch[:2] if d >= 0.01]
            why = " — " + "; ".join(bits[:2]) if bits else ""
        if o and not why and abs(delta_total) < 0.005:  # pure rank shift: nobody's score changed
            shifted_up += i < prev
            shifted_down += i > prev
            moved += 1
            continue
        if prev is None:
            lines.append(f"- ⬆️ **{c['name']}** enters the top {top} at #{i} ({c['total']:.2f}){why}")
        else:
            arrow = "⬆️" if i < prev else "⬇️"
            lines.append(f"- {arrow} **{c['name']}** #{prev} → #{i} (score {delta_total:+.2f}){why}")
        moved += 1
    new_ids = {c["candidate_id"] for c in new_shortlist[:top]}
    for cid, r in old_rank.items():
        if r <= top and cid not in new_ids:
            lines.append(f"- ⬇️ **{old_by[cid]['name']}** #{r} → out of the top {top}")
            moved += 1
    if shifted_up or shifted_down:
        lines.append(f"- {shifted_up + shifted_down} other candidate(s) shifted by rank only (their scores are unchanged — others entered or left ahead of them)")
    if not moved:
        lines.append("- No change in the top ranking.")
    return "\n".join(lines[:14])
