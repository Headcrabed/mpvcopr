#!/usr/bin/env bash
#
# 从上游 git master 生成 mpv/libass/libplacebo（以及可选 ffmpeg）的快照 SRPM。
#
# 用法:
#   ./build-srpm.sh                       # 构建默认的 libass/libplacebo/mpv
#   ./build-srpm.sh mpv                   # 只构建指定包
#   ./build-srpm.sh ffmpeg                # 可选：单独构建 ffmpeg-git
#   REL=2 ./build-srpm.sh                 # 同一提交强制重建时使用
#   MPV_COMMIT=<sha> ./build-srpm.sh      # 把某个包固定到指定提交
#   RPMBUILD_WITH=nonfree ./build-srpm.sh # 打开 spec 里的 nonfree bcond
#   RPMBUILD_WITHOUT=fusion ./build-srpm.sh
#   BUILD_TOPDIR=/path/to/build ./build-srpm.sh
#
# 产物: build/SRPMS/*.src.rpm
#
set -euo pipefail

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
topdir=${BUILD_TOPDIR:-$here/build}
sourcedir=$topdir/SOURCES
srpmdir=$topdir/SRPMS
commitdate=${COMMITDATE:-$(date -u +%Y%m%d)}
rel=${REL:-1}

bcond_defines=()
for bcond in ${RPMBUILD_WITH:-}; do
	bcond_defines+=(--with "$bcond")
done
for bcond in ${RPMBUILD_WITHOUT:-}; do
	bcond_defines+=(--without "$bcond")
done

packages=("$@")
if ((${#packages[@]} == 0)); then
	# ffmpeg-git 是可选项，默认不参与 mpv 构建；mpv 使用 buildroot
	# 里的 ffmpeg（Fedora ffmpeg-free 或 RPM Fusion ffmpeg）。
	packages=(libass libplacebo mpv)
fi
# 允许写成 mpv-git / ffmpeg-git 这类 RPM 包名。
normalized=()
for pkg in "${packages[@]}"; do
	normalized+=("${pkg%-git}")
done
packages=("${normalized[@]}")

log() { printf '==> %s\n' "$*" >&2; }
die() { printf '错误: %s\n' "$*" >&2; exit 1; }

command -v rpmbuild >/dev/null || die "未找到 rpmbuild（Fedora: sudo dnf install rpm-build）"
command -v curl >/dev/null || die "未找到 curl"
command -v git >/dev/null || die "未找到 git"

mkdir -p "$sourcedir" "$srpmdir"
rm -f "$srpmdir"/*.src.rpm

repo_of() {
	case $1 in
		ffmpeg)     printf 'FFmpeg/FFmpeg\n' ;;
		libass)     printf 'libass/libass\n' ;;
		libplacebo) printf 'haasn/libplacebo\n' ;;
		mpv)        printf 'mpv-player/mpv\n' ;;
		*)          die "未知软件包: $1" ;;
	esac
}

# 从源码树内的版本文件解析出 RPM 可用的基础版本号。
# 解析失败时返回空字符串，调用方会退回 spec 里写死的默认 upver。
detect_version() {
	local pkg=$1 commit=$2 tarball=$3
	local content major count

	case $pkg in
		ffmpeg)
			content=$(tar -xOf "$tarball" "FFmpeg-$commit/RELEASE" 2>/dev/null) || return 0
			printf '%s\n' "${content%.git}"
			;;
		libass)
			tar -xOf "$tarball" "libass-$commit/RELEASEVERSION" 2>/dev/null || return 0
			;;
		mpv)
			content=$(tar -xOf "$tarball" "mpv-$commit/MPV_VERSION" 2>/dev/null) || return 0
			printf '%s\n' "${content%%-*}"
			;;
		libplacebo)
			# meson.build 里版本是 "7.<API 条目数>.0"，API 条目数由
			# { '387': ..., '388': ... }.keys().length() 计算。
			content=$(tar -xOf "$tarball" "libplacebo-$commit/meson.build" 2>/dev/null) || return 0
			major=$(printf '%s\n' "$content" | grep -A1 '# Major version' | tail -n1 | tr -dc '0-9')
			count=$(printf '%s\n' "$content" \
				| sed -n '/# API version/,/\.keys()\.length()/p' \
				| grep -cE "^[[:space:]]*'[0-9]+':" || true)
			if [[ -n $major && ${count:-0} -gt 0 ]]; then
				printf '%s.%s.0\n' "$major" "$count"
			fi
			;;
	esac
}

for pkg in "${packages[@]}"; do
	repo=$(repo_of "$pkg")
	spec=$here/$pkg/$pkg.spec
	[[ -r $spec ]] || die "缺少 spec: $spec"

	# 允许用 <PKG>_COMMIT 固定提交，例如 MPV_COMMIT=deadbeef...
	commit_var="${pkg^^}_COMMIT"
	commit=${!commit_var:-}
	if [[ -n $commit ]]; then
		log "$pkg: 使用 $commit_var=$commit"
	else
		log "$pkg: 查询 $repo 的 master"
		commit=$(git ls-remote "https://github.com/$repo.git" refs/heads/master \
			| awk 'NR == 1 { print $1 }')
	fi
	[[ $commit =~ ^[0-9a-f]{40}$ ]] || die "$pkg: 无法获取有效的 commit（$commit）"

	tarball=$sourcedir/$pkg-$commit.tar.gz
	if [[ ! -s $tarball ]]; then
		log "$pkg: 下载 $commit 的归档"
		curl -fL --retry 3 --connect-timeout 30 \
			-o "$tarball.part" \
			"https://github.com/$repo/archive/$commit/$pkg-$commit.tar.gz"
		mv -f "$tarball.part" "$tarball"
	fi

	upver=$(detect_version "$pkg" "$commit" "$tarball" || true)
	upver=$(printf '%s' "$upver" | tr -d '\n\r\t ' | tr -cd '0-9A-Za-z.^~_+')
	if [[ -z $upver ]]; then
		log "$pkg: 警告: 无法解析上游版本号，使用 spec 内置默认值"
	else
		log "$pkg: 版本 $upver^$commitdate git${commit:0:7}"
	fi

	# Write the resolved commit/version into a copy of the spec.  This is
	# important for Copr: it stores the spec together with the generated
	# sources in its dist-git, and later rebuilds the SRPM from that spec.
	# If the spec kept its built-in fallback commit, Source0 would not match
	# the tarball that build-srpm.sh downloaded.
	mkdir -p "$topdir/SPECS"
	spec_with_values=$topdir/SPECS/$(basename "$spec")
	{
		printf '%%global commit %s\n' "$commit"
		printf '%%global commitdate %s\n' "$commitdate"
		printf '%%global rel %s\n' "$rel"
		[[ -n $upver ]] && printf '%%global upver %s\n' "$upver"
		cat "$spec"
	} > "$spec_with_values"

	rpmbuild -bs "$spec_with_values" \
		--define "_topdir $topdir" \
		--define "_sourcedir $sourcedir" \
		--define "_srcrpmdir $srpmdir" \
		"${bcond_defines[@]}"
done

log "完成，生成的 SRPM:"
ls -1 "$srpmdir"/*.src.rpm
