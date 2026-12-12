#!/usr/bin/env bash
#
# Copr SCM "make srpm" helper.
#
# Copr clones this repository, runs this script through .copr/Makefile, and
# expects the resulting .src.rpm in $outdir.  The script installs the tools it
# needs into the mock chroot (Copr allows network access and root here), then
# asks build-srpm.sh to resolve the current upstream master and build exactly
# one SRPM for the requested spec.
#
# Usage: copr-srpm.sh <spec-path> <outdir>
#
set -euo pipefail

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)

spec=${1:-}
outdir=${2:-.}

[[ -n $spec ]] || { echo '错误: 需要 spec 参数' >&2; exit 1; }
[[ -r $spec ]] || { echo "错误: 找不到 spec: $spec" >&2; exit 1; }

pkg=$(basename "$spec" .spec)
case $pkg in
	libass|libplacebo|ffmpeg|mpv) ;;
	*) echo "错误: 未知软件包 $pkg" >&2; exit 1 ;;
esac

# The SRPM phase runs in a mock chroot of the builder host's Fedora.  Install
# what build-srpm.sh needs; this is explicitly allowed by Copr's make_srpm.
dnf -y install --setopt=install_weak_deps=False \
	git curl rpm-build redhat-rpm-config tar gzip

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

BUILD_TOPDIR=$tmp "$here/build-srpm.sh" "$pkg"

mkdir -p "$outdir"
cp "$tmp"/SRPMS/"$pkg"-*.src.rpm "$outdir"/
