# 与 Fedora / RPM Fusion spec 的对照结果

本文记录 `ffmpeg.spec` 以及 libass 构建选项与 Fedora、RPM Fusion 官方 spec
的静态对照结果。**没有进行任何构建或测试**，只比较了 spec 文本、BuildRequires
和 configure/meson 选项；首次在 Copr 上构建时仍可能因 chroot 差异需要微调。

注意：当前只产出 `mpv-git`。libass 和 libplacebo 的 git master 源码内嵌在
`mpv-git` 的 SRPM 里，编译成私有共享库安装到 `/usr/lib64/mpv-git/`，不再生成
独立的 `libass-git` / `libplacebo-git` 包。下面 libass 的构建选项说明仍然适用，
只是它们现在位于 `mpv/mpv.spec` 的 `%build` 中。

`ffmpeg-git` 也是**可选组件**，默认的 mpv 流水线不构建它（`mpv-git` 使用
buildroot 中的系统 ffmpeg）。下面的 FFmpeg 对照内容仍然适用于单独构建
`ffmpeg-git` 的场景。

对照对象（抓取时间：2026-12-12）：

- Fedora rawhide `ffmpeg.spec`（`ffmpeg-free` 9.0.3）
- Fedora f44 `ffmpeg.spec`（9.0.3，与 rawhide 的 BuildRequires 只差
  `glslc` / `shaderc` / `nv-codec-headers13.0` 三处条件差异）
- RPM Fusion free `ffmpeg.spec`（`rpmfusion/ffmpeg` master）
- Fedora rawhide `libass.spec`（0.17.4）
- RPM Fusion 没有 libass 包（`rpmfusion/libass` 不存在），因此 libass 只与
  Fedora 对照

---

## 1. libass

| 项目 | Fedora rawhide（autotools） | 本仓库修改前 | 本仓库修改后 |
| --- | --- | --- | --- |
| 构建系统 | `%configure --disable-static` | meson | meson |
| 共享库 | 显式 `--disable-static` | 未指定，**meson 上游默认 `default_library=static`，会构建静态库** | `-Ddefault_library=shared` |
| 测试 | `BuildRequires: pkgconfig(libpng)` + `make check` | 无测试 | 保持禁用：`-Dtest=disabled`、`-Dcheckasm=disabled`，不跑 `%check` |
| libunibreak | 非 i686 启用 | 无条件启用 | 无条件启用（本项目只构建 x86_64/aarch64） |
| 字体/排版依赖 | fontconfig、freetype2、fribidi、harfbuzz | 相同 | 相同 |

发现并修复的实际问题：

1. **静态库问题**：libass master 的 meson 工程默认
   `default_library=static`。原 spec 没有覆盖该选项，实际会构建
   `libass.a`，而 `%files` 只打包 `libass.so.*`，构建会失败；现已改为
   `-Ddefault_library=shared`。
2. **测试保持禁用**：Fedora 的 `make check` 会编译并运行测试，本仓库的
   nightly 构建显式使用 `-Dtest=disabled`、`-Dcheckasm=disabled`，也不
   运行 `%check`，避免测试波动阻塞仓库。

仍然存在的差异：

- 上游 meson 在构建共享库时会打印警告，说明符号可见性尚未处理好，
  “not suitable for distribution”。Fedora 的正式包用 autotools 构建；
  本仓库为了让 mpv 链接共享库，仍然使用 meson + shared，这对 nightly
  仓库可接受，但不适合作为正式发行包。
- Fedora 对 i686 关闭 libunibreak 的特殊处理没有复制；本仓库不构建 i686。

---

## 2. FFmpeg

### 2.1 已补齐的依赖和编译功能

原 spec 只启用了少量库；对照 Fedora 默认（free）构建后，新增了以下
BuildRequires 和 `--enable-*`：

| 类别 | 新增内容 |
| --- | --- |
| 视频编解码 | libaom、dav1d、rav1e、SVT-AV1、libvpx、xvid、openh264、oapv、EVC（xevdb/xeveb）、libjxl、OpenJPEG、libwebp、zimg |
| 音频 | ALSA、PulseAudio、JACK、Opus、Vorbis、Theora、LAME、GSM、Speex、Twolame、WavPack、opencore-amr、vo-amrwbenc、iLBC、LC3、codec2、libmodplug、libopenmpt、game-music-emu、flite、libbs2b、libcaca |
| 字幕/滤镜 | libass、libplacebo、aribb24、libaribcaption、libklvanc、vidstab、frei0r、LADSPA、LV2/Lilv、rubberband、tesseract、qrencode、librsvg、snappy、libsmbclient、libzmq、zvbi、libmysofa、OpenAL、OpenCL |
| 采集/输出 | libv4l2、xcb（含 shape/shm/xfixes）、X11/Xext/Xv、VA-API（libva/drm/x11）、VDPAU、Vulkan、libdrm、SDL2（ffplay） |
| 硬件加速 | nv-codec-headers（CUVID/NVENC/NVDEC）、AMF、libvpl、libvmaf（后两者仅 x86_64） |
| 基础库 | gmp、libgcrypt、GnuTLS、libssh、libxml2、bzip2、xz/lzma、zlib、lcms2、fontconfig、freetype、fribidi、harfbuzz |
| 文档 | texinfo、`perl(Pod::Man)`，执行 `make documentation` 并打包 man 页 |
| RPM Fusion | x264、x265、vvenc（`fusion` 默认开启）；fdk-aac、faac（`nonfree` 可选，附带 `--enable-nonfree`） |

