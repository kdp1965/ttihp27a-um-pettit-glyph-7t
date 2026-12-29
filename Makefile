# Local flow for the Glyph tile on the IHP sg13cmos5l shuttle, hardened against
# Michael Bell's sg13cmos5l7t seven-track library (lib/) instead of the PDK's
# cells: the Tiny Tapeout GDS action's flow, run here with a manual PDK.
#
# Tools: the LibreLane 3 nix shell (NIX_SHELL), the Tiny Tapeout support tools
# in tt/ (a git-ignored checkout or symlink of the ttihp27a branch) with their
# venv (.venv-tt, git-ignored), and PDK_ROOT, where ciel has installed the PDK
# version the shuttle pins (the ttihp27a-um-pettit-glyph flow fetches it).
#     git clone -b ttihp27a https://github.com/TinyTapeout/tt-support-tools tt
#     make venv
#     make pdk                      # pdk/: the ciel PDK by symlinks + the 7T library from lib/
# .github/workflows/harden.yaml runs the same targets on GitHub in the flake's
# shell (flake.nix: LibreLane 3.1.0rc1 from the FOSSi cache); `nix develop`
# gives that shell locally too, without NIX_SHELL.
#     make harden [TAG=name]        # runs/<TAG>/, log in harden-<TAG>.log
#     make synth  [TAG=name]        # synthesis only: area and cell counts
#     make art                      # macros/CALVIN/ from art/Calvin.png (the chip art)
#     make units                    # the unit benches (test/unit)
#     make screenshots              # docs/screenshots/*.png from the frames `make units` rendered
#     make test                     # the chip bench at RTL, whole, with Verilator
#     make gl RUN=runs/<TAG>        # the chip bench on the hardened netlist
#     make precheck RUN=runs/<TAG>  # the shuttle's precheck on a run's GDS (log in precheck-<TAG>.log)
#     make promote RUN=runs/<TAG>   # local_build/ (what GitHub publishes) from a run
NIX_SHELL ?= $(HOME)/projects/tiny_tapeout/librelane-3.1.0rc1/shell.nix
export PDK_ROOT ?= $(HOME)/projects/fossi
PDK       ?= ihp-sg13cmos5l
SCL       ?= sg13cmos5l7t
OVERLAY    = $(CURDIR)/pdk
# ciel keeps the PDK under $(PDK_ROOT)/ciel/... (and links $(PDK_ROOT)/ihp-sg13cmos5l to it); the precheck wants a
# directory holding ihp-sg13cmos5l
TT_PDK_ROOT = $(or $(shell ls -d $(PDK_ROOT)/ciel/ihp-sg13/versions/*/ 2>/dev/null | head -1),$(PDK_ROOT))
PYTHON    ?= python3.12
COCOTB    ?= $(HOME)/venvs/cocotb/bin
TAG       ?= wokwi
RUN       ?= runs/$(TAG)
TO        ?=
ifeq ($(IN_NIX_SHELL),)
RUN_SH = nix-shell $(NIX_SHELL) --run
else
RUN_SH = sh -c
endif
# tt_tool.py uses gitpython, which must find a native git (the nix one), and
# shells out to yowasp-yosys from its venv.
TT_PY = export GIT_PYTHON_GIT_EXECUTABLE=\$$(which git); export PATH=\"\$$PATH:$(CURDIR)/.venv-tt/bin\"; .venv-tt/bin/python
LIBRELANE = python -m librelane --manual-pdk --pdk-root $(OVERLAY) --pdk $(PDK) --scl $(SCL)

.PHONY: art venv pdk config harden synth units screenshots test gl precheck promote gui klayout

pdk:
	$(PYTHON) tools/pdk_overlay.py --pdk-root $(PDK_ROOT)

venv:
	$(PYTHON) -m venv .venv-tt
	.venv-tt/bin/python -m pip install --quiet --upgrade pip
	.venv-tt/bin/python -m pip install --quiet -r tt/requirements.txt

# Calvin (art/Calvin.png, 0.6 um pixels, the same picture on Metal1 to Metal4)
# at his place on the tile, upper left between the first two pairs of power
# stripes with three rows of cells left under the pins, and the keep-out under
# him: macros/CALVIN/.  The box is repeated, grown by 0.6 um, in
# src/config.json's ROUTING_OBSTRUCTIONS.  The tt venv has the generator's
# numpy, PIL and klayout.
art:
	.venv-tt/bin/python tools/chip_art.py --image art/Calvin.png --box 21.9 91.32 57.9 138.72 --extent 11.7 91.32 68.6 139.02 --clearance 0.6 --layers Metal1 Metal2 Metal3 Metal4 --out macros/CALVIN

# info.yaml + src/config.json -> src/user_config.json + src/config_merged.json; then the tile's DEF
# template rebuilt on the seven-track rows (src/tt_block_1x1_pgvdd_7t.def) in place of the PDK-site one
config:
	$(RUN_SH) "$(TT_PY) tt/tt_tool.py --create-user-config --pdk $(PDK)"
	$(PYTHON) tools/def_template_7t.py

# A tag that already has a run is overwritten.
harden: config
	@test -f $(OVERLAY)/$(PDK)/libs.tech/librelane/$(SCL)/config.tcl || $(MAKE) pdk
	mkdir -p runs/$(TAG)
	$(RUN_SH) "$(LIBRELANE) --run-tag $(TAG) --force-run-dir runs/$(TAG) --overwrite $(if $(TO),--to $(TO),) src/config_merged.json" 2>&1 | tee harden-$(TAG).log

synth:
	$(MAKE) harden TAG=synth-$(TAG) TO=Yosys.Synthesis

units:
	mkdir -p test/unit/out
	cd test/unit && iverilog -g2012 -o out/tb_clock ../../src/glyph_clock.v tb_clock.v && vvp out/tb_clock
	cd test/unit && iverilog -g2012 -o out/tb_face ../../src/glyph_face.v tb_face.v && vvp out/tb_face

# The frames tb_face.v rendered, as PNGs: one per frame, at the monitor's
# 640x480, and the two sheets the datasheet uses.
SHOTS = h_0120 m_0120 e_0120 h_0319 h_1200 e_1044 m_0621 m_0854pm e_0232pm e_0705 h_1111 m_date_0723 m_date_0723_nogrid d_1044 d_0705 d_1238 d_0926 d_date_0723 d_date_1231 d_date_0205
P2P = python3 test/unit/ppm2png.py
screenshots:
	mkdir -p docs/screenshots
	for s in $(SHOTS); do $(P2P) docs/screenshots/$$s.png test/unit/out/$$s.ppm; done
	$(P2P) docs/modes.png $(foreach s,h_0120 m_0120 e_0120,test/unit/out/$(s).ppm) --cols 3
	$(P2P) docs/examples.png $(foreach s,h_0319 e_1044 h_1200 m_0621,test/unit/out/$(s).ppm) --cols 2

# test/Makefile finds the sources through $(PWD), so these run from test/
test:
	cd test && PATH=$(COCOTB):$$PATH $(MAKE) -B SIM=verilator SIM_BUILD=sim_build/vl EXTRA_ARGS="-Wno-fatal --timing"

# The gate-level bench on a run's netlist (final/nl, no power pins) with the library's Verilog models, with icarus
gl:
	cp $(RUN)/final/nl/*.nl.v test/gate_level_netlist.v
	cd test && PATH=$(COCOTB):$$PATH PDK_ROOT=$(OVERLAY) PDK=$(PDK) SCL=$(SCL) GATES=yes $(MAKE) -B

# The shuttle's precheck (tt/precheck) on a run's GDS, as the gds workflow runs it
TOP = tt_um_pettit_glyph
PRECHECK_DIR = $(abspath precheck_tmp)
TT_ENV = export PDK_ROOT=$(TT_PDK_ROOT) PDK=$(PDK) PATH=\$$PATH:$(CURDIR)/.venv-tt/bin GIT_PYTHON_GIT_EXECUTABLE=\$$(which git);
precheck:
	@test -f $(RUN)/final/gds/$(TOP).gds || (echo "no final GDS in '$(RUN)'"; exit 1)
	rm -rf $(PRECHECK_DIR) && mkdir -p $(PRECHECK_DIR)/gds $(PRECHECK_DIR)/lef
	cp $(RUN)/final/gds/$(TOP).gds $(PRECHECK_DIR)/gds/ && cp $(RUN)/final/lef/$(TOP).lef $(PRECHECK_DIR)/lef/
	cp $(RUN)/final/pnl/$(TOP).pnl.v $(PRECHECK_DIR)/gds/$(TOP).v && cp info.yaml $(PRECHECK_DIR)/
	cd tt/precheck && $(RUN_SH) "$(TT_ENV) $(CURDIR)/.venv-tt/bin/python precheck.py --gds $(PRECHECK_DIR)/gds/$(TOP).gds --tech $(PDK)" 2>&1 | tee $(CURDIR)/precheck-$(notdir $(RUN)).log

# The views the gds workflow publishes (custom_gds): GDS, LEF, powered netlist.
promote:
	mkdir -p local_build/gds local_build/lef local_build/nl local_build/pnl
	cp $(RUN)/final/gds/$(TOP).gds local_build/gds/
	cp $(RUN)/final/lef/$(TOP).lef local_build/lef/
	cp $(RUN)/final/nl/$(TOP).nl.v local_build/nl/
	cp $(RUN)/final/pnl/$(TOP).pnl.v local_build/pnl/
	cp $(RUN)/final/metrics.json local_build/

gui:
	$(RUN_SH) "openroad -gui -no_init -db $(firstword $(wildcard $(RUN)/final/odb/*.odb))"

klayout:
	$(RUN_SH) "klayout $(firstword $(wildcard $(RUN)/final/gds/*.gds))"
