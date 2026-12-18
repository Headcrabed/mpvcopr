# Nightly snapshot packaging for mpv git master.
#
# Only mpv-git is packaged.  libass and libplacebo are built from their own
# git master snapshots inside this spec and installed as private shared
# libraries under /usr/lib64/mpv-git, so they do not conflict with the
# distribution's libass/libplacebo packages.  mpv is linked with an RPATH to
# that private directory.
#
# FFmpeg is intentionally not pinned: the libav* BuildRequires are resolved
# from the build root (Fedora ffmpeg-free or RPM Fusion ffmpeg), so the
# resulting mpv-git works with the user's existing ffmpeg.
#
# Other differences from Fedora's mpv.spec:
#   - Source0 points at the GitHub master archive;
#   - Fedora's vapoursynth soname patch is dropped (master only uses the
#     headers and loads the library at runtime);
#   - meson gets only a few stable options; everything else is detected via
#     --auto-features=auto;
#   - no appstream/desktop validation is run.

%{!?mpv_commit:%global mpv_commit e217f7671855461462edad5cfa0c5d572971585b}
%{!?libass_commit:%global libass_commit 49f9be0be47a5fc9e0903a80b1e9b353f2b33f29}
%{!?libplacebo_commit:%global libplacebo_commit 4111c329c9470493badec000110c818536445fc4}
%{!?mpv_upver:%global mpv_upver 0.42.0}
%{!?commitdate:%global commitdate 20261212}
%{!?rel:%global rel 1}
%global shortcommit %(c=%{mpv_commit}; echo ${c:0:7})
%global pkgname mpv
%global private_prefix %{_builddir}/mpv-private

# The private libass/libplacebo sonames must not enter the system dependency
# namespace: other packages still have to use Fedora's libass/libplacebo.
%global __provides_exclude_from ^%{_libdir}/mpv-git/.*$
%global __requires_exclude ^(libass|libplacebo)\.so\.[0-9]+

Name:           mpv-git
Version:        %{mpv_upver}^%{commitdate}git%{shortcommit}
Release:        %{rel}%{?dist}
Summary:        Movie player playing most video formats and DVDs

# Overall license is GPL-2.0-or-later and LGPL-2.1-or-later, plus
# BSD/ISC/MIT code; libass (ISC) and libplacebo (LGPL-2.1-or-later) are
# bundled privately.
License:        GPL-2.0-or-later AND LGPL-2.1-or-later AND BSD-2-Clause AND BSD-3-Clause AND ISC AND MIT
URL:            https://mpv.io/
Source0:        https://github.com/mpv-player/mpv/archive/%{mpv_commit}/%{pkgname}-%{mpv_commit}.tar.gz
Source1:        https://github.com/libass/libass/archive/%{libass_commit}/libass-%{libass_commit}.tar.gz
Source2:        https://github.com/haasn/libplacebo/archive/%{libplacebo_commit}/libplacebo-%{libplacebo_commit}.tar.gz

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  libatomic
BuildRequires:  meson
BuildRequires:  nasm
BuildRequires:  patchelf
BuildRequires:  python3-docutils

# libass / libplacebo master build dependencies
BuildRequires:  glad2
BuildRequires:  glslang-devel
BuildRequires:  lcms2-devel
BuildRequires:  libdovi-devel
BuildRequires:  libepoxy-devel
BuildRequires:  libshaderc-devel
BuildRequires:  python3-devel
BuildRequires:  python3-jinja2
BuildRequires:  python3-mako
BuildRequires:  python3-markupsafe
BuildRequires:  spirv-tools-devel
BuildRequires:  vulkan-devel
BuildRequires:  xxhash-devel
BuildRequires:  pkgconfig(fontconfig) >= 2.10.92
BuildRequires:  pkgconfig(freetype2) >= 9.17.3
BuildRequires:  pkgconfig(fribidi) >= 0.19.1
BuildRequires:  pkgconfig(harfbuzz) >= 1.2.3
BuildRequires:  pkgconfig(libunibreak) >= 1.1

BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(caca)
BuildRequires:  pkgconfig(dvdnav)
BuildRequires:  pkgconfig(egl)
%if 0%{?fedora} > 44
BuildRequires:  nv-codec-headers13.0
%else
BuildRequires:  pkgconfig(ffnvcodec)
%endif
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(gl)
BuildRequires:  pkgconfig(jack)
BuildRequires:  pkgconfig(lcms2)
BuildRequires:  pkgconfig(libarchive) >= 3.4.0
BuildRequires:  pkgconfig(libavcodec)
BuildRequires:  pkgconfig(libavdevice)
BuildRequires:  pkgconfig(libavfilter)
BuildRequires:  pkgconfig(libavformat)
BuildRequires:  pkgconfig(libavutil)
BuildRequires:  pkgconfig(libbluray)
BuildRequires:  pkgconfig(libcdio)
BuildRequires:  pkgconfig(libcdio_paranoia)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libdisplay-info)
BuildRequires:  pkgconfig(libjpeg)
BuildRequires:  pkgconfig(libpipewire-0.3) >= 0.3.57
BuildRequires:  pkgconfig(libpulse)
BuildRequires:  pkgconfig(libswresample)
BuildRequires:  pkgconfig(libswscale)
BuildRequires:  pkgconfig(libva)
BuildRequires:  pkgconfig(lua-5.1)
BuildRequires:  pkgconfig(mujs)
BuildRequires:  pkgconfig(openal)
BuildRequires:  pkgconfig(rubberband)
BuildRequires:  pkgconfig(sdl2)
BuildRequires:  pkgconfig(uchardet)
BuildRequires:  pkgconfig(vapoursynth) >= 56
BuildRequires:  pkgconfig(vulkan)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-cursor)
BuildRequires:  pkgconfig(wayland-egl)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xdamage)
BuildRequires:  pkgconfig(xext)
BuildRequires:  pkgconfig(xinerama)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(xrandr)
BuildRequires:  pkgconfig(zimg) >= 2.9
BuildRequires:  pkgconfig(zlib)
BuildRequires:  pkgconfig(vdpau)
BuildRequires:  pkgconfig(xpresent)
BuildRequires:  pkgconfig(xscrnsaver)
BuildRequires:  pkgconfig(xv)

Requires:       hicolor-icon-theme
# VapourSynth is dlopen()ed at runtime, so RPM dependency generation
# cannot see it.
Requires:       vapoursynth-libs%{?_isa}
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}
Provides:       mpv = %{version}-%{release}
Obsoletes:      mpv < %{version}-%{release}
Conflicts:      libass-git
Conflicts:      libass-git-devel
Conflicts:      libplacebo-git
Conflicts:      libplacebo-git-devel
Provides:       mplayer-backend
Recommends:     (yt-dlp or youtube-dl)
Suggests:       yt-dlp

%description
Mpv is a movie player based on MPlayer and mplayer2. It supports a wide variety
of video file formats, audio and video codecs, and subtitle types.

Mpv has an OpenGL, Vulkan, and D3D11 based video output that is capable of many
features loved by videophiles, such as video scaling with popular high quality
algorithms, color management, frame timing, interpolation, HDR, and more.

This package is a git master snapshot, not an official Fedora build.  It
bundles private shared copies of libass and libplacebo built from their git
master branches.

%package libs
Summary:        Dynamic library for Mpv frontends
Requires:       vapoursynth-libs%{?_isa}
Provides:       mpv-libs = %{version}-%{release}
Obsoletes:      mpv-libs < %{version}-%{release}
Recommends:     (yt-dlp or youtube-dl)
Suggests:       yt-dlp

%description libs
This package contains the dynamic library libmpv, which provides access to Mpv,
plus its private libass/libplacebo runtime libraries.

%package devel
Summary:        Development package for libmpv
Provides:       %{name}-libs-devel = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      %{name}-libs-devel < %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       mpv-devel = %{version}-%{release}
Obsoletes:      mpv-devel < %{version}-%{release}
Requires:       %{name}-libs%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

%description devel
This package contains development header files and libraries for Mpv.

