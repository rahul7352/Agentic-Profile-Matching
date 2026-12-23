"""Generate a reproducible synthetic dataset: 100 resumes (TXT / PDF / DOCX) + ground truth.

Archetypes deliberately include hard cases: keyword stuffers, ReactJS/React.js wording variants,
React Native-only mobile devs, career gaps, adjacent-framework devs and undated resumes.

    python generate_data.py            # writes data/resumes/*.{txt,pdf,docx} and data/ground_truth.json
"""
from __future__ import annotations

import json
import random
import shutil
from pathlib import Path

from resume_parser import REF_YEAR, mentions, union_years

SEED = 7
OUT = Path("data/resumes")
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
FIRST = ("Aarav Priya Rohan Ananya Vikram Neha Arjun Kavya Siddharth Meera Karthik Divya Rahul Sneha Aditya Ishita Nikhil "
         "Pooja Varun Tanvi Amit Riya Sanjay Nisha Manish Shruti Gaurav Aditi Harsh Swati Kunal Pallavi Rajat Deepa Mohit "
         "Sara Liam Emma Noah Olivia Lucas Mia Ethan Chloe Daniel Grace Samuel Hannah Omar Leila Mateo Sofia Yusuf Aisha").split()
LAST = ("Sharma Iyer Reddy Nair Gupta Mehta Kapoor Joshi Rao Banerjee Chatterjee Patel Desai Menon Pillai Bhatt Malhotra "
        "Khanna Verma Agarwal Sinha Das Ghosh Kulkarni Naidu Chopra Bose Saxena Tiwari Mishra Walker Bennett Nguyen Silva "
        "Hassan Rossi Novak Keller Lopez Costa Okafor Haddad Tanaka Kim Lindberg").split()
COMPANIES = ("Nimbus Labs|Orbit Systems|BlueFin Tech|Kestrel Software|Lumen Digital|Pioneer Cloud|Apex Retail Tech|Quanta Soft|"
             "Zephyr Analytics|HarborPay|Cobalt Health|Vertex Mobility|Sapphire Media|Ironwood Logistics|Meridian Bank Tech|"
             "Aurora Commerce|Helix Data|Summit Learning|Polaris Travel|Redwood Apps").split("|")
CITIES = ["Bengaluru", "Hyderabad", "Pune", "Chennai", "Mumbai", "Gurugram", "Remote"]
UNIS = ["National Institute of Technology", "State Engineering University", "City Institute of Technology", "Metro University"]

