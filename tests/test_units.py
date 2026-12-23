import json
from pathlib import Path

import agent_tools as at
from resume_parser import parse_resume, skill_evidence
from schemas import Requirements
from scoring import score_candidate, score_resume
from tools import fs_tools, rag_tools

GT = json.loads(Path("data/ground_truth.json").read_text())
FILES = fs_tools.list_files(at.RESUME_DIR)


def test_fs_tools_all_formats():
    assert len(FILES) == 100 and {Path(f).suffix for f in FILES} == {".txt", ".pdf", ".docx"}
    for ext in (".txt", ".pdf", ".docx"):
        f = next(x for x in FILES if x.endswith(ext))
        assert fs_tools.read_file(f).strip().splitlines()[0]
        assert fs_tools.search_in_file(f, "skills")


def test_parser_matches_ground_truth():
    for f in FILES:
        cid, r = Path(f).stem, parse_resume(f)
        t = GT[cid]
        assert abs(skill_evidence(r, "react")["years"] - t["react_years"]) < 0.05, cid
        if t["archetype"] != "undated_react":
            assert abs(r.years_total - t["total_years"]) < 0.05, cid


def test_keyword_stuffers_get_no_role_credit():
    stuffers = [c for c, v in GT.items() if v["archetype"] == "react_stuffer"]
    for cid in stuffers:
        ev = skill_evidence(parse_resume(at.resume_path(cid)), "react")
        assert ev["tier"] in ("listed", "none")


def test_wording_variants_count():
    cid = next(c for c, v in GT.items() if v["archetype"] == "react_variant")
    assert skill_evidence(parse_resume(at.resume_path(cid)), "react")["tier"] == "role"


def test_react_native_is_not_react():
    cid = next(c for c, v in GT.items() if v["archetype"] == "react_native")
    assert skill_evidence(parse_resume(at.resume_path(cid)), "react")["tier"] in ("related", "none")


def test_score_is_sum_of_contributions():
    req = Requirements(must_have=["react", "typescript"], nice_to_have=["graphql"], min_years=3)
    for f in FILES[:20]:
        cs = score_candidate(f, req)
        assert abs(cs.total - sum(r.contribution for r in cs.rows)) < 0.002 and 0 <= cs.total <= 1.0001


def test_requirement_extraction():
    r = at._extract("Senior Engineer\n\nRequirements:\n- 5+ years of experience\n- 3+ years of React\n- Kafka\n\nNice to have:\n- AWS")
    assert r.must_have[:2] == ["react", "kafka"] and r.nice_to_have == ["aws"] and r.min_years == 5 and r.skill_years == {"react": 3}


def test_edit_parser():
    base = Requirements(must_have=["react"], nice_to_have=["graphql"], min_years=3)
    r, ch = at.apply_edits("drop GraphQL and make Kubernetes a must-have, Docker nice to have", base)
    assert r.must_have == ["react", "kubernetes"] and r.nice_to_have == ["docker"] and r.version == 2 and len(ch) == 3
    r, _ = at.apply_edits("at least 6 years", base)
    assert r.min_years == 6
    r, _ = at.apply_edits("remove the years requirement", base)
    assert r.min_years is None


def test_rag_search_finds_devops():
    hits = rag_tools.rag_search("kubernetes terraform docker", 10, at.RESUME_DIR)
    assert sum(GT[h["candidate_id"]]["archetype"] == "devops" for h in hits) >= 4


def test_tools_have_schemas():
    names = {t.name for t in at.TOOLS}
    assert {"extract_requirements", "compare_candidates", "generate_interview_questions", "rag_search", "read_file",
            "list_files", "write_file", "search_in_file"} <= names
    assert all(t.args_schema is not None or t.args for t in at.TOOLS)
