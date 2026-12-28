# Hardening the Glyph against the sg13cmos5l7t library

The ttihp27a Glyph VGA Clock (ttihp27a-um-pettit-glyph, whose HARDEN.md has the
PDK-cell runs: 22.5k um2 of cells, 91% of the 1x1 tile with Calvin's rows cut,
clean as g10c) hardened against Michael Bell's seven-track library
(https://github.com/MichaelBell/ihp-cmos5l-7t, run 52388787415 of 2026-12-28,
commit dfe7eb1; lib/sg13cmos5l7t). The tile is the same 1x1 (202.08 x 154.98 um,
pins on Metal4 at the top edge, the Metal4 power stripes at pitch 50); the rows
are the library's 2.94 um CoreSite7T instead of the PDK's 3.78 um CoreSite (the
tile's DEF template only supplies the die area and the pins; LibreLane builds the
rows from the site), so the core holds 50 rows instead of 39.

## The setup

`make pdk` builds `pdk/`: a tree of symlinks into the ciel install of the PDK
revision the library was built against (e73adb4, the shuttle's), with
`libs.ref/sg13cmos5l7t` and `libs.tech/librelane/sg13cmos5l7t` unpacked from
the library's tarball (the layout of its own `scripts/stage-pdk.py`). The flow is
the ttihp27a repository's Makefile with `--manual-pdk --pdk-root pdk --scl
sg13cmos5l7t`; `src/config.json` is the ttihp27a one with the clock buffers
renamed, the library README's five settings (`VDD_NETS`, `GND_NETS`,
`KLAYOUT_CONFLICT_RESOLUTION` OverwriteCell, `MAGIC_EXT_USE_GDS`,
`MAGIC_DRC_USE_GDS`) and, for the first runs, no chip art. The library's SCL
config sets the delay cell to `delaybuf_1`, the tap cell staggered every 18 um,
`fill_1` as the end cap, Metal2 routing derated 40% for the flops' Metal2 ties,
the 0.44 um Metal1 rails on the row boundaries, and the same timing defaults as
the PDK's (fanout 10, uncertainty 0.25, derate 5%, I/O delay 20%).

## Synthesis

AREA 1, the same RTL: 14,081 um2 and 1678 cells (168 `dfxtp_1`) against the
PDK cells' 22,520 um2 and 1760. The mix: 213 nand2_0, 208 a21oi_0, 205 o21ai_0,
194 nor2_0, 95 nor3_0, 91 inv_1, 89 nand3_0, 86 xnor2_1, 67 nand2b_0.

## t1: the tile's DEF template names the PDK's site

The first run died at `Odb.ApplyDEFTemplate` (step 27, after the floorplan,
taps, PDN and I/O placement had gone through): the DEF parser refuses the
Tiny Tapeout template because its 39 `ROW` statements name `CoreSite`, which the
sg13cmos5l7t LEF does not define (`[ODB-0155] undefined site (CoreSite)
referenced in row`). LibreLane only takes the die area and the pins from the
template, so `tools/def_template_7t.py` (run by `make config`) writes
`src/tt_block_1x1_pgvdd_7t.def`, the same file with 50 rows of `CoreSite7T`
(one row height of margin top and bottom, as the flow's own floorplan), and
points `FP_DEF_TEMPLATE` at it. A project using the library with the shuttle's
template will need this, or the library's LEF could carry a `CoreSite` of the
PDK's size alongside its own (feedback for Michael).
