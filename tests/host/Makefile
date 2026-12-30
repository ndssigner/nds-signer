# Host-side tests (run on the development machine or CI).
#   make -C tests/host            C unit tests (qr_type)
#   make -C tests/host re-compat  MicroPython `re` compat vs CPython (Docker)
#   make -C tests/host seedsigner SeedSigner/embit on MicroPython vs CPython refs,
#                                 incl. the full Scan -> review -> sign UI flow
#   make -C tests/host crawl      menu crawler: every reachable menu option, with
#                                 each kind of QR code in the fake camera
#   make -C tests/host quirc      quirc as built for the ROM (fixed-point grid)
#                                 vs unmodified quirc on synthetic camera frames
CC     ?= cc
# CPython with embit==0.8.0 and urtypes (tests/requirements.txt) for references
PYTHON ?= python3
CFLAGS := -std=gnu99 -Wall -Wextra -Werror -g -fsanitize=address,undefined \
          -I../../arm9/include

TOPDIR := $(abspath ../..)
DOCKER_MPY = docker run --rm -v "$(TOPDIR)":/source -w /source/tests/host \
             -e MICROPYPATH=/source/mpy/frozen/compat:/source/tests/host \
             nds-signer-builder /source/build/mpy-unix/micropython

# Same module search path as the frozen ROM contents (see mpy/manifest.py)
MPY_LIB = /source/third_party/micropython/lib/micropython-lib/python-stdlib
MPY_ROM_PATH = /source/third_party/ur-tones/reference/python:/source/tests/host/sim:/source/mpy/frozen/compat:/source/mpy/frozen/hwstubs:/source/mpy/frozen:/source/build/frozen_py:/source/third_party/embit/src:/source/third_party/urtypes/src:$(MPY_LIB)/logging:$(MPY_LIB)/base64:$(MPY_LIB)/zlib:$(MPY_LIB)/datetime:/source/tests/vectors:/source/tests/host
DOCKER_MPY_ROM = docker run --rm -v "$(TOPDIR)":/source -w /source/tests/host \
             -e MICROPYPATH=$(MPY_ROM_PATH) nds-signer-builder /source/build/mpy-unix/micropython

.PHONY: all clean re-compat seedsigner qrdecode unicode frozen quirc crawl
all: test_qr_type test_mic_health test_aptina
	./test_qr_type
	./test_mic_health
	./test_aptina

test_qr_type: test_qr_type.c ../../arm9/src/qr_type.c ../../arm9/include/qr_type.h
	$(CC) $(CFLAGS) -o $@ test_qr_type.c ../../arm9/src/qr_type.c

test_mic_health: test_mic_health.c ../../arm9/src/mic_health.c ../../arm9/include/mic_health.h
	$(CC) $(CFLAGS) -o $@ test_mic_health.c ../../arm9/src/mic_health.c -lm

