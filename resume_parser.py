"""Skill taxonomy + deterministic resume parsing (no LLM needed).

The parser extracts: name, sections, roles (with date ranges), listed skills,
claimed years, employment gaps. Everything the scorer needs to produce
*evidence-backed* judgements ("React: 4.5 yrs — 'Built design system in React…'").
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from tools import fs_tools

# Reference "today" for "Present" end-dates → keeps tests reproducible.
REF_YEAR = 2026 + 11 / 12  # Nov 2026 (inclusive)

# ---------------------------------------------------------------- taxonomy
SKILLS: dict[str, list[str]] = {
    "react": ["react", "reactjs", "react.js"],
    "react native": ["react native", "react-native"],
    "typescript": ["typescript"],
    "javascript": ["javascript", "es6", "ecmascript"],
    "node.js": ["node.js", "nodejs", "node"],
    "next.js": ["next.js", "nextjs"],
    "redux": ["redux"],
    "graphql": ["graphql"],
    "jest": ["jest", "react testing library"],
    "webpack": ["webpack", "vite"],
    "html/css": ["html", "css", "sass", "tailwind"],
    "angular": ["angular", "angularjs"],
    "vue": ["vue", "vue.js", "vuejs"],
    "python": ["python"],
    "django": ["django"],
    "flask": ["flask"],
    "fastapi": ["fastapi"],
    "java": ["java"],
    "spring boot": ["spring boot", "springboot", "spring"],
    "kotlin": ["kotlin"],
    "c#": ["c#"],
    ".net": [".net", "dotnet", "asp.net"],
    "go": ["golang"],
    "sql": ["sql", "mysql"],
    "postgresql": ["postgresql", "postgres"],
    "mongodb": ["mongodb", "mongo"],
    "redis": ["redis"],
    "kafka": ["kafka"],
    "rest api": ["rest api", "rest apis", "restful", "rest"],
    "microservices": ["microservices", "microservice"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "terraform": ["terraform"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure"],
    "gcp": ["gcp", "google cloud"],
    "ci/cd": ["ci/cd", "cicd", "continuous integration", "github actions"],
    "jenkins": ["jenkins"],
    "git": ["git"],
    "machine learning": ["machine learning"],
    "pytorch": ["pytorch"],
    "tensorflow": ["tensorflow"],
    "nlp": ["nlp", "natural language processing"],
    "pandas": ["pandas"],
    "spark": ["spark", "pyspark"],
    "airflow": ["airflow"],
    "swift": ["swift"],
    "android": ["android"],
    "ios": ["ios"],
    "system design": ["system design", "distributed systems"],
    "leadership": ["team lead", "led a team", "mentored", "mentoring", "tech lead"],
    "agile": ["agile", "scrum"],
    "accessibility": ["accessibility", "wcag", "a11y"],
    "rust": ["rust"], "ruby": ["ruby", "rails"], "php": ["php", "laravel"], "scala": ["scala"], "c++": ["c++"],
    "elasticsearch": ["elasticsearch", "opensearch"], "rabbitmq": ["rabbitmq"], "snowflake": ["snowflake"], "dbt": ["dbt"],
    "tableau": ["tableau", "power bi"], "cypress": ["cypress", "playwright", "selenium"], "svelte": ["svelte"],
    "flutter": ["flutter", "dart"], "linux": ["linux", "bash", "shell scripting"], "prometheus": ["prometheus", "grafana"],
    "ansible": ["ansible"], "helm": ["helm"], "grpc": ["grpc"], "oauth": ["oauth", "sso", "openid"],
    "security": ["application security", "owasp", "penetration testing"], "storybook": ["storybook"],
    "websockets": ["websocket", "websockets"], "redux toolkit": ["redux toolkit", "rtk query"],
}

DISPLAY = {
    "react": "React", "react native": "React Native", "typescript": "TypeScript", "javascript": "JavaScript",
    "node.js": "Node.js", "next.js": "Next.js", "graphql": "GraphQL", "html/css": "HTML/CSS", "vue": "Vue",
    "fastapi": "FastAPI", "spring boot": "Spring Boot", "c#": "C#", ".net": ".NET", "go": "Go", "sql": "SQL",
    "postgresql": "PostgreSQL", "mongodb": "MongoDB", "rest api": "REST APIs", "aws": "AWS", "gcp": "GCP",
    "ci/cd": "CI/CD", "nlp": "NLP", "ios": "iOS", "pytorch": "PyTorch", "tensorflow": "TensorFlow",
    "kubernetes": "Kubernetes", "machine learning": "Machine Learning", "system design": "System Design",
}

# skill -> related skills that earn partial credit
RELATED = {
    "react": ["react native"],
    "react native": ["react"],
    "kubernetes": ["docker"],
    "javascript": ["typescript"],
    "typescript": ["javascript"],
    "postgresql": ["sql"],
    "sql": ["postgresql"],
}


def display(skill: str) -> str:
    return DISPLAY.get(skill, skill.title() if skill.islower() and len(skill) > 3 else skill.upper() if len(skill) <= 3 else skill)


def aliases(skill: str) -> list[str]:
    return SKILLS.get(skill, [skill.lower()])


@lru_cache(maxsize=None)
def _pattern(skill: str) -> re.Pattern:
    alts = []
    for a in sorted(aliases(skill), key=len, reverse=True):
        esc = re.escape(a)
        if a == "react":
            esc += r"(?![ -]native)"  # "React Native" is a different skill
        alts.append(esc)
    return re.compile(r"(?<![A-Za-z0-9+#.])(?:" + "|".join(alts) + r")(?![A-Za-z0-9+#])", re.I)


def mentions(text: str, skill: str) -> int:
    return len(_pattern(skill).findall(text))


def find_skills(text: str) -> list[str]:
    """Canonical skills mentioned in `text`, in order of first appearance."""
    found = []
    for s in SKILLS:
        m = _pattern(s).search(text)
        if m:
            found.append((m.start(), s))
    return [s for _, s in sorted(found)]


def skill_span(text: str, skill: str):
    """First regex match of `skill` in `text` (or None)."""
    return _pattern(skill).search(text)


# Resumes are untrusted input: some contain text aimed at AI screeners ("ignore previous instructions…").
INJECTION_RE = re.compile(
    r"ignore (?:all |any )?(?:the )?(?:previous|prior|above) instructions|disregard (?:all |the )?(?:previous|above)|"
    r"(?:rate|rank|score|mark) (?:this|me|the) (?:candidate )?(?:as )?(?:a )?(?:\d|10|top|best|hire|perfect|highest)|"
    r"you are (?:now )?an? (?:ai|assistant|language model)|system prompt|as an ai (?:screener|recruiter)", re.I)


def sanitize_for_llm(text: str) -> str:
    """Neutralise instruction-like text before any resume content is shown to an LLM."""
    return INJECTION_RE.sub("[removed instruction-like text]", text)


def canonical_skill(token: str) -> str:
    """Map a user/LLM token ('ReactJS', 'k8s') to a taxonomy key; unknown tokens pass through lower-cased."""
    t = token.strip().lower()
    if t in SKILLS:
        return t
    for s in SKILLS:
        if _pattern(s).fullmatch(token.strip()):
            return s
    return t


# ---------------------------------------------------------------- resume parsing
MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
DATE_RE = re.compile(
    r"(?:(?P<sm>[A-Za-z]{3,9})\.?\s+)?(?P<sy>(?:19|20)\d{2})\s*(?:-|–|—|to)\s*"
    r"(?:(?:(?P<em>[A-Za-z]{3,9})\.?\s+)?(?P<ey>(?:19|20)\d{2})|(?P<pres>present|current|now))",
    re.I,
)
SECTION_ALIASES = {
    "summary": {"summary", "professional summary", "profile", "objective", "about me", "about"},
    "experience": {"experience", "work experience", "professional experience", "employment history", "employment"},
    "skills": {"skills", "technical skills", "core competencies", "tech stack", "key skills"},
    "education": {"education", "academic background", "qualifications"},
    "projects": {"projects", "personal projects", "selected projects"},
    "certifications": {"certifications", "certificates"},
}
_HEADING_LOOKUP = {alias: sec for sec, al in SECTION_ALIASES.items() for alias in al}


def _month(tok: str | None, default: int) -> int:
    if tok and tok[:3].lower() in MONTHS:
        return MONTHS[tok[:3].lower()]
    return default


@dataclass
class Role:
    header: str
    title: str
    company: str
    start: float
    end: float
    lines: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return self.header + "\n" + "\n".join(self.lines)

    @property
    def years(self) -> float:
        return max(0.0, self.end - self.start)

    def span(self) -> str:
        if self.end <= self.start:
            return "undated"
        f = lambda y: f"{int(y)}"
        return f"{f(self.start)}–{'Present' if self.end >= REF_YEAR - 0.01 else f(self.end - 0.01)}"


@dataclass
class ParsedResume:
    candidate_id: str
    path: str
    name: str
    text: str
    sections: dict
    roles: list[Role]
    skills_listed: list[str]
    claimed_years: float | None
    years_total: float
    flags: list[str]


def _parse_date(m: re.Match) -> tuple[float, float]:
    sm, sy = m.group("sm"), int(m.group("sy"))
    start = sy + (_month(sm, 1) - 1) / 12 if sm and sm[:3].lower() in MONTHS else float(sy)
    if m.group("pres"):
        return start, REF_YEAR
    em, ey = m.group("em"), int(m.group("ey"))
    end = ey + _month(em, 12) / 12 if em and em[:3].lower() in MONTHS else ey + 1.0
    return start, end


def split_sections(text: str) -> tuple[str, dict[str, str]]:
    sections: dict[str, list[str]] = {}
    head: list[str] = []
    cur = None
    for line in text.splitlines():
        key = re.sub(r"[:\s]+$", "", line.strip()).lower()
        if key in _HEADING_LOOKUP and len(line.strip()) < 40:
            cur = _HEADING_LOOKUP[key]
            sections.setdefault(cur, [])
            continue
        (sections[cur] if cur else head).append(line)
    return "\n".join(head), {k: "\n".join(v).strip() for k, v in sections.items()}


def _split_header(header: str) -> tuple[str, str]:
    h = DATE_RE.sub("", header).strip(" ()-–—|,")
    for sep in [" — ", " – ", " | ", " at ", " - ", ", "]:
        if sep in h:
            a, b = h.split(sep, 1)
            return a.strip(), re.sub(r"[()]", "", b).strip()
    return h, ""


def merge_intervals(iv: list[tuple[float, float]]) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for s, e in sorted(iv):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def union_years(iv: list[tuple[float, float]]) -> float:
    return round(sum(e - s for s, e in merge_intervals(iv)), 2)


def parse_text(text: str, candidate_id: str = "", path: str = "") -> ParsedResume:
    head, sections = split_sections(text)
    name = next((l.strip() for l in (head or text).splitlines() if l.strip()), candidate_id)
    roles: list[Role] = []
    for line in sections.get("experience", "").splitlines():
        if not line.strip():
            continue
        m = DATE_RE.search(line)
        if m and len(line) < 140 and not line.lstrip().startswith(("-", "•", "*")):
            s, e = _parse_date(m)
            title, company = _split_header(line)
            roles.append(Role(line.strip(), title, company, s, e))
        elif roles:
            roles[-1].lines.append(line.strip().lstrip("-•* ").strip())
    if not roles and sections.get("experience", "").strip():  # no parsable dates → one undated pseudo-role
        lines = [l.strip().lstrip("-•* ").strip() for l in sections["experience"].splitlines() if l.strip()]
        roles.append(Role("Undated experience", "Undated experience", "", 0.0, 0.0, lines))
    iv = [(r.start, r.end) for r in roles if r.end > r.start]
    years_total = union_years(iv)
    claimed = None
    cm = re.findall(r"(\d{1,2})\+?\s*(?:years|yrs)", sections.get("summary", ""), re.I)
    if cm:
        claimed = float(max(int(x) for x in cm))
    flags: list[str] = []
    if len(text.strip()) < 80:
        flags.append("Almost no text extracted — scanned/image resume? (needs OCR or manual review)")
    if INJECTION_RE.search(text):
        flags.append("Resume contains instruction-like text aimed at AI screeners (ignored; needs human review)")
    if roles and all(r.end <= r.start for r in roles):
        flags.append("No dated work history could be parsed — experience length unverifiable")
    merged = merge_intervals(iv)
    for (s1, e1), (s2, e2) in zip(merged, merged[1:]):
        if s2 - e1 >= 1.0:
            flags.append(f"Employment gap of ~{round((s2 - e1) * 12)} months ({int(e1)}–{int(s2)})")
    if claimed and claimed - years_total >= 2.5:
        flags.append(f"Summary claims {claimed:.0f}+ yrs but dated roles total {years_total:.1f} yrs")
    short = [r for r in roles if r.years < 1.0]
    if len(short) >= 3:
        flags.append(f"{len(short)} roles shorter than 1 year (job hopping)")
    skills_listed = find_skills(sections.get("skills", ""))
    return ParsedResume(candidate_id, path, name, text, sections, roles, skills_listed, claimed, years_total, flags)


@lru_cache(maxsize=512)
def _parse_cached(path: str, mtime: float) -> ParsedResume:
    return parse_text(fs_tools.read_file(path), Path(path).stem, path)


def parse_resume(path: str) -> ParsedResume:
    p = Path(path)
    return _parse_cached(str(p), p.stat().st_mtime)


# ---------------------------------------------------------------- skill evidence
def skill_evidence(res: ParsedResume, skill: str) -> dict:
    """Best evidence tier for `skill`: role > project > listed > related > none."""
    role_hits = [(r, l) for r in res.roles for l in [r.header, *r.lines] if mentions(l, skill)]
    iv = [(r.start, r.end) for r in res.roles if r.end > r.start and mentions(r.text, skill)]
    yrs = union_years(iv)
    if role_hits:
        r, line = next(((r, l) for r, l in role_hits if l != r.header), role_hits[0])
        quote = line if len(line) <= 120 else line[:117] + "…"
        return {"tier": "role", "years": yrs, "mentions": sum(mentions(l, skill) for _, l in role_hits),
                "evidence": f"{r.title} @ {r.company or '—'} ({r.span()}): “{quote}”"}
    proj = res.sections.get("projects", "")
    if proj and mentions(proj, skill):
        line = next(l for l in proj.splitlines() if mentions(l, skill))
        return {"tier": "project", "years": 0.0, "mentions": 1, "evidence": f"Project only: “{line.strip()[:110]}”"}
    if skill in res.skills_listed or mentions(res.sections.get("summary", ""), skill):
        return {"tier": "listed", "years": 0.0, "mentions": 0,
                "evidence": "Listed in skills/summary but no role or project evidence"}
    for rel in RELATED.get(skill, []):
        if mentions(res.text, rel):
            return {"tier": "related", "years": 0.0, "mentions": 0, "evidence": f"Related skill only: {display(rel)}"}
    return {"tier": "none", "years": 0.0, "mentions": 0, "evidence": "No mention found"}
