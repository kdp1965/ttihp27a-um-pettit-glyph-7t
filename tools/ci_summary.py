"""The numbers of a run as a Markdown table, and whether its netlist is local_build's.
    python3 tools/ci_summary.py runs/<TAG>
"""
import filecmp
import json
import os
import sys

run = sys.argv[1]
p = os.path.join(run, "final/metrics.json")
print(f"## {run}\n")
if not os.path.exists(p):
    print("No final metrics: the flow did not finish (see the log in the artifact).")
    sys.exit(0)
m = json.load(open(p))
rows = [
    ("utilization", f"{100 * m.get('design__instance__utilization', 0):.1f}%"),
    ("standard cell area", f"{m.get('design__instance__area__stdcell', 0):,.0f} um2"),
    ("route DRC / Magic DRC / LVS / antenna", " / ".join(str(m.get(k)) for k in (
        "route__drc_errors", "magic__drc_error__count", "design__lvs_error__count", "antenna__violating__nets"))),
    ("slew / cap / fanout violations", " / ".join(str(m.get(k)) for k in (
        "design__max_slew_violation__count", "design__max_cap_violation__count", "design__max_fanout_violation__count"))),
    ("hold slack (fast / typ / slow)", " / ".join(f"{m.get(f'timing__hold__ws__corner:{c}', 0):+.3f}" for c in (
        "nom_fast_1p32V_m40C", "nom_typ_1p20V_25C", "nom_slow_1p08V_125C")) + " ns"),
    ("setup slack, slow corner", f"{m.get('timing__setup__ws__corner:nom_slow_1p08V_125C', 0):+.2f} ns"),
    ("hold buffers", str(m.get("design__instance__count__hold_buffer"))),
    ("router iterations", " ".join(str(m[k]) for k in sorted(
        (k for k in m if k.startswith("route__drc_errors__iter")), key=lambda k: int(k.rsplit(":", 1)[1])))),
    ("wire length", f"{m.get('route__wirelength', 0):,} um"),
]
print("| | |\n|---|---|")
for k, v in rows:
    print(f"| {k} | {v} |")
nl = os.path.join(run, "final/nl/tt_um_pettit_glyph.nl.v")
lb = "local_build/nl/tt_um_pettit_glyph.nl.v"
if os.path.exists(nl) and os.path.exists(lb):
    same = filecmp.cmp(nl, lb, shallow=False)
    print(f"\nThe netlist is {'identical to' if same else 'different from'} local_build's.")
