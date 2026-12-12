# Copr SCM "make srpm" entry point.  Copr runs:
#   make -f .copr/Makefile srpm outdir="..." spec="..."
# in the repository root (or the configured Subdirectory).
spec ?=
outdir ?= .
.PHONY: srpm
srpm:
	./copr-srpm.sh "$(spec)" "$(outdir)"
