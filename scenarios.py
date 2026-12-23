"""Eight scripted conversation flows. Each turn = (user message, check(turn, session)).
Used by tests/test_scenarios.py (assertions) and run_scenarios.py (markdown transcripts)."""
import json
from pathlib import Path

GT = json.loads((Path(__file__).parent / "data/ground_truth.json").read_text())
JD = "@data/jd_senior_react.txt"


def req(s):
    return s.state["requirements"]


def S1_start(t, s):
    assert len(s.state["shortlist"]) == 10 and "Round 1" in t.reply
    assert all(c["rows"][0]["status"] == "met" for c in s.state["shortlist"]), "top-10 must all evidence React"
    assert sum(GT[c["candidate_id"]]["relevance"] > 0 for c in s.state["shortlist"]) >= 9


def S1_cmp(t, s):
    assert "Head-to-head" in t.reply and t.reply.count("`cand_") >= 3
    assert any("compare_candidates" in x for x in t.trace)


def S2_why(t, s):
    assert "John Mitchell" in t.reply and "Jane Foster" in t.reply and "gap" in t.reply
    a = next(c for c in [*s.state["shortlist"]] if c["name"] == "John Mitchell")
    assert a["total"] > 0


def S3_k8s(t, s):
    assert req(s)["version"] == 2 and "kubernetes" in req(s)["must_have"] and "Ranking changes" in t.reply


def S3_drop(t, s):
    r = req(s)
    assert r["version"] == 3 and r["min_years"] is None and "docker" in r["nice_to_have"] and "kubernetes" in r["must_have"]


def S3_why(t, s):
    assert "Ranking changes" in t.reply


def S4_deep(t, s):
    assert s.state["round"] == "deep" and len(s.state["analyses"]) == 10 and "Round 2" in t.reply
    assert sum("analysed" in x for x in t.trace) == 10


def S4_final(t, s):
    recs = s.state["recommendations"]
    assert s.state["round"] == "final" and len(recs) == 10
    assert {r["decision"] for r in recs.values()} <= {"HIRE", "NO-HIRE", "BORDERLINE"} and "final hire" in t.reply


def S5_tight(t, s):
    r = req(s)
    assert {"kubernetes", "aws"} <= set(r["must_have"]) and r["min_years"] == 8


def S5_final(t, s):
    recs = s.state["recommendations"].values()
    border = [r for r in recs if r["decision"] == "BORDERLINE"]
    assert border and all(r["improvement_suggestions"] for r in border) and "tip it to a hire" in t.reply
    assert any(r["decision"] == "NO-HIRE" for r in recs)


def S6_int(t, s):
    assert "Screening questions" in t.reply and "[behavioural]" in t.reply and any("generate_interview_questions" in x for x in t.trace)


def S6_rep(t, s):
    assert "Requirement-by-requirement" in t.reply and "Strengths" in t.reply and "Gaps" in t.reply


def S7_ask(t, s):
    assert "couldn't find any searchable requirements" in t.reply and not s.state.get("shortlist")


def S7_search(t, s):
    assert "node.js" in req(s)["must_have"] and s.state["shortlist"]


def S7_nonsense(t, s):
    assert "I can:" in t.reply  # graceful fallback


def S7_early(t, s):
    assert s.state["intent"]["intent"] == "chat"


def S8_start(t, s):
    assert sum(GT[c["candidate_id"]]["archetype"] == "devops" for c in s.state["shortlist"]) >= 5
    assert {"kubernetes", "docker", "terraform", "aws"} <= set(req(s)["must_have"])


def S8_done(t, s):
    assert t.done and "Saved match reports" in t.reply and (Path(__file__).parent / "reports/final_report.md").exists()


def S9_tell(t, s):
    assert "John Mitchell" in t.reply and s.state["focus"]


def S9_gaps(t, s):
    assert "John Mitchell" in t.reply and "Gaps" in t.reply  # "his" resolved to the focused candidate


def S9_lookup(t, s):
    assert s.state["intent"]["intent"] == "lookup" and "AWS" in t.reply and any("search_in_file" in x for x in t.trace)


def S9_remove(t, s):
    jm = next(c for c, v in GT.items() if v["name"] == "John Mitchell")
    assert jm in s.state["excluded"] and jm not in [c["candidate_id"] for c in s.state["shortlist"]]


def S9_restore(t, s):
    assert not s.state["excluded"] and "John Mitchell" in [c["name"] for c in s.state["shortlist"]]


def S10_deep3(t, s):
    assert len(s.state["analyses"]) == 3 and sum("search_in_file verified" in x for x in t.trace) == 3
    assert "Verified in resume text" in t.reply


def S10_custom(t, s):
    assert "elixir" in req(s)["must_have"] and "ranking" in t.reply.lower()


SCENARIOS = [
    {"name": "1_basic_search_and_compare", "title": "Natural-language search → side-by-side comparison", "turns": [
        ("Find me candidates with React and 3+ years experience", S1_start), ("Compare the top 3 matches side by side", S1_cmp)]},
    {"name": "2_explain_ranking", "title": "“Why did John rank higher than Jane?”", "turns": [
        (JD, lambda t, s: None), ("Why did John rank higher than Jane?", S2_why)]},
    {"name": "3_iterative_refinement", "title": "Mid-conversation requirement changes with ranking-change explanations", "turns": [
        ("Find me candidates with React and 3+ years experience", lambda t, s: None), ("make Kubernetes a must-have", S3_k8s),
        ("actually drop the years requirement and make Docker nice to have", S3_drop), ("Why did the ranking change?", S3_why)]},
    {"name": "4_multi_round_screening", "title": "100 → 10 → deep analysis → hire / no-hire", "turns": [
        (JD, lambda t, s: None), ("Do a deep analysis of the top 10", S4_deep), ("Give me the final recommendation", S4_final)]},
    {"name": "5_borderline_suggestions", "title": "Strict bar → borderline candidates get improvement suggestions", "turns": [
        (JD, lambda t, s: None), ("make Kubernetes and AWS must-haves and require at least 8 years", S5_tight), ("final recommendation", S5_final)]},
    {"name": "6_interview_prep_and_reports", "title": "Interview questions and a detailed match report", "turns": [
        (JD, lambda t, s: None), ("interview questions for #1", S6_int), ("tell me about the third candidate", S6_rep)]},
    {"name": "7_edge_cases", "title": "Vague input, unknown request, premature commands", "turns": [
        ("hello there", S7_ask), ("compare the top 3", S7_early), ("I need a Node.js developer with 4+ years of experience", S7_search),
        ("what's the weather like?", S7_nonsense)]},
    {"name": "8_second_job_and_save", "title": "Different JD (DevOps) loaded from file, then save reports", "turns": [
        ("@data/jd_devops.txt", S8_start), ("done", S8_done)]},
    {"name": "9_followups_lookup_and_candidate_feedback", "title": "Pronoun follow-ups, resume lookup via search_in_file, reject / restore a candidate", "turns": [
        (JD, lambda t, s: None), ("tell me about John Mitchell", S9_tell), ("what are his gaps?", S9_gaps),
        ("does he have AWS experience?", S9_lookup), ("remove him", S9_remove), ("restore everyone", S9_restore)]},
    {"name": "10_verification_and_custom_skills", "title": "Claim verification in deep analysis; skills outside the taxonomy", "turns": [
        (JD, lambda t, s: None), ("deep analysis of the top 3", S10_deep3), ("make Elixir a must-have", S10_custom)]},
]
