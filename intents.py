"""Intent routing for the matching agent: reference resolution ("top 3", "#2", "John", "his"),
rule-based classification, LLM-first classification with rule fallback, and LLM requirement edits."""
from __future__ import annotations

import re
from pathlib import Path

import agent_tools as at
from llm import llm
from resume_parser import canonical_skill, display, find_skills, parse_resume
from schemas import Requirements
from scoring import normalize_requirements
from tools import fs_tools


_names_cache: dict = {}


def known_names() -> dict[str, str]:
    key = tuple(fs_tools.list_files(at.RESUME_DIR))
    if _names_cache.get("key") != key:
        names = {}
        for f in key:
            try:
                names[Path(f).stem] = parse_resume(f).name
            except Exception:  # unreadable resume: cannot be referenced by name
                continue
        _names_cache["key"], _names_cache["names"] = key, names
    return _names_cache["names"]


_NUM_WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}


_ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10}


_PRON = re.compile(r"\b(he|him|his|she|her|hers|they|them|their|this candidate|that candidate|this person|that person|that one|this one)\b")
_SINGULAR = re.compile(r"\b(he|him|his|she|her|hers|this candidate|that candidate|this person|that person|that one|this one)\b")
_EDIT_CUE = re.compile(r"\b(make|add|drop|remove|ignore|require|must|nice[- ]to[- ]have|at least|minimum|prioriti[sz]e|also need|also require|focus more|matters? more|no longer|don'?t need|exclude|only)\b", re.I)


def resolve_refs(text: str, state) -> list[str]:
    """Turn 'top 3', '#2', 'John', 'cand_017' into candidate ids (in order of mention)."""
    sl = state.get("shortlist") or []
    low = text.lower()
    found: list[tuple[int, str]] = []
    for m in re.finditer(r"cand_\d{3}", low):
        found.append((m.start(), m.group(0)))
    m = re.search(r"\b(?:top|first|best)\s+(\d+|" + "|".join(_NUM_WORDS) + r")\b", low)
    if m:
        n = int(m.group(1)) if m.group(1).isdigit() else _NUM_WORDS[m.group(1)]
        found += [(m.start() + i, c["candidate_id"]) for i, c in enumerate(sl[:n])]
    for m in re.finditer(r"(?:#|\brank(?:ed)?\s*(?:#|number|no\.?)?\s*|\bnumber\s+|\bno\.?\s*)(\d{1,2})\b", low):
        k = int(m.group(1))
        if 1 <= k <= len(sl):
            found.append((m.start(), sl[k - 1]["candidate_id"]))
    for m in re.finditer(r"\b(?:the\s+)?(" + "|".join(_ORD) + r"|\d{1,2}(?:st|nd|rd|th))\s+(?:candidate|one|match|person|applicant|resume)\b", low):
        k = _ORD.get(m.group(1)) or int(re.sub(r"\D", "", m.group(1)))
        if 1 <= k <= len(sl):
            found.append((m.start(), sl[k - 1]["candidate_id"]))
    names = known_names()
    rank = {c["candidate_id"]: i for i, c in enumerate(sl)}
    order = lambda cid: rank.get(cid, 10**6)
    for full in sorted(set(names.values()), key=len, reverse=True):  # full names first
        for m in re.finditer(r"\b" + re.escape(full.lower()) + r"\b", low):
            cid = min((c for c, n in names.items() if n == full), key=order)
            found.append((m.start(), cid))
    covered = [(p, p + 1) for p, _ in found]
    tokens: dict[str, list[str]] = {}
    for cid, n in names.items():
        for tok in n.lower().split():
            tokens.setdefault(tok, []).append(cid)
    for tok, cids in tokens.items():
        for m in re.finditer(r"\b" + re.escape(tok) + r"\b", low):
            if any(a <= m.start() <= b + len(tok) for a, b in covered):
                continue
            found.append((m.start(), min(cids, key=order)))
    out: list[str] = []
    for _, cid in sorted(found):
        if cid not in out:
            out.append(cid)
    if not out and state.get("focus") and _PRON.search(low):  # "what are his gaps?", "remove them"
        focus = list(state["focus"])
        out = focus[:1] if _SINGULAR.search(low) else focus
    return out


