#!/usr/bin/env bash
#
# 从上游 git master 生成快照 SRPM。
#
# 默认只构建 mpv-git：它会把 libass 和 libplacebo 的 git master 源码一起
# 打进 SRPM，并在 mpv-git 里以私有共享库的形式安装。ffmpeg-git 仍是可选的
# 独立包，用 ./build-srpm.sh ffmpeg 构建。
#
# 用法:
#   ./build-srpm.sh                       # 只构建 mpv-git
#   ./build-srpm.sh ffmpeg                # 可选：单独构建 ffmpeg-git
#   MPV_COMMIT=<sha> ./build-srpm.sh      # 固定 mpv
#   LIBASS_COMMIT=<sha> ./build-srpm.sh   # 固定内置 libass
#   LIBPLACEBO_COMMIT=<sha> ./build-srpm.sh
#   REL=2 ./build-srpm.sh                 # 同一提交强制重建
#   RPMBUILD_WITH=nonfree ./build-srpm.sh # 可选 ffmpeg-git 的 bcond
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
	packages=(mpv)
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
		mpv)        printf 'mpv-player/mpv\n' ;;
		libass)     printf 'libass/libass\n' ;;
		libplacebo) printf 'haasn/libplacebo\n' ;;
		ffmpeg)     printf 'FFmpeg/FFmpeg\n' ;;
		*)          die "未知软件包: $1" ;;
	esac
}

resolve_commit() {
	local pkg=$1 repo var override commit
	repo=$(repo_of "$pkg")
	var="${pkg^^}_COMMIT"
	override=${!var:-}
	if [[ -n $override ]]; then
		log "$pkg: 使用 $var=$override"
		commit=$override
	else
		log "$pkg: 查询 $repo 的 master"
		commit=$(git ls-remote "https://github.com/$repo.git" refs/heads/master \
			| awk 'NR == 1 { print $1 }')
	fi
	[[ $commit =~ ^[0-9a-f]{40}$ ]] || die "$pkg: 无法获取有效的 commit（$commit）"
	printf '%s\n' "$commit"
}

fetch_source() {
	local pkg=$1 commit=$2 repo tarball
	repo=$(repo_of "$pkg")
	tarball=$sourcedir/$pkg-$commit.tar.gz
	if [[ ! -s $tarball ]]; then
		log "$pkg: 下载 $commit 的归档"
		curl -fL --retry 3 --connect-timeout 30 \
			-o "$tarball.part" \
			"https://github.com/$repo/archive/$commit/$pkg-$commit.tar.gz"
		mv -f "$tarball.part" "$tarball"
	fi
	printf '%s\n' "$tarball"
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
		mpv)
			content=$(tar -xOf "$tarball" "mpv-$commit/MPV_VERSION" 2>/dev/null) || return 0
			printf '%s\n' "${content%%-*}"
			;;
	esac
}

sanitize_version() {
	printf '%s' "$1" | tr -d '\n\r\t ' | tr -cd '0-9A-Za-z.^~_+'
}

for pkg in "${packages[@]}"; do
	spec=$here/$pkg/$pkg.spec
	[[ -r $spec ]] || die "缺少 spec: $spec"

	mkdir -p "$topdir/SPECS"
	spec_with_values=$topdir/SPECS/$(basename "$spec")

	if [[ $pkg == mpv ]]; then
		mpv_commit=$(resolve_commit mpv)
		libass_commit=$(resolve_commit libass)
		libplacebo_commit=$(resolve_commit libplacebo)

		mpv_tarball=$(fetch_source mpv "$mpv_commit")
		fetch_source libass "$libass_commit" >/dev/null
		fetch_source libplacebo "$libplacebo_commit" >/dev/null

		mpv_upver=$(sanitize_version "$(detect_version mpv "$mpv_commit" "$mpv_tarball" || true)")
		if [[ -z $mpv_upver ]]; then
			log "mpv: 警告: 无法解析上游版本号，使用 spec 内置默认值"
		else
			log "mpv: 版本 $mpv_upver^$commitdate git${mpv_commit:0:7}"
		fi
		log "mpv: 内置 libass ${libass_commit:0:7}, libplacebo ${libplacebo_commit:0:7}"

		{
			printf '%%global mpv_commit %s\n' "$mpv_commit"
			printf '%%global libass_commit %s\n' "$libass_commit"
			printf '%%global libplacebo_commit %s\n' "$libplacebo_commit"
			printf '%%global commitdate %s\n' "$commitdate"
			printf '%%global rel %s\n' "$rel"
			[[ -n $mpv_upver ]] && printf '%%global mpv_upver %s\n' "$mpv_upver"
			cat "$spec"
		} > "$spec_with_values"
	else
		commit=$(resolve_commit "$pkg")
		tarball=$(fetch_source "$pkg" "$commit")
		upver=$(sanitize_version "$(detect_version "$pkg" "$commit" "$tarball" || true)")
		if [[ -z $upver ]]; then
			log "$pkg: 警告: 无法解析上游版本号，使用 spec 内置默认值"
		else
			log "$pkg: 版本 $upver^$commitdate git${commit:0:7}"
		fi
		{
			printf '%%global commit %s\n' "$commit"
			printf '%%global commitdate %s\n' "$commitdate"
			printf '%%global rel %s\n' "$rel"
			[[ -n $upver ]] && printf '%%global upver %s\n' "$upver"
			cat "$spec"
		} > "$spec_with_values"
	fi

	# The resolved commit/version is baked into the spec copy so Copr's
	# dist-git spec and sources always refer to the same commits.
	rpmbuild -bs "$spec_with_values" \
		--define "_topdir $topdir" \
		--define "_sourcedir $sourcedir" \
		--define "_srcrpmdir $srpmdir" \
		"${bcond_defines[@]}"
done

log "完成，生成的 SRPM:"
ls -1 "$srpmdir"/*.src.rpm
