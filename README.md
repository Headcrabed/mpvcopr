# mpv-git Copr nightly 构建

本仓库用于在 Fedora Copr 上自动构建 **mpv git master** 的快照 RPM。

最终只产出 `mpv-git` / `mpv-git-libs` / `mpv-git-devel` 三个包。`libass` 和
`libplacebo` 的 git master 源码会一起打进 `mpv-git` 的 SRPM，编译成私有共享库，
安装到 `%{_libdir}/mpv-git/`，不再生成独立的 `libass-git` 或
`libplacebo-git` 包。

FFmpeg **不固定**到某个版本：`mpv-git` 的 `libav*` BuildRequires 由 Copr
buildroot 里的 Fedora `ffmpeg-free-devel` 或 RPM Fusion `ffmpeg-devel` 提供，
运行时使用系统已有的 ffmpeg。

## 1. 产出

| 包 | 内容 |
| --- | --- |
| `mpv-git` | `mpv` 可执行文件、desktop、图标、manpage |
| `mpv-git-libs` | `libmpv.so.2`，以及私有的 `libass.so.*` / `libplacebo.so.*` |
| `mpv-git-devel` | `libmpv` 头文件、`.so` 链接、pkgconfig |

私有库位于 `/usr/lib64/mpv-git/`，`mpv` 和 `libmpv` 通过 RPATH 加载它们。
它们不会替换系统里的 `libass` / `libplacebo`，也不会向系统提供同名 soname，
因此 Fedora 的 ffmpeg 仍然使用发行版自己的库，不会出现之前
`libplacebo.so.360` / `libplacebo.so.415` 的依赖冲突。

| 上游 | 仓库 | 说明 |
| --- | --- | --- |
| mpv | `mpv-player/mpv` | 主包 |
| libass | `libass/libass` | 内嵌，git master |
| libplacebo | `haasn/libplacebo` | 内嵌，git master |
| ffmpeg | `FFmpeg/FFmpeg` | 可选独立包，默认不构建 |

## 2. 目录结构

```
.
├── .copr/Makefile            # Copr SCM make_srpm 的 srpm 目标
├── .github/workflows/copr-nightly.yml
├── build-srpm.sh             # 拉取 mpv/libass/libplacebo master，生成一个 SRPM
├── copr-srpm.sh              # Copr SCM make_srpm 的服务端入口
├── copr-nightly.sh           # 生成 SRPM 并提交 Copr
├── copr-setup.sh             # 创建项目、配置 chroot 和 RPM Fusion 仓库
├── mpv/mpv.spec              # 唯一的 spec；内嵌 libass/libplacebo 构建
├── ffmpeg/ffmpeg.spec        # 可选，单独构建 ffmpeg-git
├── systemd/copr-mpv-nightly.{service,timer}
├── README.md
└── COMPARISON.md
```

`build/`（SRPM、源码归档）由脚本生成，已在 `.gitignore` 中忽略。

## 3. Copr 配置

### 3.1 创建项目和 chroot

```bash
./copr-setup.sh
```

默认创建/更新 `fedora-44-x86_64` 和 `fedora-rawhide-x86_64`；也可指定：

```bash
./copr-setup.sh 44 45 rawhide
COPR_ARCH=aarch64 ./copr-setup.sh
```

### 3.2 RPM Fusion 仓库

`copr-setup.sh` 默认给每个 chroot 加 RPM Fusion free 仓库，让 mpv 的
buildroot 可以选用 Fusion 的 ffmpeg（用户常见的系统 ffmpeg）。不需要时：

```bash
COPR_NO_FUSION=1 ./copr-setup.sh
```

这时使用 Fedora 的 `ffmpeg-free-devel`。

`COPR_NONFREE=1` 额外加 nonfree 仓库，仅对可选的 `ffmpeg-git` 有意义。

### 3.3 删除旧的独立包

如果项目里以前建过 `libass-git` / `libplacebo-git`，删掉它们，避免旧构建继续
出现在仓库里：

