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
