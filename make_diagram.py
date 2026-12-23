"""Render the compiled LangGraph as a state-machine diagram (docs/state_machine.{png,svg,mmd})."""
import os, subprocess
os.environ.setdefault("MATCHING_AGENT_OFFLINE", "1")
from matching_agent import build_graph

LABELS = {("classify_intent", "apply_refinement"): "refine /\nnew_search", ("classify_intent", "compare_node"): "compare",
          ("classify_intent", "explain_node"): "explain", ("classify_intent", "candidate_node"): "candidate /\ninterview",
          ("classify_intent", "deep_dispatch"): "deep_dive", ("classify_intent", "final_gate"): "final",
          ("classify_intent", "generate_report"): "show", ("classify_intent", "finalize"): "finish", ("classify_intent", "chat_node"): "chat / help", ("classify_intent", "lookup_node"): "lookup", ("classify_intent", "exclude_node"): "exclude /\nrestore",
          ("exclude_node", "rank_candidates"): "changed", ("exclude_node", "human_feedback"): "no change",
          ("apply_refinement", "search_resumes"): "requirements\nchanged", ("apply_refinement", "human_feedback"): "no change",
          ("extract_requirements", "search_resumes"): "criteria found", ("extract_requirements", "ask_for_criteria"): "nothing parsed",
          ("deep_dispatch", "analyze_candidate"): "Send × N\n(parallel)", ("collect_deep", "final_recommendation"): "pending final",
          ("collect_deep", "generate_report"): "round 2 only", ("final_gate", "deep_dispatch"): "needs round 2",
          ("final_gate", "final_recommendation"): "analyses ready"}
STYLE = {"parse_jd": "A", "extract_requirements": "A", "search_resumes": "A", "rank_candidates": "A", "generate_report": "A",
         "human_feedback": "H", "classify_intent": "B", "apply_refinement": "B", "compare_node": "B", "explain_node": "B",
         "candidate_node": "B", "chat_node": "B", "ask_for_criteria": "B", "lookup_node": "B", "exclude_node": "B", "deep_dispatch": "C", "analyze_candidate": "C",
         "collect_deep": "C", "final_gate": "C", "final_recommendation": "C", "finalize": "C"}
FILL = {"A": "#dbeafe", "B": "#dcfce7", "C": "#fef3c7", "H": "#fde2e2"}

g = build_graph().get_graph()
os.makedirs("docs", exist_ok=True)
open("docs/state_machine.mmd", "w").write(g.draw_mermaid())
dot = ['digraph G { rankdir=TB; nodesep=0.35; ranksep=0.5; fontname="Helvetica"; node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11]; edge [fontname="Helvetica", fontsize=9];']
for n in g.nodes:
    if n in ("__start__", "__end__"):
        dot.append(f'"{n}" [label="{"START" if n == "__start__" else "END"}", shape=oval, fillcolor="#e5e7eb"];')
    else:
        extra = ', penwidth=2, shape=box3d' if n == "human_feedback" else ""
        dot.append(f'"{n}" [label="{n}", fillcolor="{FILL[STYLE[n]]}"{extra}];')
for e in g.edges:
    lab = LABELS.get((e.source, e.target), "")
    style = 'style=dashed, color="#6b7280"' if e.conditional else 'color="#111827"'
    dot.append(f'"{e.source}" -> "{e.target}" [label="{lab}", {style}];')
dot.append('subgraph cluster_legend { label="Legend"; fontsize=10; style=dashed; '
           'l1 [label="Part A: pipeline", fillcolor="#dbeafe"]; l2 [label="Part B: interactive", fillcolor="#dcfce7"]; '
           'l3 [label="Part C: multi-round / decisions", fillcolor="#fef3c7"]; l4 [label="human-in-the-loop interrupt()", fillcolor="#fde2e2", shape=box3d]; l1->l2->l3->l4 [style=invis]; }')
dot.append("}")
open("docs/state_machine.dot", "w").write("\n".join(dot))
for fmt in ("png", "svg"):
    subprocess.run(["dot", f"-T{fmt}", "-Gdpi=130", "docs/state_machine.dot", "-o", f"docs/state_machine.{fmt}"], check=True)
print("wrote docs/state_machine.{png,svg,mmd,dot}")
