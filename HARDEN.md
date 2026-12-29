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

The fix for the library, verified here: a second `SITE` in `sg13cmos5l7t.lef`,
the PDK's CoreSite with its size,

    SITE CoreSite
      CLASS CORE ;
      SYMMETRY Y ;
      SIZE 0.48 BY 3.78 ;
    END CoreSite

lets the shuttle's own template load (run `site`, to global placement: the
floorplan still builds its 50 rows of CoreSite7T, the 43 pins come from the
template, placement proceeds). The site is inert otherwise: LibreLane makes
rows from `PLACE_SITE` only.

## t1: CLEAN (2026-12-28)

The plain design with g10's recipe (uncertainty 0.2 ns, the light clock tree,
hold margins 0.05), 2 minutes 14 seconds:

| | t1 (sg13cmos5l7t) | g10c (PDK cells) |
|---|---|---|
| utilization | 57.3% | 91.5% |
| standard cells | 16,531 um2 | 26,480 um2 |
| rows | 50 x 2.94 um | 39 x 3.78 um |
| hold repair | 71 endpoints, 74 delaybuf_1 (813 um2) | 106 / 132 |
| clock tree | 830 um2 | 1,156 um2 |
| router | 1050 908 719 65 3 2 0 | 1412 987 1090 140 29 1 0 |
| wire | 36,113 um | 68,136 um |
| hold (fast / typ / slow) | +0.057 / +0.196 / +0.350 ns | +0.053 |
| setup, slow corner | +28.27 ns | +28.18 ns |
| route DRC, Magic DRC, LVS, antenna, slew, cap, fanout | 0 0 0 0 0 0 0 | 0 0 0 0 0 0 1 |
| power | 0.59 mW | |
| fill | 12,328 um2 | 630 um2 |

The antenna count means little: the library's logic-cell LEFs carry no gate
areas (its README says so), so OpenROAD's check has nothing to add up; the
KLayout antenna deck would be the signoff. The Magic DRC and the LVS ran on the
GDS (`MAGIC_DRC_USE_GDS`, `MAGIC_EXT_USE_GDS`) and are clean.

## t2: Calvin back in, and the row stubs beside him have no taps

t1 plus the chip art as in the ttihp27a repository (Calvin upper left, box
21.9 91.32 57.9 138.72, the rows cut under the box grown by 0.6 um): routes
like t1 (57.2%, 7 iterations, hold +0.059, setup +28.3) but 544 Magic DRC
errors and 29 LVS errors. Every DRC error is a latch-up rule, LU.a "P-diff
distance to N-tap must be < 20 um" and LU.b, and all of them lie in
x 3.5 to 20.5, y 90 to 139: the 18.4 um stubs of the 18 cut rows between the
core's left edge (2.88) and the keep-out (21.3). OpenROAD's `tapcell -distance
18` puts the first tap of a row segment 17 to 35 um from its start (the taps
come out 36 um apart in a row, staggered between rows), so a segment shorter
than that gets none: the 18 stubs hold 1 tap between them and no logic, only
end caps and decap fill, whose MOS capacitors are P-diff in an N-well with no
tap. The LVS errors are the same wells: the extracted `decap_9`, `buf_4`,
`nor3_0`, `tiehi` and `o21ai_0` have two nets more than their schematics
(floating well and substrate). The PDK's own cells have their taps inside and
the ttihp27a glyph never saw this; a library with separate tap cells will see
it wherever a floorplan leaves a row segment shorter than the tap distance
(chip art, macro halos, a notched core). Feedback for Michael: either a smaller
`FP_TAPCELL_DIST` in the SCL config, or a note that short row segments need a
tap by hand.

Here: `CHIP_ART_KEEPOUT` (new in librelane_plugin_chip_art.py) takes the cut to
the die's left edge, so there are no stubs (t4).

## t4: Calvin on the 7T tile, CLEAN

t2 with `CHIP_ART_KEEPOUT` 0 90.72 58.5 139.32 (the rows cut from the die's
left edge to 0.6 um right of the picture, 18 rows shortened, no stubs) and the
routing obstructions over the same rectangle: 57.1% utilization, the router
1245 868 817 11 0 (5 iterations, 3 minutes), route DRC, Magic DRC (from the
GDS, Calvin included), LVS, antenna, slew, cap and fanout all 0, hold +0.058 /
+0.192 / +0.366 ns (fast / typ / slow), setup +28.2 ns at the slow corner,
wire 38,196 um. This is now `src/config.json`: `make harden TAG=t4c` from it
reproduces t4 exactly (the same metrics, byte-identical netlists).

## fmax (t3, and g12 in the PDK's cells)