```bash
copr-cli delete-package mpv-nightly --name libass-git
copr-cli delete-package mpv-nightly --name libplacebo-git
```

网页上在 Packages 列表里删除也可以。

用户机器上如果装过旧的独立包，也建议移除：

```bash
sudo dnf remove libass-git libass-git-devel libplacebo-git libplacebo-git-devel
```

`mpv-git` 不再依赖它们；留着也不会被新 mpv 使用。

## 4. 生成 SRPM

```bash
./build-srpm.sh
```

默认只生成 `mpv-git` 一个 SRPM。脚本会：

1. 查询 `mpv`、`libass`、`libplacebo` 三个仓库 `master` 的最新 commit；
2. 下载三个归档到 `build/SOURCES/`；
3. 从 mpv 源码读取 `MPV_VERSION` 作为 RPM 基础版本；
4. 把三个 commit、日期、Release、mpv 版本写进 spec 副本，再执行
   `rpmbuild -bs`。

可用的环境变量：

```bash
REL=2 ./build-srpm.sh                     # 同一提交强制重建
MPV_COMMIT=<40位sha> ./build-srpm.sh      # 固定 mpv
LIBASS_COMMIT=<40位sha> ./build-srpm.sh   # 固定内嵌 libass
LIBPLACEBO_COMMIT=<40位sha> ./build-srpm.sh
COMMITDATE=20261212 ./build-srpm.sh
BUILD_TOPDIR=/tmp/mpvcopr-build ./build-srpm.sh
```

可选构建 `ffmpeg-git`：

```bash
./build-srpm.sh ffmpeg
```

`ffmpeg-git` 的 spec 保留在仓库里，但默认流水线不构建，也不和 `mpv-git` 放在
同一个 Copr 项目；否则 mpv 的 buildroot 会优先选到 `ffmpeg-git-devel`。

## 5. 提交构建

```bash
./copr-nightly.sh
```

它先运行 `build-srpm.sh`，然后提交 `mpv-git` 的 SRPM，并等待构建结果。

也可以手动提交：

```bash
./build-srpm.sh
copr-cli build mpv-nightly build/SRPMS/mpv-git-*.src.rpm
```

## 6. SCM：让 Copr 服务端生成 SRPM

### 6.1 注册包

只需要注册 `mpv-git` 一个包：

```bash
copr-cli add-package-scm mpv-nightly \
  --name mpv-git \
  --clone-url https://github.com/<you>/mpvcopr \
  --commit main \
  --spec mpv/mpv.spec \
  --method make_srpm
```

如果 `mpv-git` 已经注册过，但 spec 路径或构建方式不对，用
`edit-package-scm` 更新，而不是重复 `add-package-scm`：

```bash
copr-cli edit-package-scm mpv-nightly --name mpv-git \
  --clone-url https://github.com/<you>/mpvcopr \
  --commit main \
  --spec mpv/mpv.spec \
  --method make_srpm
```

如果已经注册过旧的独立包，先删除：

```bash
copr-cli delete-package mpv-nightly --name libass-git
copr-cli delete-package mpv-nightly --name libplacebo-git
```

网页 **Packages → New package → SCM** 的字段：

| 字段 | 值 |
| --- | --- |
| Clone URL | 本仓库地址 |
| Committish | `main` |
| Subdirectory | 留空 |
| Spec File | `mpv/mpv.spec` |
| SRPM build method | `make srpm` |

### 6.2 make srpm 流程

`.copr/Makefile` 是 Copr 的入口：

```make
srpm:
	bash "<repo>/copr-srpm.sh" "$(spec)" "$(outdir)"
```

`copr-srpm.sh` 在 Copr 的 mock chroot 里安装 `git`/`curl`/`rpm-build`，再调用
`build-srpm.sh mpv`，最后把 SRPM 放到 `outdir`。

`build-srpm.sh` 会把解析出的 commit 写进 spec 副本。这样 Copr 存入 dist-git 的
spec 与 sources 指向同一提交；否则二进制构建阶段会去找 spec 里旧默认 commit 的
tarball，报 `Source0 ... No such file`。

### 6.3 网页上的按钮