def classify_rules(text: str, state) -> dict:
    t = text.lower().strip()
    refs = resolve_refs(text, state)
    n = None
    m = re.search(r"top\s*(\d+)", t)
    if m:
        n = int(m.group(1))
    if re.fullmatch(r"(done|exit|quit|bye|stop|finish|end|that'?s all|that'?s it|thanks?,?\s*(bye|that'?s all)?)\W*", t) or re.match(r"(i'?m\s+)?(done|finished)\b", t):
        return {"intent": "finish"}
    if not state.get("shortlist") and (find_skills(text) or re.search(r"\d+\s*\+?\s*(years|yrs)", t)):
        return {"intent": "new_search"}
    if re.search(r"\bfinal (recommendation|decision|round|verdict)|hire or no|hire/no|who should (we|i) hire|make (the|a) decision|round 3|hire recommendation", t):
        return {"intent": "final"}
    if re.search(r"deep (dive|analysis|dig)|second round|round 2|analy[sz]e (the )?top|dig deeper|in[- ]depth|deeper analysis", t):
        return {"intent": "deep_dive", "n": n}
    if re.search(r"interview question|screening question", t):
        return {"intent": "interview", "refs": refs}
    if re.search(r"what changed|ranking (change|moved|shift)|why did .{0,40}(move|drop|rise|change|fall)|how did the ranking", t):
        return {"intent": "explain", "sub": "change", "refs": refs}
    if re.search(r"\b(compare|side[- ]by[- ]side|head[- ]to[- ]head|versus)\b|\bvs\.?\b", t):
        return {"intent": "compare", "refs": refs, "n": n}
    if re.search(r"\bwhy\b|\bexplain\b|how come|what makes", t) and (re.search(r"rank|higher|lower|above|below|ahead|behind|better|worse|beat|outrank|top|#\d|first|second|third|last", t) or len(refs) >= 1):
        return {"intent": "explain", "sub": "pair", "refs": refs}
    skills_here = find_skills(text)
    if re.search(r"\b(restore|reinstate|add back|bring back|undo (the )?(exclusion|removal))\b", t) and (refs or re.search(r"\b(everyone|everybody|all)\b", t)):
        return {"intent": "restore", "refs": refs}
    if refs and not skills_here and re.search(r"\b(exclude|reject|rule out|eliminate|discard|not interested in|take .{0,20} off|remove|drop|skip|pass on|no longer consider)\b", t):
        return {"intent": "exclude", "refs": refs}
    if refs and (skills_here or re.search(r"what (skills|experience|technolog)", t)) and re.search(
            r"\b(does|do|did|has|have|is|can|could|check|verify|confirm|search|look|find|show|what)\b.*\b(experience|know|knows|worked|skilled|proficient|familiar|use[ds]?|background|resume|cv|skills?|mention|have|has)\b", t):
        return {"intent": "lookup", "refs": refs}
    if refs and re.search(r"report|profile|detail|tell me (more )?about|strength|gap|full analysis|summar|how (good|strong)|assess|why is .* (good|strong)", t):
        return {"intent": "candidate", "refs": refs}
    if re.match(r"(show|list|display|print)\b.*(short)?list|^(show|display)( me)?( the)?( current)?( ranking| results| top| candidates| report)", t):
        return {"intent": "show"}
    skills_in_text = find_skills(text)
    has_years = bool(re.search(r"\d+\s*\+?\s*(years|yrs)", t))
    state_has = bool(state.get("shortlist"))
    if _EDIT_CUE.search(t) and (skills_in_text or has_years or re.search(r"prioriti|matters? more|focus", t) or at.custom_skills(text)):
        return {"intent": "refine"}
    if re.match(r"(find|search|look for|get me|show me|i need|looking for|who has|candidates? (with|who))", t) and (skills_in_text or has_years):
        if state_has and re.search(r"\b(also|additionally|in addition|plus|as well)\b", t):
            return {"intent": "refine"}
        return {"intent": "new_search"}
    if skills_in_text and state_has and re.search(r"\b(and|with)\b", t) and len(t.split()) <= 8:
        return {"intent": "refine"}
    return {"intent": "chat"}


