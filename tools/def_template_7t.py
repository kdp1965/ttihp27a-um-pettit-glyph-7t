"""The tile's DEF template for the seven-track rows.

Tiny Tapeout's template (tt/tech/ihp-sg13cmos5l/def/tt_block_<tiles>_pgvdd.def)
supplies the die area and the pins, and LibreLane builds the rows itself from
PLACE_SITE, but the template's own ROW statements name the PDK's CoreSite, which
is not in the sg13cmos5l7t LEF, and the DEF parser refuses the file. This writes
a copy with the rows rebuilt on CoreSite7T (0.48 x 2.94 um, the same margins:
one row height top and bottom, six sites left and right) and points
src/config_merged.json's FP_DEF_TEMPLATE at it.

    tools/def_template_7t.py [--template DEF] [--out src/tt_block_1x1_pgvdd_7t.def] [--config src/config_merged.json]
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "CoreSite7T"
SITE_W, SITE_H = 480, 2940  # DEF units (nm)


def rebuild_rows(def_text):
    die = re.search(r"^DIEAREA \( (\d+) (\d+) \) \( (\d+) (\d+) \) ;", def_text, re.M)
    x0, y0, x1, y1 = map(int, die.groups())
    old = re.findall(r"^ROW (\S+) (\S+) (\d+) (\d+) (\S+) DO (\d+) BY 1 STEP (\d+) 0 ;\s*$", def_text, re.M)
    if not old:
        raise SystemExit("no ROW statements in the template")
    # the template's horizontal extent and its margins
    row_x = int(old[0][2])
    sites = int(old[0][5])
    step = int(old[0][6])
    assert step == SITE_W, f"site width {step} in the template, {SITE_W} expected"
    y = y0 + SITE_H
    rows = []
    n = 0
    while y + SITE_H <= y1 - SITE_H:
        orient = "N" if n % 2 == 0 else "FS"
        rows.append(f"ROW ROW_{n} {SITE} {row_x} {y} {orient} DO {sites} BY 1 STEP {SITE_W} 0 ;")
        y += SITE_H
        n += 1
    text = re.sub(r"^ROW .*\n", "", def_text, flags=re.M)
    # put the new rows where the old ones were: before the first TRACKS line
    text = re.sub(r"^(TRACKS )", "\n".join(rows) + "\n\\1", text, count=1, flags=re.M)
    return text, n, sites


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template", type=Path, default=ROOT / "tt/tech/ihp-sg13cmos5l/def/tt_block_1x1_pgvdd.def")
    ap.add_argument("--out", type=Path, default=ROOT / "src/tt_block_1x1_pgvdd_7t.def")
    ap.add_argument("--config", type=Path, default=ROOT / "src/config_merged.json")
    a = ap.parse_args()
    text, n, sites = rebuild_rows(a.template.read_text())
    a.out.write_text(text)
    if a.config.is_file():
        cfg = json.loads(a.config.read_text())
        cfg["FP_DEF_TEMPLATE"] = f"dir::{a.out.name}"
        a.config.write_text(json.dumps(cfg, indent=2) + "\n")
    print(f"{a.out}: {n} rows of {sites} {SITE} sites; FP_DEF_TEMPLATE set in {a.config.name}")


if __name__ == "__main__":
    main()