Michael asked. In t1 the worst register-to-register path needs 9.45 ns at the
slow corner (1.08 V, 125 C): 24 stages of `a21oi_0` / `o21ai_0` at about
0.35 ns each after a `dfxtp_1` clock-to-Q of 0.64 ns into 14 loads, in the
calendar's compare chain; the paths the metrics call worst are I/O paths under
the 20% I/O delay constraint. t3, the same design at `CLOCK_PERIOD` 9: the
resizer saw no setup violation at its typical corner and changed nothing, the
signoff closes at typical (+2.78 ns) and fast (+3.79) and misses the slow corner
by 0.45 ns on that path. So about 106 MHz at the slow corner, 160 MHz typical,
190 MHz fast, for a design synthesized for area in a library with no larger
a21oi or o21ai to upsize into. The same logic in the PDK's cells (g10c) needs
8.24 ns at the slow corner: the 7T library is about 15% slower on it at 62% of
the area. g12, that design at `CLOCK_PERIOD` 9 in the PDK's cells, closes at
every corner (slow +0.65 ns, worst register path 8.35 ns; clean, 91.5%): about
120 MHz at the slow corner against the 7T library's 106.

## t1's checks

The shuttle's precheck PASSED on t1's GDS (`make precheck RUN=runs/t1`: it
checks the layers, the boundary, the pins and the power pins and runs the
Magic and KLayout DRC; nothing in it depends on the cell library). The
gate-level bench on t1's netlist with the library's own Verilog models
(`sg13cmos5l7t.v`, icarus) passes both tests, 740 s: the models work as
compiled beside the flow's `.nl.v`, their VDD / VSS / BP / BN ports left open.

## t4c, PROMOTED (2026-12-28)

The precheck PASSED on t4c's GDS and the gate-level bench passes both tests on
the library's Verilog models (700 s). `make promote RUN=runs/t4c`: local_build/
is t4c, the Glyph with Calvin in Michael Bell's sg13cmos5l7t library, 57.1% of
the 1x1 tile. Local only; nothing is submitted.

## On GitHub (2026-12-29)