_INTENTS = {"refine", "new_search", "compare", "explain", "candidate", "interview", "deep_dive", "final", "show", "chat", "finish",
            "lookup", "exclude", "restore"}


def classify(text: str, state) -> dict:
    rules = classify_rules(text, state)
    if not llm.available:
        return rules
    sl = [f"#{i + 1} {c['name']} ({c['candidate_id']}) {c['total']:.2f}" for i, c in enumerate(state.get("shortlist") or [])]
    data = llm.json(
        "Classify the recruiter's message for a resume-matching agent. JSON: {\"intent\": one of "
        f"{sorted(_INTENTS)}, \"candidates\": [names/ids/ranks mentioned], \"n\": int|null, \"sub\": \"change\"|\"pair\"|null, "
        "\"edits\": {\"must_add\":[skill],\"nice_add\":[skill],\"remove\":[skill],\"min_years\":int|null,\"skill_years\":{skill:int},"
        "\"clear_years\":bool,\"weights\":{\"must|nice|experience|depth\":float}} | null}. "
        "refine = change current requirements; new_search = brand-new criteria; explain = why one candidate ranks above another or why ranking changed; "
        "lookup = a factual question about what is in one candidate's resume; exclude/restore = reject or reinstate a candidate.",
        f"Current requirements: {state.get('requirements')}\nShortlist: {sl}\nMessage: {text}")
    if data and data.get("intent") == "chat" and rules["intent"] != "chat":
        return rules  # LLM shrugged but a rule matched a concrete command → trust the rule
    if data and data.get("intent") in _INTENTS:
        out = {"intent": data["intent"], "n": data.get("n"), "sub": data.get("sub") or rules.get("sub", "pair"),
               "refs": rules.get("refs") or resolve_refs(" ".join(map(str, data.get("candidates") or [])), state) or resolve_refs(text, state)}
        if data.get("edits"):
            out["llm_edits"] = data["edits"]
        return out
    return rules


def apply_llm_edits(req: Requirements, e: dict) -> tuple[Requirements, list[str]]:
    req, ch = req.model_copy(deep=True), []
    for s in map(canonical_skill, e.get("must_add") or []):
        req.nice_to_have = [x for x in req.nice_to_have if x != s]
        if s not in req.must_have:
            req.must_have.append(s)
            ch.append(f"**{display(s)}** is now a must-have")
    for s in map(canonical_skill, e.get("nice_add") or []):
        req.must_have = [x for x in req.must_have if x != s]
        if s not in req.nice_to_have:
            req.nice_to_have.append(s)
            ch.append(f"**{display(s)}** is now nice-to-have")
    for s in map(canonical_skill, e.get("remove") or []):
        if s in req.must_have or s in req.nice_to_have:
            req.must_have = [x for x in req.must_have if x != s]
            req.nice_to_have = [x for x in req.nice_to_have if x != s]
            req.skill_years.pop(s, None)
            ch.append(f"removed **{display(s)}**")
    if e.get("clear_years"):
        req.min_years, req.skill_years = None, {}
        ch.append("removed the years-of-experience requirement")
    if e.get("min_years"):
        req.min_years = int(e["min_years"])
        ch.append(f"total experience set to ≥ {req.min_years} yrs")
    for s, y in (e.get("skill_years") or {}).items():
        s = canonical_skill(s)
        req.skill_years[s] = int(y)
        if s not in req.must_have:
            req.must_have.append(s)
        ch.append(f"{display(s)} experience set to ≥ {int(y)} yrs")
    for k, v in (e.get("weights") or {}).items():
        if k in req.weights:
            req.weights[k] = float(v)
            ch.append(f"scoring weight on **{k}** set to {float(v):.2f}")
    if ch:
        req.version += 1
    return normalize_requirements(req), ch