%prep
%setup -q -n %{pkgname}-%{mpv_commit}
tar -xf %{SOURCE1} -C %{_builddir}
tar -xf %{SOURCE2} -C %{_builddir}
cp %{_builddir}/libass-%{libass_commit}/COPYING LICENSE.libass
cp %{_builddir}/libplacebo-%{libplacebo_commit}/LICENSE LICENSE.libplacebo
sed -e "s|/usr/local/etc|%{_sysconfdir}/%{pkgname}|" -i etc/%{pkgname}.conf

%build
%set_build_flags

# libass (git master), private shared library
cd %{_builddir}/libass-%{libass_commit}
meson setup _build \
    --prefix=%{private_prefix} \
    --libdir=lib \
    --buildtype=plain \
    --wrap-mode=nodownload \
    -Ddefault_library=shared \
    -Ddirectwrite=disabled \
    -Dcoretext=disabled \
    -Dtest=disabled \
    -Dcompare=disabled \
    -Dprofile=disabled \
    -Dfuzz=disabled \
    -Dcheckasm=disabled
meson compile -C _build
meson install -C _build

# libplacebo (git master), private shared library
cd %{_builddir}/libplacebo-%{libplacebo_commit}
meson setup _build \
    --prefix=%{private_prefix} \
    --libdir=lib \
    --buildtype=plain \
    --wrap-mode=nodownload \
    -Dd3d11=disabled \
    -Ddemos=false \
    -Dtests=false \
    -Dunwind=disabled
meson compile -C _build
meson install -C _build

# mpv, linked against the private libass/libplacebo
cd %{_builddir}/%{pkgname}-%{mpv_commit}
export PKG_CONFIG_PATH="%{private_prefix}/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
export LDFLAGS="-Wl,-rpath,%{_libdir}/mpv-git ${LDFLAGS:-}"
%meson \
    --auto-features=auto \
    -Dbuild-date=false \
    -Dcplayer=true \
    -Dhtml-build=enabled \
    -Dlibmpv=true \
    -Dmanpage-build=enabled \
    -Dtests=false
%meson_build

%install
cd %{_builddir}/%{pkgname}-%{mpv_commit}
%meson_install
install -d -m 0755 %{buildroot}%{_sysconfdir}/%{pkgname}

# Private runtime libraries
install -d %{buildroot}%{_libdir}/mpv-git
cp -a %{private_prefix}/lib/libass.so.* %{buildroot}%{_libdir}/mpv-git/
cp -a %{private_prefix}/lib/libplacebo.so.* %{buildroot}%{_libdir}/mpv-git/

# Make sure the private libraries are found regardless of how Meson merged
# LDFLAGS for the C/C++ link steps.
patchelf --set-rpath '%{_libdir}/mpv-git' %{buildroot}%{_bindir}/%{pkgname}
find %{buildroot}%{_libdir} -maxdepth 1 -type f -name 'lib%{pkgname}.so.*' \
    -exec patchelf --set-rpath '%{_libdir}/mpv-git' {} +

%files
%docdir %{_docdir}/%{pkgname}/
%license LICENSE.GPL LICENSE.LGPL Copyright LICENSE.libass LICENSE.libplacebo
%{_docdir}/%{pkgname}/
%{_bindir}/%{pkgname}
%{_datadir}/applications/%{pkgname}.desktop
%{_datadir}/icons/hicolor/*/apps/%{pkgname}*.*
%{bash_completions_dir}/%{pkgname}
%{zsh_completions_dir}/_%{pkgname}
%{fish_completions_dir}/%{pkgname}.fish
%{_mandir}/man1/%{pkgname}.*
%{_metainfodir}/%{pkgname}.metainfo.xml
%dir %{_sysconfdir}/%{pkgname}/

%files libs
%license LICENSE.GPL LICENSE.LGPL Copyright LICENSE.libass LICENSE.libplacebo
%{_libdir}/lib%{pkgname}.so.*
%dir %{_libdir}/mpv-git
%{_libdir}/mpv-git/libass.so.*
%{_libdir}/mpv-git/libplacebo.so.*

%files devel
%{_includedir}/%{pkgname}/
%{_libdir}/lib%{pkgname}.so
%{_libdir}/pkgconfig/%{pkgname}.pc
