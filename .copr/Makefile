# Copr SCM "make srpm" entry point.  Copr runs:
#   make -f .copr/Makefile srpm outdir="..." spec="..."
# from the configured Subdirectory (normally the repository root).
#
# Resolve paths relative to this Makefile instead of the current directory,
# and invoke the helper through bash so it works even if the checkout loses
# the executable bit.
repo_root := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
spec ?=
outdir ?= .
.PHONY: srpm
srpm:
	bash "$(repo_root)/copr-srpm.sh" "$(spec)" "$(outdir)"