Copr 的按钮叫 **Rebuild**，没有单独的 “Build”。从 **Packages 列表**里对
`mpv-git` 点 Rebuild 时，Copr 会重新 clone 仓库 HEAD、执行 `make srpm`、生成
新 SRPM，再构建。旧 build 详情页的 Rebuild 可能复用那一次 build 的 source，
因此优先从 Packages 列表操作。

## 7. 安装与回退

### 7.1 安装

```bash
sudo dnf copr enable <user>/mpv-nightly
sudo dnf install mpv-git
```

`mpv-git` 会通过 `Provides/Obsoletes` 替换 Fedora 的 `mpv` / `mpv-libs` /
`mpv-devel`（soname 相同），但**不会**替换系统的 `libass` / `libplacebo`。
它使用内置的私有库，系统库继续供 ffmpeg 等包使用。

`mpv-git` 还声明了与旧的 `libass-git` / `libplacebo-git` 包冲突，安装时会
提示/移除这些旧包；它们也不再由本项目生成。

如果系统装了官方 `mpv`，`--allowerasing` 可以确保旧包被替换：

```bash
sudo dnf install --allowerasing mpv-git
```

### 7.2 FFmpeg

`mpv-git` 运行时会依赖 buildroot 中 ffmpeg 提供的 soname。只要系统已有的
`ffmpeg-free` 或 RPM Fusion `ffmpeg` ABI 兼容即可，通常就是用户原来那个。

`ffmpeg-git` 是可选项，且不建议和 `mpv-git` 放在同一个 Copr 项目。

### 7.3 回退

```bash
sudo dnf copr disable <user>/mpv-nightly
sudo dnf distro-sync
```

## 8. spec 设计说明

### 8.1 私有 libass/libplacebo

- 三个源码包（mpv、libass、libplacebo）都在 `mpv-git` 的 SRPM 里；
- 在 `%build` 中分别用 meson 构建 libass 和 libplacebo，安装到临时私有用
  前缀，再构建 mpv；
- `%install` 只把 `libass.so.*` / `libplacebo.so.*` 复制到
  `%{_libdir}/mpv-git/`；
- mpv 通过 `PKG_CONFIG_PATH` 找到临时前缀里的 `.pc`，并通过
  `LDFLAGS=-Wl,-rpath,%{_libdir}/mpv-git` 写入 RPATH；
- `%install` 末尾再用 `patchelf` 给 `mpv` 和 `libmpv` 设置 RPATH，防止
  Meson 在 C/C++ 链接步骤中丢失 rpath；
- 用 `__provides_exclude_from` 和 `__requires_exclude` 把私有 soname 从系统
  依赖命名空间中排除，避免 dnf 拿私有库去满足其他包的依赖。

安装后可以这样确认：

```bash
# 不应该提供 libass/libplacebo 的系统 soname
rpm -qp --provides /path/to/mpv-git-libs-*.rpm | grep -E 'libass|libplacebo'

# mpv 和 libmpv 应该带私有库的 RUNPATH
readelf -d /usr/lib64/libmpv.so.2 | grep -E 'RPATH|RUNPATH'
readelf -d /usr/bin/mpv | grep -E 'RPATH|RUNPATH'
```

两者应指向 `/usr/lib64/mpv-git`。

libass 和 libplacebo 的构建选项来自原来的独立 spec：

- libass：`-Ddefault_library=shared`，关闭 DirectWrite/CoreText 和测试/工具；
- libplacebo：`-Dd3d11=disabled -Ddemos=false -Dtests=false -Dunwind=disabled`。

### 8.2 Source 与版本

```spec
Source0: https://github.com/mpv-player/mpv/archive/%{mpv_commit}/mpv-%{mpv_commit}.tar.gz
Source1: https://github.com/libass/libass/archive/%{libass_commit}/libass-%{libass_commit}.tar.gz
Source2: https://github.com/haasn/libplacebo/archive/%{libplacebo_commit}/libplacebo-%{libplacebo_commit}.tar.gz
```