The gds workflow hardens on the runner: LibreLane 3.1.0rc1 from `flake.nix`
(Michael's flake and lock, so the FOSSi cache serves the closure), the PDK from
ciel, `make pdk`, `make harden TAG=ci` in `nix develop`, then the result through
custom_gds to the shuttle's precheck, the gate-level job on the library's
Verilog models (the PDK's would not know the cells) and the viewer; the run is
the harden-ci artifact and the step summary has the numbers. The first run of
the flow on a runner (as a separate harden workflow, since folded in) took
4.5 minutes for the harden and passed the precheck. The shuttle's own harden
action cannot name another cell library, hence the custom route. With the
runner hardening, local_build/ and `make promote` are gone (the local runs t1
to t4c above remain the record); the top module is `tt_um_pettit_glyph_7t`, so
it cannot be confused with the submitted glyph.

## The runner's draw, and the local reproduction (2026-12-29)

The first run of the folded gds workflow (377ec52) hardened in 5 min 23 s on
the runner and passed the precheck, the gate-level job and the viewer, but its
draw differs from t4c: 56.7% against 57.1%, a different netlist, and 19
max-slew violations at the slow corner that t4c did not have. t5, the renamed
module hardened here, reproduces t4c to the byte (netlist identical, every
metric the same): the difference is the machine (x86_64 Linux against arm64
macOS builds of Yosys and OpenROAD), not the rename. The flow is deterministic
per machine, and the runner is another draw.

## t6: the row stubs beside Calvin back, with taps every 8 um

Ken, on the social preview: the empty strip left of Calvin should not be there
(t4 had cut the rows to the die edge to escape the untapped stubs of t2). t6
puts CHIP_ART_KEEPOUT back to the art's box grown by 0.6 um (21.3 to 58.5) and
sets FP_TAPCELL_DIST 8 instead of the library's 18: the tap pitch within a row
halves to 16 um, so the 18.4 um stubs get their tap (with 18 the first tap of
an even row would sit at x 21.36, 0.06 um past the stub's end). Magic DRC 0,
LVS 0, antenna 0, route DRC 0 with cells in the stubs; 60.7% (the taps and the
stub cells); router 1168 702 639 21 0. But 17 max-slew violations at the slow
corner: one flop (dfxtp_1) driving 16 loads at 0.8205 ns against the library's
0.8, repaired at the typical corner to the default 20% margin, which the slow
corner's slews, a third or more higher in these cells, overrun. The same kind
of violation as the runner's 19 (and the 7T MicroCPU's 22, two instruction
nets of fanout 11 on `_0` drives at 0.85-0.88): LibreLane's resizer sees only
PNR_CORNERS, which defaults to the typical corner.

Also fixed on the way: the plugin's CHIP_ART_KEEPOUT check compared 21.3 with
21.299999999999997 (21.9 - 0.6 in binary) and refused the box; it rounds now.

## t7: DESIGN_REPAIR_MAX_SLEW_PCT 35, CLEAN

| | t4c | t7 |
|---|---|---|
| utilization | 57.1% | 61.2% |
| standard cell area | 16,479 um2 | 17,654 um2 |
| router iterations | 1245 868 817 11 0 | 1107 938 829 64 1 1 0 |
| route DRC / Magic DRC / LVS / antenna | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| slew / cap / fanout | 0 / 0 / 0 | 0 / 0 / 0 |
| hold slack fast / typ / slow | +0.058 / +0.192 / +0.366 | +0.056 / +0.186 / +0.352 |
| setup slack, slow corner | +28.22 ns | +27.91 ns |
| hold buffers | 74 | 77 |
| wire length | 38,196 um | 41,331 um |

The 35% margin at the typical corner keeps the slow corner under the limit
(0.8 x 0.65 = 0.52 ns targeted at typ, where the ratio seen was about 1.35).
src/config.json is t7's recipe. The shuttle precheck PASSED on t7
(precheck-t7.log) and the gate-level bench on the library's models passes 2/2
(gl-t7.log). docs/social_preview.png is rendered on t7's layout
(tools/social_preview.py, tools/layout_png.py), with the stubs full of cells.
The gds workflow's artifact now carries the signoff STA reports too
(`*-openroad-stapostpnr/*/*.rpt`), so a runner's slew violation can be read
pin by pin next time.

The runner's draw of t7's recipe (dd3ce1e, run 52431996088, all four jobs
green): 60.5%, 17,458 um2, router 1259 1044 900 80 0, every signoff count 0
and the slow corner's slew count 0 where its previous draw had 19; hold
+0.058 / +0.189 / +0.355, setup +28.05 ns, wire 41,847 um. The margin holds
on the other machine's draw too.

## LibreLane 3.1.0 (2026-12-29)

Ken noticed 3.1.0 is released (2026-12-23; 3.1.1 on the 24th fixes
non-default-rule issues) and the shuttle's own action now defaults to 3.1.0.
The FOSSi cache serves 3.1.0's OpenROAD 26.4.post5, Yosys 0.72, KLayout
0.30.14, Magic 8.3.706 and Netgen 1.5.336 for x86_64-linux, so a flake bump
costs the runner a download, not a build. Between rc1 and 3.1.0: the antenna
repair overhaul (#1085), DRT_SEED, PDK hashes, a Verilator lint fix, the ECO
cell-replacement step. The local shell is still the rc1 checkout (with two
local patches, a GRT_EXTRA_ARGS hook in grt.tcl and `report_power -scene` in
corner.tcl for PNR_CORNERS > 1, neither used by these recipes); a 3.1.0 shell
here means building the tools unless the FOSSi cache is added to
/etc/nix/nix.conf as a trusted substituter. Not changed yet: Ken's call.

## What to tell Michael

1. Add the PDK's `CoreSite` (0.48 x 3.78, CLASS CORE, SYMMETRY Y) to
   `sg13cmos5l7t.lef` next to `CoreSite7T`: Tiny Tapeout's DEF templates name it
   in their ROW statements and the DEF parser refuses them without it. Verified
   here with the shuttle's own template.
2. Row segments shorter than about 35 um get no tap from `tapcell -distance 18`
   (the first tap sits 17 to 35 um into a segment), and decap fill in them then
   fails the latch-up rules and floats in LVS. Chip art, macro halos and notched
   cores make such segments; the PDK's cells carry their own taps and never
   show it. A smaller `FP_TAPCELL_DIST`, or a README note.
3. The OpenROAD antenna check is blind on his cells (no gate areas in the
   LEFs); the README says so, worth repeating in the SCL config as a comment.
4. The resizer repairs slews at the typical corner only (PNR_CORNERS defaults
   to DEFAULT_CORNER), and his cells' slews grow by a third or more to the
   slow corner: with LibreLane's default 20% margin, nets of fanout 11 to 16
   on `_0` drives or a flop's Q end at 0.82 to 0.88 ns there against his 0.8
   limit (three designs, three draws). `DESIGN_REPAIR_MAX_SLEW_PCT 35` in the
   SCL config would spare every user the discovery.
5. The flops' liberty tables (found while sizing the ring oscillator tile's divider,
   ttihp27a-um-pettit-ringosc-7t HARDEN.md): dfrtp_1's setup tables are not
   monotonic and end in repeated window bounds (0.656667 / 1.323333 / 2.323333),
   the slow corner's fall setup runs from 1.53 ns at clean edges to 0.037 at the
   slowest data edge, `min_pulse_width` is 2.334 ns on both phases (214 MHz,
   taken literally), hold sits on a 0.01 ns floor where the PDK's flop is
   negative (a 0.1 ns pessimism behind the 73 to 78 hold buffers here), and
   clock-to-Q grows 0.74 ns for a 0.24 ns clock slew, a slope of three. The
   delay tables start at 20 fF against 4.5 fF input pins, so fanout-1 delays are
   extrapolated. The setup/hold/min-pulse-width search windows look like the
   place to start.
6. Results on a real tile: the Glyph VGA Clock (1678 cells, 168 flops) at 62%
   of the PDK cells' area, 61% of a 1x1 instead of 91% (57% before the taps
   and the stub cells of t6, and the slew margin of t7), clean through
   LibreLane's signoff, the shuttle precheck and a gate-level bench on his
   Verilog models; the worst register path 9.4 ns at the slow corner against
   8.2 ns in the PDK's cells (about 107 against 121 MHz; 162 / 188 typical,
   191 / 279 fast), on a design synthesized for area with no larger a21oi /
   o21ai to upsize into.