同时启用了之前被 `--disable-doc` / `--disable-ffplay` 关掉的功能：

- `ffplay`（需要 SDL2）现在会构建并打包；
- `ffmpeg`、`ffplay`、`ffprobe` 的 man 页现在会构建并打包；
- 不再使用 `--disable-doc`，只传 `--disable-htmlpages`。

对照中确认：`AMF-devel` 在 Fedora dist-git 中存在
（`src.fedoraproject.org/rpms/AMF`），因此可以放进 Fedora-only 构建。
DeckLink 虽然也有 Fedora 包，但 Fedora 需要额外的
`ffmpeg-allow-decklink.patch` 才能启用，本仓库没有维护该 patch，故关闭。

### 2.2 仍然关闭的功能

x264/x265/vvenc 和 fdk-aac/faac 现在改为 bcond（见 2.1 与 2.3），
下表是仍然关闭的功能：

| 功能 | 原因 |
| --- | --- |
| librtmp | Fedora 和 RPM Fusion 的 spec 默认都关闭（`%bcond rtmp 0`） |
| VapourSynth | Fedora 通过 `ffmpeg-vapoursynth-lib-rename.patch` 适配 R79 的新 soname；本仓库不维护该 patch，避免运行时 dlopen 旧库名 |
| libchromaprint | ffmpeg ↔ chromaprint 依赖环；Fedora 用 bootstrap 构建绕开，本仓库是单项目 Copr，直接 `--disable-chromaprint` |
| libopencv、liblensfun、libnetcdf、libmfx | Fedora 默认关闭或仅在 RPM Fusion 提供 |
| DeckLink | Fedora 通过 `ffmpeg-allow-decklink.patch` 启用；本仓库不维护该 patch |
| CUDA NVCC / NPP | 需要 CUDA 工具链，Fedora 仓库没有 |
| LTO | 未启用；Fedora 通过 redhat-rpm-config 的 LTO 机制开启 |
| HTML/POD/TXT 文档 | 关闭 HTML 页面，只打包 man 页 |

### 2.3 与 RPM Fusion spec 的差异

本仓库现在默认启用 RPM Fusion free 的 `x264`、`x265`、`vvenc`
（`%bcond_without fusion`），并通过 `--with nonfree` 可选启用
`fdk-aac`、`faac` 及 `--enable-nonfree`。

与 RPM Fusion spec 相比，仍然不同的是：

- `libopencv`、`liblensfun`、`libnetcdf`、`libmfx`、`librtmp` 仍关闭；
  RPM Fusion 默认也大多关闭这些功能。
- 不构建 `libavcodec-freeworld`、不拆分 per-library freeworld 包；
- nonfree 是 opt-in，而不是默认构建；
- 不启用 CUDA/NVCC、Raspberry Pi `omx`/`mmal` 等平台相关功能。

使用 RPM Fusion 功能的代价：

1. 每个 chroot 都要通过 `copr-cli edit-chroot --repos` 添加对应 release
   的 RPM Fusion free 仓库；启用 nonfree 时还要追加 nonfree 仓库。
   项目级 `--repo` 会作用到所有 chroot，不能用于版本相关的仓库。
2. `nonfree` 需要在生成 SRPM 和 Copr 构建两个阶段都传
   `--with nonfree`（见 README 3.3），产物含 nonfree 组件，不可再分发。
3. x264/x265 等涉及专利/授权，仅适合个人或测试用途。

### 2.4 打包结构差异

- Fedora/RPM Fusion 把 FFmpeg 拆成 `libavcodec`、`libavformat` 等
  per-library 包；本仓库只拆 `ffmpeg-git` / `ffmpeg-git-libs` / `ffmpeg-git-devel`，
  减少 nightly 维护量。
- 通过 `Provides/Obsoletes` 接管 Fedora 的 `ffmpeg-free`、`libav*-free`
  和对应 `-devel` 包。
- 注意：不再生成独立的 `libass-git` / `libplacebo-git` 包。`mpv-git`
  内嵌它们的 master 版本作为私有共享库（`/usr/lib64/mpv-git/`），不替换
  Fedora 的 `libass` / `libplacebo`，避免 soname 不同导致的依赖冲突；
  `mpv-git` 本身仍通过 `Provides/Obsoletes` 替换官方 `mpv` 包。
- 不应用 Fedora 的 `ffmpeg-codec-choice.patch` 等“精简 codec”补丁；
  因此本仓库的 free codec 集合比 Fedora 的 `ffmpeg-free` 更完整，并可
  通过 bcond 叠加 RPM Fusion 的 x264/x265/vvenc（以及可选的 nonfree）。

---

## 3. 未验证事项

按照要求没有执行 `rpmbuild`、Copr 构建或任何测试，因此以下内容仍需在
首次构建时确认：

- Fedora 44 与 rawhide 的 chroot 是否都提供上表列出的 BuildRequires；
- FFmpeg 9.1 master 是否仍接受 Fedora 9.0.3 spec 中的全部 `--enable-*`
  选项（若上游删除某个选项，configure 会直接报 unknown option）；
- AMF 头文件路径和 `--enable-amf` 是否兼容当前 Fedora 打包；
- Copr 构建 root 是否接受 README 中给出的 RPM Fusion `--repo` URL，
  以及启用 nonfree 后 `--enable-nonfree` 的链接是否完整。

出现问题时按 README 第 9 节的方法缩小 chroot 或临时关闭对应功能即可。