TITLES = {
    "frontend": ["Frontend Developer", "Software Engineer (Frontend)", "Senior Frontend Engineer", "Lead Frontend Engineer"],
    "fullstack": ["Full Stack Developer", "Software Engineer", "Senior Full Stack Engineer", "Lead Engineer"],
    "java": ["Java Developer", "Software Engineer", "Senior Backend Engineer", "Tech Lead"],
    "python": ["Python Developer", "Backend Engineer", "Senior Backend Engineer", "Staff Engineer"],
    "data": ["Data Analyst", "Data Scientist", "Senior Data Scientist", "Lead ML Engineer"],
    "devops": ["DevOps Engineer", "Site Reliability Engineer", "Senior DevOps Engineer", "Platform Lead"],
    "mobile": ["Mobile Developer", "React Native Developer", "Senior Mobile Engineer", "Mobile Tech Lead"],
}
B = {  # bullet pools; {R}=React spelling, {TS}, {STATE}, {API}, {TEST}, {n} {p} {a} {b} are filled per bullet
    "react": ["Built and maintained a {R}{TS} component library adopted by {n} product teams, cutting UI delivery time by {p}%",
              "Migrated legacy pages to {R}, improving Lighthouse performance score from {a} to {b}",
              "Implemented state management with {STATE} for a dashboard serving {n}k daily users",
              "Raised front-end test coverage from {a}% to {b}% using {TEST}",
              "Integrated {API} and optimized {R} rendering, reducing page load time by {p}%",
              "Partnered with design and product to ship {n} customer-facing features in {R}",
              "Led accessibility (WCAG) improvements across the checkout flow built in {R}"],
    "legacy_js": ["Built interactive pages with jQuery and JavaScript for internal tools used by {n}k employees",
                  "Reduced bundle size by {p}% by introducing webpack and code splitting",
                  "Maintained HTML/CSS templates and fixed {n}0+ cross-browser bugs"],
    "vue": ["Developed Vue.js single-page apps serving {n}k monthly users", "Built reusable Vue components and Vuex stores, cutting duplicate code by {p}%",
            "Improved Core Web Vitals, raising Lighthouse score from {a} to {b}"],
    "angular": ["Developed Angular modules for a B2B portal used by {n}k customers", "Introduced lazy loading in Angular, reducing initial load time by {p}%",
                "Wrote unit tests with Jasmine, raising coverage from {a}% to {b}%"],
    "node": ["Built Node.js REST APIs handling {n}k requests per minute", "Designed a GraphQL gateway in Node.js merging {n} services",
             "Added CI/CD pipelines cutting release time by {p}%"],
    "java": ["Designed Spring Boot microservices processing {n}k transactions per hour", "Built Kafka event pipelines with exactly-once delivery for {n} services",
             "Tuned PostgreSQL queries, reducing p95 latency by {p}%", "Containerised services with Docker and deployed to AWS, achieving 99.9% uptime",
             "Mentored {n} junior engineers and led design reviews"],
    "python": ["Built Django REST APIs serving {n}k daily active users", "Implemented FastAPI services with Redis caching, cutting latency by {p}%",
               "Automated ETL jobs with Airflow processing {n}0GB daily", "Deployed services on AWS with Terraform and Docker"],
    "data": ["Trained PyTorch models improving conversion prediction AUC from 0.{a} to 0.{b}", "Built pandas and Spark pipelines processing {n}M rows daily",
             "Deployed NLP models for ticket triage, saving {n}0 analyst hours weekly", "Designed A/B tests that lifted retention by {p}%"],
    "devops": ["Managed Kubernetes clusters running {n}0+ services", "Codified infrastructure with Terraform across {n} AWS accounts",
               "Built Jenkins and GitHub Actions CI/CD pipelines, cutting deploy time by {p}%", "Reduced cloud spend by {p}% through right-sizing and autoscaling",
               "Set up Docker-based build and monitoring stacks"],
    "mobile": ["Shipped React Native apps with {n}0k+ downloads", "Integrated native Swift and Kotlin modules into React Native apps",
               "Cut app crash rate by {p}% through profiling and release monitoring"],
    "qa": ["Wrote and maintained SQL reports for {n} stakeholders", "Provided L2 support, resolving {n}0+ tickets monthly",
           "Documented release processes and coordinated {n} deployments"],
}
ARCH = [  # (archetype, count, family, total years range, extra)
    ("strong_react", 14, "frontend", (4.5, 9.5)), ("mid_react", 8, "frontend", (3.0, 4.5)), ("junior_react", 8, "frontend", (1.0, 2.4)),
    ("react_variant", 6, "frontend", (3.0, 6.0)), ("react_stuffer", 6, "java", (3.5, 5.5)), ("react_native", 5, "mobile", (3.0, 6.0)),
    ("vue_angular", 10, "frontend", (3.0, 8.0)), ("fullstack_react", 6, "fullstack", (3.0, 7.0)), ("career_gap_react", 4, "frontend", (5.0, 8.0)),
    ("java_backend", 10, "java", (3.0, 10.0)), ("python_backend", 8, "python", (2.0, 9.0)), ("data_ml", 8, "data", (2.0, 8.0)),
    ("devops", 5, "devops", (3.0, 9.0)), ("undated_react", 2, "frontend", (4.0, 6.0)),
]
assert sum(a[1] for a in ARCH) == 100


def month_idx(y: int, m: int) -> int:
    return y * 12 + (m - 1)


