"""Command-line chat for the matching agent.

    python chat_cli.py --jd data/jd_senior_react.txt
    python chat_cli.py "Find me candidates with React and 3+ years experience" --trace
"""
import argparse
import os
import sys

DIM, BOLD, RESET = "\033[2m", "\033[1m", "\033[0m"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="?", help="job description or search query")
    ap.add_argument("--jd", help="path to a JD file (txt/md/docx/pdf)")
    ap.add_argument("--trace", action="store_true", help="show tool calls and reasoning steps")
    ap.add_argument("--offline", action="store_true", help="force the deterministic (no-LLM) path")
    a = ap.parse_args()
    if a.offline:
        os.environ["MATCHING_AGENT_OFFLINE"] = "1"
    from llm import llm
    from matching_agent import MatchingSession

    first = f"@{a.jd}" if a.jd else a.query or input("Paste a JD or describe the role: ").strip()
    s = MatchingSession()
    print(f"{DIM}mode: {llm.label}{RESET}")
    turn = s.start(first)
    while True:
        if a.trace:
            print(DIM + "\n".join("  " + t for t in turn.trace) + RESET)
        print(f"\n{BOLD}Agent:{RESET}\n{turn.reply}\n")
        if turn.done:
            break
        try:
            user = input(f"{BOLD}You:{RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            user = "done"
        turn = s.send(user or "help")


if __name__ == "__main__":
    sys.exit(main())
