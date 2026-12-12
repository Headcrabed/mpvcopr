#!/usr/bin/env bash
#
# 为一个 Copr 项目配置多个 Fedora release 的 chroot。
#
# Copr 支持同一个项目里放多个 chroot；项目的“附加仓库”是项目级的，
# 但 chroot 级别也有 --repos，正好可以给每个 release 配置对应的
# RPM Fusion 仓库。
#
# 用法:
#   ./copr-setup.sh                    # fedora-44 + fedora-rawhide
#   ./copr-setup.sh 44 45 rawhide      # 指定 release
#   COPR_NONFREE=1 ./copr-setup.sh     # 额外启用 RPM Fusion nonfree
#   COPR_NO_FUSION=1 ./copr-setup.sh   # 不使用 RPM Fusion
#   COPR_ARCH=aarch64 ./copr-setup.sh
#
set -euo pipefail

config=${COPR_CONFIG:-$HOME/.config/copr}
project=${COPR_PROJECT:-mpv-nightly}
arch=${COPR_ARCH:-x86_64}
with_nonfree=${COPR_NONFREE:-0}
no_fusion=${COPR_NO_FUSION:-0}

[[ -r $config ]] || { printf '错误: 找不到 Copr 配置 %s\n' "$config" >&2; exit 1; }
command -v copr-cli >/dev/null || { echo '错误: 未找到 copr-cli' >&2; exit 1; }

releases=("$@")
if ((${#releases[@]} == 0)); then
	# shellcheck disable=SC2206
	releases=(${COPR_RELEASES:-44 rawhide})
fi

chroots=()
for rel in "${releases[@]}"; do
	case $rel in
		rawhide) chroots+=("fedora-rawhide-$arch") ;;
		[0-9]*)  chroots+=("fedora-$rel-$arch") ;;
		*)       printf '错误: 无法识别的 release %s\n' "$rel" >&2; exit 1 ;;
	esac
done

if copr-cli --config "$config" get "$project" >/dev/null 2>&1; then
	echo "==> 项目 $project 已存在，更新 chroot 列表"
	modify_args=()
	for chroot in "${chroots[@]}"; do
		modify_args+=(--chroot "$chroot")
	done
	copr-cli --config "$config" modify "$project" \
		--repo-priority 1 "${modify_args[@]}"
else
	echo "==> 创建项目 $project: ${chroots[*]}"
	create_args=()
	for chroot in "${chroots[@]}"; do
		create_args+=(--chroot "$chroot")
	done
	copr-cli --config "$config" create "$project" \
		--repo-priority 1 \
		--description "Nightly git master builds of mpv, libplacebo, libass and FFmpeg" \
		"${create_args[@]}"
fi

for rel in "${releases[@]}"; do
	case $rel in
		rawhide)
			chroot="fedora-rawhide-$arch"
			fusion="https://download1.rpmfusion.org/free/fedora/development/rawhide/Everything/$arch/os/"
			nonfree="https://download1.rpmfusion.org/nonfree/fedora/development/rawhide/Everything/$arch/os/"
			;;
		*)
			chroot="fedora-$rel-$arch"
			fusion="https://download1.rpmfusion.org/free/fedora/releases/$rel/Everything/$arch/os/"
			nonfree="https://download1.rpmfusion.org/nonfree/fedora/releases/$rel/Everything/$arch/os/"
			;;
	esac

	repos=()
	((no_fusion)) || repos+=("$fusion")
	((with_nonfree)) && repos+=("$nonfree")

	echo "==> 配置 $project/$chroot"
	copr-cli --config "$config" edit-chroot "$project/$chroot" \
		--repos "${repos[*]}"

	if ((no_fusion)); then
		copr-cli --config "$config" edit-chroot "$project/$chroot" \
			--rpmbuild-without fusion
	fi
	if ((with_nonfree)); then
		copr-cli --config "$config" edit-chroot "$project/$chroot" \
			--rpmbuild-with nonfree
	fi
done

echo '==> 配置完成；现在可以运行 ./copr-nightly.sh'
