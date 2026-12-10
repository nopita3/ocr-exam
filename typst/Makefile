REPO_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
FONT_DIR  := $(REPO_ROOT)/typst/fonts
TYPST     := typst

.PHONY: help sample calibration fonts clean

help:
	@echo "Targets:"
	@echo "  make sample       Compile typst/examples/sample-handout.typ -> PDF"
	@echo "  make calibration  Compile typst/examples/font-calibration.typ -> PDF"
	@echo "  make fonts        Verify TH Sarabun New & Latin Modern fonts"
	@echo "  make clean        Remove generated PDFs in typst/examples/"

sample:
	$(TYPST) compile --root "$(REPO_ROOT)" --font-path "$(FONT_DIR)" \
		"$(REPO_ROOT)/typst/examples/sample-handout.typ" \
		"$(REPO_ROOT)/typst/examples/sample-handout.pdf"

calibration:
	$(TYPST) compile --root "$(REPO_ROOT)" --font-path "$(FONT_DIR)" \
		"$(REPO_ROOT)/typst/examples/font-calibration.typ" \
		"$(REPO_ROOT)/typst/examples/font-calibration.pdf"

fonts:
	$(TYPST) fonts --font-path "$(FONT_DIR)" --variants | grep -A 4 -iE "TH Sarabun New|Latin Modern Roman$$|Latin Modern Math$$"

clean:
	rm -f "$(REPO_ROOT)"/typst/examples/*.pdf "$(REPO_ROOT)"/typst/examples/*.png
