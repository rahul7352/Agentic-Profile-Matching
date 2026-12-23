"""Run all scenarios, assert their checks, and write transcripts/*.md (+ summary table)."""
import os
os.environ.setdefault("MATCHING_AGENT_OFFLINE", "1")
from matching_agent import MatchingSession
from scenarios import SCENARIOS
from pathlib import Path


def run(sc, write=True):
    s = MatchingSession()
    md = [f"# Scenario {sc['name']}: {sc['title']}\n"]
    for i, (user, check) in enumerate(sc["turns"]):
        t = s.start(user) if i == 0 else s.send(user)
        check(t, s)
        md += [f"### Turn {i + 1} — user\n> {user}\n", "<details><summary>Agent trace</summary>\n\n```text\n" + "\n".join(t.trace) + "\n```\n</details>\n", f"### Turn {i + 1} — agent\n\n{t.reply}\n"]
    if write:
        Path("transcripts").mkdir(exist_ok=True)
        Path(f"transcripts/{sc['name']}.md").write_text("\n".join(md), encoding="utf-8")
    return len(sc["turns"])


if __name__ == "__main__":
    print("| Scenario | Turns | Result |\n|---|---|---|")
    for sc in SCENARIOS:
        n = run(sc)
        print(f"| {sc['title']} | {n} | ✅ pass |")
