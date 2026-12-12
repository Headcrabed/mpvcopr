#!/usr/bin/env bash
#
# 生成 SRPM 并按依赖顺序提交到 Fedora Copr。
#
# 构建顺序:
#   1) libass + libplacebo      （互相独立，可并行）
#   2) mpv                      （链接 libass/libplacebo 和 buildroot 的 ffmpeg）
#
# ffmpeg-git 不在默认流水线里：mpv-git 不绑定特定 ffmpeg，直接使用
# buildroot 中的 Fedora ffmpeg-free / RPM Fusion ffmpeg。
#
# 用法:
#   ./copr-nightly.sh
#   COPR_PROJECT=@mygroup/mpv-nightly ./copr-nightly.sh
#   COPR_CONFIG=/path/to/copr ./copr-nightly.sh
#
set -euo pipefail

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
topdir=${BUILD_TOPDIR:-$here/build}
config=${COPR_CONFIG:-$HOME/.config/copr}
project=${COPR_PROJECT:-mpv-nightly}

[[ -r $config ]] || { printf '错误: 找不到 Copr 配置 %s\n' "$config" >&2; exit 1; }
command -v copr-cli >/dev/null || { echo '错误: 未找到 copr-cli' >&2; exit 1; }

"$here/build-srpm.sh"

srpm_for() {
	local pkg=$1 file
	file=$(ls -1 "$topdir"/SRPMS/"$pkg"-*.src.rpm 2>/dev/null | tail -n1 || true)
	[[ -n $file ]] || { printf '错误: 找不到 %s 的 SRPM\n' "$pkg" >&2; exit 1; }
	printf '%s\n' "$file"
}

# 提交一个或多个 SRPM，然后等待整批构建结束；任何失败都会让脚本退出。
submit_and_wait() {
	local out ids
	out=$(copr-cli --config "$config" build "$project" "$@" --nowait)
	printf '%s\n' "$out"
	ids=$(sed -n 's/^Created builds: //p' <<<"$out")
	[[ -n $ids ]] || { echo '错误: 无法从 copr-cli 输出中解析 build id' >&2; exit 1; }
	copr-cli --config "$config" watch-build $ids
}

echo '==> 第一层: libass-git + libplacebo-git'
submit_and_wait "$(srpm_for libass)" "$(srpm_for libplacebo)"

echo '==> 第二层: mpv-git'
# 这里不用 --nowait：构建失败时 copr-cli 会返回非 0，CI 能直接看到。
copr-cli --config "$config" build "$project" "$(srpm_for mpv)"

echo '==> 全部完成'