- spec 里的 commit 只是单机/离线构建的 fallback；
- `build-srpm.sh` 会下载三个归档，并把实际 commit 写进 spec 副本；
- 没有 `Source1` 校验和：快照每天变化，校验和没有意义。

### 8.3 FFmpeg

- `BuildRequires: pkgconfig(libavcodec)` 等保持通用，不指定包名或版本；
- 不 `Requires` / `Obsoletes` 任何 ffmpeg 包；
- 不构建 `ffmpeg-git` 时，使用 buildroot 里的 ffmpeg。

### 8.4 测试

所有测试关闭：

- libass：`-Dtest=disabled -Dcompare=disabled -Dprofile=disabled
  -Dfuzz=disabled -Dcheckasm=disabled`；
- libplacebo：`-Dtests=false`；
- mpv：`-Dtests=false`，不运行 `%check`。

## 9. 排错

### 9.1 直接跑 rpmbuild 报 Source0 不存在

日志：

```
Start: buildsrpm
Start: rpmbuild -bs
error: Bad file: .../SOURCES/mpv-<commit>.tar.gz
```

说明 Copr 没有执行 `.copr/Makefile`。检查：

- 包配置是否为 SCM + `make srpm`；
- 是否误用了 `copr-cli build ... mpv/mpv.spec` 或网页 “Build from URL”；
- 是否点的是旧 build 详情页的 Rebuild；
- 远端分支里是否有 `.copr/Makefile` 和 `copr-srpm.sh`。

正确触发：

```bash
copr-cli build-package mpv-nightly --name mpv-git
```

### 9.2 make srpm 成功，但二进制构建报 Source0 不存在

Copr dist-git 的 spec 默认 commit 与 sources 不一致。当前 `build-srpm.sh`
会把实际 commit 写进 spec 副本；确认已推送最新脚本后重新构建。

### 9.3 libass 报 DirectWrite 未找到

Fedora 的 `%meson` 宏默认 `--auto-features=enabled`。spec 已显式关闭：

```spec
-Ddirectwrite=disabled -Dcoretext=disabled
```

### 9.4 spec 注释里的宏被展开

RPM 会展开注释里的宏。例如注释里写 `%meson` 会把整条 meson 命令插进注释，
导致参数错乱。spec 注释里不要出现裸 `%宏`。

### 9.5 依赖冲突

如果看到：

```
libavfilter-free ... requires libplacebo.so.360
```

说明旧的 `libplacebo-git` 还在仓库或系统里，并且它 `Obsoletes` 了官方
`libplacebo`。当前方案已不再生成独立 `libplacebo-git`；删除旧包和旧 build：

```bash
copr-cli delete-package mpv-nightly --name libplacebo-git
sudo dnf remove libplacebo-git libplacebo-git-devel
```

### 9.6 版本号解析失败

`build-srpm.sh` 会打印警告并使用 spec 里的 fallback。手动指定：

```bash
MPV_COMMIT=<sha> ./build-srpm.sh
```

### 9.7 清理本地缓存

```bash
rm -rf build/SOURCES build/SRPMS
```

## 10. 命令速查

```bash
# 生成 mpv-git SRPM
./build-srpm.sh

# 生成并提交
./copr-nightly.sh

# 配置项目和 chroot
./copr-setup.sh

# 查看构建
copr-cli list-builds mpv-nightly --output-format json

# 跟踪构建
copr-cli watch-build <build_id>

# 从 SCM 包触发
copr-cli build-package mpv-nightly --name mpv-git

# 删除旧的独立包
copr-cli delete-package mpv-nightly --name libass-git
copr-cli delete-package mpv-nightly --name libplacebo-git
```

## 附录：首次 setup

1. `cp ~/.config/copr.example ~/.config/copr`，填 API token；
2. `./copr-setup.sh`；
3. 删除旧的 `libass-git` / `libplacebo-git` 包；
4. 注册 `mpv-git` 的 SCM 包，或直接 `./copr-nightly.sh`；
5. `sudo dnf copr enable <user>/mpv-nightly && sudo dnf install mpv-git`。