def timeline(rng, months: int, n_roles: int, year_style: bool, gap_months: int = 0):
    """Return roles newest→oldest as dicts(start_idx, end_idx, present)."""
    end_idx = month_idx(2026, 11)
    cuts = sorted(rng.sample(range(8, max(9, months - 8)), n_roles - 1)) if n_roles > 1 and months > 24 else []
    durs, prev = [], 0
    for c in cuts + [months]:
        durs.append(c - prev)
        prev = c
    durs = [max(8, d) for d in durs][::-1]  # newest first
    roles, cur_end = [], end_idx
    for i, d in enumerate(durs):
        if year_style:
            d = max(12, round(d / 12) * 12)
            start_y = (cur_end // 12) - (d // 12) + (1 if i == 0 else 0)
            start = month_idx(start_y, 1)
            end = cur_end if i == 0 else month_idx(cur_end // 12, 12)
        else:
            start, end = cur_end - d + 1, cur_end
        roles.append({"start_idx": start, "end_idx": end, "present": i == 0})
        cur_end = start - 1 - (gap_months if i == (len(durs) // 2 - 1 if gap_months and len(durs) > 1 else -1) else rng.choice([0, 0, 1, 2]))
        if year_style:
            cur_end = month_idx((start // 12) - 1, 12)
    return roles


def fmt_date(idx: int, year_style: bool) -> str:
    return str(idx // 12) if year_style else f"{MON[idx % 12]} {idx // 12}"


def make_candidate(rng, arch: str, family: str, yr_range, name: str) -> dict:
    total_years = round(rng.uniform(*yr_range), 1)
    year_style = rng.random() < 0.35
    if arch == "career_gap_react":
        tl = timeline(rng, int(total_years * 12), 3, year_style, gap_months=26)
    else:
        tl = timeline(rng, int(total_years * 12), 1 if total_years < 2.5 else (2 if total_years < 5 else 3), year_style)
    R = {"react_variant": rng.choice(["ReactJS", "React.js"])}.get(arch, "React")
    ts = rng.random() < (0.8 if arch in ("strong_react", "mid_react", "react_variant") else 0.5)
    ctx = {"R": R, "TS": " and TypeScript" if ts else "", "STATE": rng.choice(["Redux", "Context API"]),
           "API": rng.choice(["GraphQL APIs", "REST APIs"]), "TEST": rng.choice(["Jest", "Jest and React Testing Library"])}
    pool_for_role = []
    for i in range(len(tl)):  # index 0 = newest
        oldest = i == len(tl) - 1 and len(tl) > 1
        if arch in ("strong_react", "mid_react", "junior_react", "react_variant", "career_gap_react", "undated_react"):
            key = "legacy_js" if (oldest and rng.random() < 0.3) else "react"
        elif arch == "fullstack_react":
            key = "node" if i % 2 else "react"
        elif arch == "vue_angular":
            key = rng.choice(["vue", "angular"]) if i == 0 else None
            key = key or pool_for_role[0]
        elif arch == "react_native":
            key = "mobile"
        elif arch == "react_stuffer":
            key = "java" if i < len(tl) - 1 else "qa"
        else:
            key = {"java_backend": "java", "python_backend": "python", "data_ml": "data", "devops": "devops"}[arch]
        pool_for_role.append(key)
    roles = []
    for i, (t, key) in enumerate(zip(tl, pool_for_role)):
        lvl = min(3, len(tl) - 1 - i) if len(tl) > 1 else rng.choice([0, 1])
        title = TITLES[family][lvl if len(tl) > 1 else min(lvl, 1)]
        if arch == "vue_angular" and key in ("vue", "angular"):
            pass
        bullets = []
        for tpl in rng.sample(B[key], k=min(len(B[key]), rng.choice([3, 4, 4]))):
            bullets.append(tpl.format(n=rng.randint(3, 40), p=rng.randint(15, 60), a=rng.randint(40, 70), b=rng.randint(80, 98), **ctx))
        roles.append({**t, "title": title, "company": rng.choice(COMPANIES), "bullets": bullets, "key": key})
    # --- skills section
    base = {"strong_react": [R, "JavaScript", "HTML", "CSS", "Git"], "mid_react": [R, "JavaScript", "HTML", "CSS", "Git"],
            "junior_react": [R, "JavaScript", "HTML", "CSS"], "react_variant": [R, "JavaScript", "CSS", "Git"],
            "career_gap_react": [R, "JavaScript", "CSS", "Git"], "undated_react": [R, "JavaScript", "CSS"],
            "fullstack_react": [R, "Node.js", "SQL", "JavaScript", "Git"], "vue_angular": ["JavaScript", "HTML", "CSS", "Git"],
            "react_native": ["React Native", "Swift", "Kotlin", "JavaScript"], "react_stuffer": ["Java", "Spring Boot", "SQL", "Git"],
            "java_backend": ["Java", "Spring Boot", "PostgreSQL", "Kafka", "Docker", "Git"], "python_backend": ["Python", "Django", "PostgreSQL", "Redis", "AWS"],
            "data_ml": ["Python", "pandas", "PyTorch", "Spark", "SQL"], "devops": ["Kubernetes", "Docker", "Terraform", "AWS", "Jenkins", "CI/CD"]}[arch]
    sk = list(base)
    if ts and arch not in ("java_backend", "python_backend", "data_ml", "devops"):
        sk.append("TypeScript")
    if arch in ("strong_react", "mid_react", "react_variant", "career_gap_react", "fullstack_react"):
        sk += rng.sample(["GraphQL", "Next.js", "Jest", "Redux", "AWS", "Docker", "Kubernetes"], k=rng.randint(1, 4))
    if arch == "react_stuffer":
        sk += ["React", "ReactJS", "React.js", "TypeScript", "Redux", "GraphQL", "Next.js", "Jest", "Kubernetes"]
    if arch == "vue_angular" and rng.random() < 0.5:
        sk.append("React")  # listed-only
    sk = list(dict.fromkeys(sk))
    # --- summary
    est_years = int(total_years)
    if arch == "react_stuffer":
        summary = "Senior React expert with 10+ years of React, ReactJS and TypeScript experience building enterprise UIs."
    elif arch in ("java_backend", "python_backend", "data_ml", "devops", "vue_angular", "react_native"):
        summary = f"{family.title()} engineer with {est_years}+ years of experience delivering reliable, well-tested software."
    else:
        summary = f"Frontend engineer with {est_years}+ years of experience building {R} applications for large user bases."
    return {"name": name, "arch": arch, "roles": roles, "skills": sk, "summary": summary, "year_style": year_style, "city": rng.choice(CITIES),
            "uni": rng.choice(UNIS), "grad": 2026 - int(total_years) - rng.randint(4, 6), "family": family, "undated": arch == "undated_react",
            "projects": ["Personal portfolio built with React and Next.js", "Open-source contributor to a React form library"] if arch == "junior_react" and rng.random() < 0.5 else []}


def render(c: dict) -> str:
    L = [c["name"], f"{c['name'].lower().replace(' ', '.')}@example.com | +91 9{random.Random(c['name']).randint(10**8, 10**9 - 1)} | {c['city']}", ""]
    L += ["SUMMARY", c["summary"], "", "EXPERIENCE"]
    for r in c["roles"]:
        if c["undated"]:
            L.append(f"{r['title']} — {r['company']}")
        else:
            end = "Present" if r["present"] else fmt_date(r["end_idx"], c["year_style"])
            L.append(f"{r['title']} — {r['company']} ({fmt_date(r['start_idx'], c['year_style'])} – {end})")
        L += [f"- {b}" for b in r["bullets"]]
        L.append("")
    if c["projects"]:
        L += ["PROJECTS"] + [f"- {p}" for p in c["projects"]] + [""]
    L += ["SKILLS", ", ".join(c["skills"]), "", "EDUCATION", f"B.Tech Computer Science, {c['uni']} ({c['grad'] - 4} – {c['grad']})"]
    return "\n".join(L)


def truth(c: dict) -> dict:
    iv, ivt = [], []
    for r in c["roles"]:
        s = r["start_idx"] / 12
        e = REF_YEAR if r["present"] else (r["end_idx"] + 1) / 12
        text = " ".join(r["bullets"]) + r["title"]
        if not c["undated"]:
            if mentions(text, "react"):
                iv.append((s, e))
            ivt.append((s, e))
    ry = union_years(iv)
    ts_ev = any(mentions(" ".join(r["bullets"]), "typescript") for r in c["roles"])
    return {"react_years": ry, "total_years": union_years(ivt), "typescript_evidence": ts_ev,
            "relevance": (2 if ts_ev else 1) if ry >= 3 else 0}


def write_files(c: dict, cid: str, fmt: str):
    text = render(c)
    p = OUT / f"{cid}.{fmt}"
    if fmt == "txt":
        p.write_text(text, encoding="utf-8")
    elif fmt == "docx":
        from docx import Document

        d = Document()
        for line in text.splitlines():
            par = d.add_paragraph(line)
            if line.isupper() and len(line) < 20 or line == c["name"]:
                for run in par.runs:
                    run.bold = True
        d.save(p)
    else:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
        from xml.sax.saxutils import escape

        st = getSampleStyleSheet()
        body = ParagraphStyle("b", parent=st["Normal"], fontSize=9.5, leading=12)
        head = ParagraphStyle("h", parent=st["Normal"], fontName="Helvetica-Bold", fontSize=11, leading=14)
        doc = SimpleDocTemplate(str(p), pagesize=letter, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
        story = []
        for line in text.splitlines():
            if not line.strip():
                story.append(Spacer(1, 5))
            else:
                story.append(Paragraph(escape(line), head if (line.isupper() and len(line) < 20) or line == c["name"] else body))
        doc.build(story)


def main():
    rng = random.Random(SEED)
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    used = set()
    forced = {"strong_react": ["John Mitchell"], "mid_react": ["Jane Foster"], "java_backend": ["John Carter"]}
    plan = []
    for arch, n, fam, yr in ARCH:
        for k in range(n):
            plan.append((arch, fam, yr, forced.get(arch, [None] * n)[k] if k < len(forced.get(arch, [])) else None))
    rng.shuffle(plan)
    fmts = ["txt"] * 34 + ["pdf"] * 33 + ["docx"] * 33
    rng.shuffle(fmts)
    gt = {}
    for i, ((arch, fam, yr, forced_name), fmt) in enumerate(zip(plan, fmts), 1):
        name = forced_name
        while not name:
            cand = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
            if cand not in used:
                name = cand
        used.add(name)
        cid = f"cand_{i:03d}"
        c = make_candidate(rng, arch, fam, yr, name)
        write_files(c, cid, fmt)
        gt[cid] = {"name": name, "archetype": arch, "format": fmt, **truth(c)}
    Path("data/ground_truth.json").write_text(json.dumps(gt, indent=1))
    rel = sum(1 for v in gt.values() if v["relevance"] > 0)
    print(f"wrote {len(gt)} resumes; {rel} truly relevant to 'React with 3+ yrs React experience'")


if __name__ == "__main__":
    main()