test_aptina: test_aptina.c ../../arm7/src/aptina.c ../../arm7/include/aptina.h $(wildcard stubs_aptina/*.h)
	$(CC) $(CFLAGS) -Istubs_aptina -I../../arm7/include -I../../shared/include -o $@ test_aptina.c ../../arm7/src/aptina.c

# quirc: the ROM's build (QUIRC_FIXED_POINT_GRID, QUIRC_LAZY_JIGGLE) must
# decode every frame the unmodified quirc decodes, on seeded synthetic frames
QUIRC_SRC = $(wildcard ../../lib/quirc/*.c)
QUIRC_IMAGES ?= 600
# same quirc configuration as arm9/Makefile (upstream quirc casts NaN to int
# on some degenerate grids: float-cast-overflow is not checked)
QUIRC_CFLAGS := -std=gnu99 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all \
                -fno-sanitize=float-cast-overflow \
                -DQUIRC_FLOAT_TYPE=float -DQUIRC_USE_TGMATH -I../../lib/quirc -lm
$(TOPDIR)/build/quirc_scan_upstream: quirc_scan.c $(QUIRC_SRC) ../../lib/quirc/*.h
	$(CC) $(QUIRC_CFLAGS) -o $@ quirc_scan.c $(QUIRC_SRC)
$(TOPDIR)/build/quirc_scan_rom: quirc_scan.c $(QUIRC_SRC) ../../lib/quirc/*.h
	$(CC) $(QUIRC_CFLAGS) -DQUIRC_FIXED_POINT_GRID -DQUIRC_LAZY_JIGGLE -o $@ quirc_scan.c $(QUIRC_SRC)
quirc: $(TOPDIR)/build/quirc_scan_upstream $(TOPDIR)/build/quirc_scan_rom
	@rm -rf $(TOPDIR)/build/quirc_images
	@PYTHONPATH=$(TOPDIR)/third_party/seedsigner/src:$(TOPDIR)/third_party/urtypes/src \
		$(PYTHON) quirc_images.py ../vectors $(TOPDIR)/build/quirc_images $(QUIRC_IMAGES)
	@$(TOPDIR)/build/quirc_scan_upstream $(TOPDIR)/build/quirc_images/*.pgm > $(TOPDIR)/build/quirc.upstream.txt
	@$(TOPDIR)/build/quirc_scan_rom $(TOPDIR)/build/quirc_images/*.pgm > $(TOPDIR)/build/quirc.rom.txt
	@$(PYTHON) quirc_compare.py $(TOPDIR)/build/quirc_images $(TOPDIR)/build/quirc.upstream.txt \
		$(TOPDIR)/build/quirc.rom.txt

# Menu crawler (menu_crawl.py): errors, generic stand-in screens and views
# reached, for each scan payload. Report in build/crawl.txt.
CRAWL_PAYLOADS ?= none psbt_base64_singlesig.txt own_address signmessage settingsqr \
                  seedqr_12words.txt plain_text.txt address_testnet.txt
crawl: frozen
	@for p in $(CRAWL_PAYLOADS); do \
		$(DOCKER_MPY_ROM) -X heapsize=32M menu_crawl.py $$p 2>/dev/null \
			| grep -E "^(crawl|ERROR|GENERIC|   )" || echo "FAIL crawl $$p: no report (hang?)"; \
	done | tee $(TOPDIR)/build/crawl.txt

# Requires the MicroPython unix port: make -C ../.. mpy-unix
re-compat:
	@for t in re_compat_run re_compat_fuzz; do \
		python3 $$t.py > $(TOPDIR)/build/$$t.cpython.txt; \
		$(DOCKER_MPY) $$t.py > $(TOPDIR)/build/$$t.mpy.txt; \
		diff -q $(TOPDIR)/build/$$t.cpython.txt $(TOPDIR)/build/$$t.mpy.txt >/dev/null \
			&& echo "ok   $$t ($$(wc -l < $(TOPDIR)/build/$$t.cpython.txt | tr -d ' ') lines identical)" \
			|| { echo "FAIL $$t"; diff $(TOPDIR)/build/$$t.cpython.txt $(TOPDIR)/build/$$t.mpy.txt | head -20; exit 1; }; \
	done

# Requires `make mpy-unix` and a ROM build (for build/frozen_py) in Docker
# (re)generates build/frozen_py: transformed upstream modules, overlay, vectors
frozen:
	@docker run --rm -v "$(TOPDIR)":/source nds-signer-builder \
		make -s -C mpy TOPDIR=/source /source/build/frozen_py/.stamp

# transactions from a malicious coordinator (tests/vectors/attacks)
ATTACK_FLOWS = $(addprefix attack_,legacy_amount change_path distant_index key_order op_return_burn \
                 forged_descriptor wallet_descriptor foreign_change honest_multisig)

seedsigner: frozen
	@python3 gui_imports_gen.py $(TOPDIR)/third_party/seedsigner/src > $(TOPDIR)/build/gui_imports.json
	@$(DOCKER_MPY_ROM) gui_imports_check.py /source/build/gui_imports.json 2>&1 | grep -v "^WARNING\|^Set LANG"
	$(DOCKER_MPY_ROM) seedsigner_check.py /source/tests/vectors
	@$(DOCKER_MPY_ROM) -X heapsize=16M bytewords_check.py 2>&1 | grep -v "^WARNING\|^Set LANG"
	@# must print its "ok" line (a crash only prints the error)
	@$(DOCKER_MPY_ROM) dev_scan_check.py 2>&1 | grep -E "^(ok|FAIL)|Error" | tee /dev/stderr | grep -q "^ok"
	@test ! -f $(TOPDIR)/build/generated/gfx_fonts.c || \
		python3 gfx_sim_check.py sim $(TOPDIR)/build/generated/gfx_fonts.c
	@PYTHONPATH=$(TOPDIR)/third_party/seedsigner/src:$(TOPDIR)/mpy/frozen/hwstubs $(PYTHON) decode_qr_check.py $(TOPDIR)/tests/vectors \
		> $(TOPDIR)/build/decode_qr.cpython.txt
	@$(DOCKER_MPY_ROM) decode_qr_check.py /source/tests/vectors > $(TOPDIR)/build/decode_qr.mpy.txt
	@diff $(TOPDIR)/build/decode_qr.cpython.txt $(TOPDIR)/build/decode_qr.mpy.txt \
		&& echo "ok   DecodeQR ($$(wc -l < $(TOPDIR)/build/decode_qr.cpython.txt | tr -d ' ') payloads identical)"
	@rm -rf $(TOPDIR)/build/glyph_snaps && mkdir -p $(TOPDIR)/build/glyph_snaps
	@# every flow must print ok lines and no FAIL (a crash prints neither)
	@fail=; for mode in preloaded typed seedqr passphrase settings xpub address address_foreign backup transcribe transcribe_compact explorer dice final_word sound language scan_intro tones tones_seed tones_export camera_seed scribble_mic battery donate $(ATTACK_FLOWS); do \
		out=$$($(DOCKER_MPY_ROM) -X heapsize=6M flow_check.py /source/tests/vectors $$mode \
			--gallery=/source/build/glyph_snaps 2>/dev/null | grep -E "^(ok|FAIL)"); \
		echo "$$out"; \
		if ! echo "$$out" | grep -q "^ok" || echo "$$out" | grep -q "^FAIL"; then \
			echo "FAIL flow $$mode"; fail=1; fi; \
	done; test -z "$$fail"
	@test ! -f $(TOPDIR)/build/generated/gfx_fonts.c || \
		python3 glyph_check.py $(TOPDIR)/build/glyph_snaps $(TOPDIR)/build/generated/gfx_fonts.c

# Native unicodedata (utf8proc) vs CPython 3.11 + Japanese BIP-39 vectors
unicode: frozen
	@docker run --rm -v "$(TOPDIR)":/source -w /source/tests/host nds-signer-builder \
		python3 unicode_gen.py > $(TOPDIR)/build/unicode_cases.json
	@$(DOCKER_MPY_ROM) -X heapsize=1024M unicode_check.py /source/build/unicode_cases.json \
		/source/tests/vectors/bip39_japanese.json

# Host QR decoder (same quirc as the ROM) for emulator screenshots:
#   tools/png_to_pgm.py shot.png | ../../build/qrdecode
qrdecode: ../../build/qrdecode
../../build/qrdecode: qrdecode.c
	$(CC) -O2 -I../../lib/quirc -o $@ qrdecode.c ../../lib/quirc/*.c -lm

clean:
	rm -rf test_qr_type test_qr_type.dSYM test_mic_health test_mic_health.dSYM test_aptina test_aptina.dSYM
