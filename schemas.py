"""Pydantic / TypedDict schemas shared across the matching agent."""
from __future__ import annotations

import operator
from typing import Annotated, Literal, Optional, TypedDict

from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

DEFAULT_WEIGHTS = {"must": 0.50, "nice": 0.15, "experience": 0.20, "depth": 0.15}


class Requirements(BaseModel):
    """Structured understanding of the job description."""

    title: str = "Candidate search"
    must_have: list[str] = Field(default_factory=list)
    nice_to_have: list[str] = Field(default_factory=list)
    min_years: Optional[int] = None  # overall experience
    skill_years: dict[str, int] = Field(default_factory=dict)  # e.g. {"react": 3}
    education: Optional[str] = None
    weights: dict[str, float] = Field(default_factory=lambda: dict(DEFAULT_WEIGHTS))
    version: int = 1
    notes: list[str] = Field(default_factory=list)

    def summary(self) -> str:
        from resume_parser import display

        parts = []
        if self.must_have:
            parts.append("**Must-have:** " + ", ".join(display(s) for s in self.must_have))
        if self.skill_years:
            parts.append("**Skill experience:** " + ", ".join(f"{display(s)} ≥ {y} yrs" for s, y in self.skill_years.items()))
        if self.min_years:
            parts.append(f"**Total experience:** ≥ {self.min_years} yrs")
        if self.nice_to_have:
            parts.append("**Nice-to-have:** " + ", ".join(display(s) for s in self.nice_to_have))
        if self.education:
            parts.append(f"**Education:** {self.education}")
        return "\n".join(f"- {p}" for p in parts) or "- (no explicit requirements parsed)"


class RequirementRow(BaseModel):
    """One line of the requirement-by-requirement evidence table."""

    key: str  # stable label, e.g. "must:react"
    label: str  # human label
    kind: Literal["must", "nice", "experience", "depth"]
    status: Literal["met", "partial", "missing", "n/a"]
    value: float  # 0..1 satisfaction
    contribution: float  # points added to the total score
    evidence: str = ""


class CandidateScore(BaseModel):
    candidate_id: str
    name: str
    path: str
    total: float
    rows: list[RequirementRow] = Field(default_factory=list)
    breakdown: dict[str, float] = Field(default_factory=dict)  # by kind
    years_total: float = 0.0
    skill_years: dict[str, float] = Field(default_factory=dict)
    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    retrieval_score: float = 0.0
    stage: Literal["screen", "deep"] = "screen"


class DeepAnalysis(BaseModel):
    candidate_id: str
    depth_score: float
    summary: str
    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    red_flags: list[str] = Field(default_factory=list)
    interview_questions: list[dict] = Field(default_factory=list)
    timeline: list[str] = Field(default_factory=list)
    used_llm: bool = False
    verification: list[str] = Field(default_factory=list)  # claims cross-checked with search_in_file


class Recommendation(BaseModel):
    candidate_id: str
    name: str
    decision: Literal["HIRE", "NO-HIRE", "BORDERLINE"]
    confidence: float
    score: float
    rationale: str
    improvement_suggestions: list[str] = Field(default_factory=list)


def _merge_dicts(a: dict, b: dict) -> dict:
    out = dict(a or {})
    out.update(b or {})
    return out


class AgentState(TypedDict, total=False):
    # --- conversation ---
    messages: Annotated[list, add_messages]  # full conversation history
    feedback: str  # latest human message
    intent: dict  # classified intent + params for the latest message
    # --- job understanding ---
    jd_text: str
    jd_sections: dict
    requirements: dict  # Requirements.model_dump()
    previous_requirements: dict
    # --- candidates ---
    candidate_pool: list[str]  # candidate ids returned by retrieval
    shortlist: list[dict]  # CandidateScore dicts, sorted by rank
    ranking_history: list[dict]  # snapshots: {version, round, ranking:[{id,name,score,rows...}]}
    analyses: Annotated[dict, _merge_dicts]  # candidate_id -> DeepAnalysis dict (parallel fan-in)
    recommendations: dict  # candidate_id -> Recommendation dict
    # --- workflow ---
    round: Literal["screen", "deep", "final"]
    pending_final: bool
    focus: list[str]  # candidates most recently discussed (resolves "his gaps", "them")
    excluded: list[str]  # candidates the recruiter rejected
    req_changed: bool
    pool_scores: dict  # candidate_id -> retrieval score
    pool_rank: dict  # candidate_id -> rank within the scored pool
    deep_targets: list[str]
    report: str
    change_note: str
    trace: Annotated[list, operator.add]  # visible agent reasoning / tool calls
