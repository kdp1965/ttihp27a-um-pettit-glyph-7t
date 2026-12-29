# Glyph VGA Clock against the sg13cmos5l7t library (an experiment)

The [ttihp27a Glyph VGA Clock](https://github.com/kdp1965/ttihp27a-um-pettit-glyph)
hardened against [Michael Bell's seven-track standard cell library for IHP
sg13cmos5l](https://github.com/MichaelBell/ihp-cmos5l-7t) instead of the PDK's
cells, to see whether a real tile closes on it and to give the library feedback.
It does: 61% of the tile in the 7T cells against 91% in the PDK's, clean
through signoff, the shuttle precheck and the gate-level bench (HARDEN.md).
The library is in `lib/` as its Build SCL workflow published it; `make pdk`
overlays it on the shuttle's PDK and the Makefile's flow runs LibreLane with
`--manual-pdk --scl sg13cmos5l7t`. The `gds` workflow hardens on GitHub that way
(the LibreLane shell of `flake.nix`, the PDK from ciel) and runs the shuttle's
precheck, the gate-level bench on the library's Verilog models and the viewer
on the result; the shuttle's own harden action cannot name another cell
library. HARDEN.md is the log, with the findings for the library's author at
its end. Same Verilog, pins and tests as the ttihp27a repository, the top module
renamed `tt_um_pettit_glyph_7t`; nothing here is submitted anywhere.

---

![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/test/badge.svg) ![](../../workflows/fpga/badge.svg)

# Glyph VGA Clock

A clock and calendar for a VGA monitor that tells the time with lit lines on
concentric hexagons, after the Tokyoflash "Glyph" concept watch. Tiny Tapeout
IHP SG13CMOS5L (ttihp27a), one tile (202.08 x 154.98 um).

This is the IHP port of the [gf180mcu Glyph VGA Clock](https://github.com/kdp1965/ttgf26c-um-pettit-glyph)
(ttgf26c): the same Verilog, pins and tests, hardened for a second process. [HARDEN.md](HARDEN.md)
is the log of the local hardens; `local_build/` holds the views of the clean local run g10c (`make harden
TAG=g10c`, then `make promote RUN=runs/g10c`), which the `gds` workflow publishes and prechecks. The tile is
91% full: the hold repair at LibreLane's default clock uncertainty did not fit beside the chip art's cut
rows, so `src/config.json` sets it to 0.2 ns (the trade-off is in HARDEN.md). The chip art, Calvin, is in
the upper left here, where the gf180mcu tile would not route with him.

![1:20 in hard, medium and easy mode](docs/modes.png)

Example showing the time 1:20 in Hard, Medium and Easy modes.  

![](https://blog.tokyoflash.com/wp-content/uploads/2014/04/hours-mins_opt.gif)

- [How to read it, the pins, how it works](docs/info.md)
- `src/project.v` (VGA timing, inputs), `src/glyph_clock.v` (time and calendar), `src/glyph_face.v` (the pixel renderer)
- `make units` runs the unit benches (the calendar against a model; the renderer writes frames to `test/unit/out/*.ppm`),
  `make test` the chip bench with Verilator, `make harden` the local LibreLane flow (see the [Makefile](Makefile))

## What is Tiny Tapeout?

Tiny Tapeout is an educational project that aims to make it easier and cheaper than ever to get your digital and analog designs manufactured on a real chip.

To learn more and get started, visit https://tinytapeout.com.

## Set up your Verilog project

1. Add your Verilog files to the `src` folder.
2. Edit the [info.yaml](info.yaml) and update information about your project, paying special attention to the `source_files` and `top_module` properties. If you are upgrading an existing Tiny Tapeout project, check out our [online info.yaml migration tool](https://tinytapeout.github.io/tt-yaml-upgrade-tool/).
3. Edit [docs/info.md](docs/info.md) and add a description of your project.
4. Adapt the testbench to your design. See [test/README.md](test/README.md) for more information.

The GitHub action will automatically build the ASIC files using [LibreLane](https://www.zerotoasiccourse.com/terminology/librelane/).

## Enable GitHub actions to build the results page

- [Enabling GitHub Pages](https://tinytapeout.com/faq/#my-github-action-is-failing-on-the-pages-part)

## Resources

- [FAQ](https://tinytapeout.com/faq/)
- [Digital design lessons](https://tinytapeout.com/digital_design/)
- [Learn how semiconductors work](https://tinytapeout.com/siliwiz/)
- [Join the community](https://tinytapeout.com/discord)
- [Build your design locally](https://www.tinytapeout.com/guides/local-hardening/)

## What next?

- [Submit your design to the next shuttle](https://app.tinytapeout.com/).
- Edit [this README](README.md) and explain your design, how it works, and how to test it.
- Share your project on your social network of choice:
  - LinkedIn [#tinytapeout](https://www.linkedin.com/search/results/content/?keywords=%23tinytapeout) [@TinyTapeout](https://www.linkedin.com/company/100708654/)
  - Mastodon [#tinytapeout](https://chaos.social/tags/tinytapeout) [@matthewvenn](https://chaos.social/@matthewvenn)
  - X (formerly Twitter) [#tinytapeout](https://twitter.com/hashtag/tinytapeout) [@tinytapeout](https://twitter.com/tinytapeout)
  - Bluesky [@tinytapeout.com](https://bsky.app/profile/tinytapeout.com)
