#!/usr/bin/env bash
#
# 生成 mpv-git 的 SRPM 并提交到 Fedora Copr。
#
# mpv-git 已经把 libass 和 libplacebo 的 git master 源码打包成私有共享库
# （安装到 /usr/lib64/mpv-git），不再生成独立的 libass-git/libplacebo-git
# 包。FFmpeg 使用 Copr buildroot 中的系统 ffmpeg，不固定到 ffmpeg-git。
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

# 旧版独立包会留下过时的 Obsoletes，可能让 mpv 的 buildroot 解析错依赖。
for old in libass-git libplacebo-git; do
	if copr-cli --config "$config" get-package "$project" --name "$old" \
		>/dev/null 2>&1; then
		printf '警告: Copr 项目 %s 里仍有旧包 %s；请先删除：\n' \
			"$project" "$old" >&2
		printf '  copr-cli delete-package %s --name %s\n' "$project" "$old" >&2
	fi
done

echo '==> 提交 mpv-git'
# 默认等待；构建失败时 copr-cli 返回非 0。
copr-cli --config "$config" build "$project" "$(srpm_for mpv)"

echo '==> 全部完成'
