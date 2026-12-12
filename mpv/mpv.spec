# Nightly snapshot packaging for mpv git master.
#
# Based on Fedora rawhide's mpv.spec, with these changes:
#   - Source0 points at the GitHub master archive;
#   - Fedora's vapoursynth soname patch is dropped (master only uses the
#     headers and loads the library at runtime);
#   - meson gets only a few stable options; everything else is detected via
#     --auto-features=auto, so upstream option renames do not immediately
#     break the nightly build;
#   - no appstream/desktop validation is run;
#   - FFmpeg is intentionally not pinned: the libav* BuildRequires are
#     resolved from the build root (Fedora ffmpeg-free or RPM Fusion
#     ffmpeg), so the resulting mpv-git works with the user's existing
#     ffmpeg.  libplacebo still comes from libplacebo-git.

%{!?upver:%global upver 0.42.0}
%{!?commit:%global commit e217f7671855461462edad5cfa0c5d572971585b}
%{!?commitdate:%global commitdate 20261212}
%{!?rel:%global rel 1}
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global pkgname mpv

Name:           mpv-git
Version:        %{upver}^%{commitdate}git%{shortcommit}
Release:        %{rel}%{?dist}
Summary:        Movie player playing most video formats and DVDs

# Overall license is GPL-2.0-or-later and LGPL-2.1-or-later, plus
# BSD/ISC/MIT code.
License:        GPL-2.0-or-later AND LGPL-2.1-or-later AND BSD-2-Clause AND BSD-3-Clause AND ISC AND MIT
URL:            https://mpv.io/
Source0:        https://github.com/mpv-player/mpv/archive/%{commit}/%{pkgname}-%{commit}.tar.gz

BuildRequires:  gcc
BuildRequires:  libatomic
BuildRequires:  meson
BuildRequires:  python3-docutils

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
BuildRequires:  pkgconfig(libass)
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
BuildRequires:  pkgconfig(libplacebo) >= 7.387.0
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
Provides:       mpv = %{version}-%{release}
Obsoletes:      mpv < %{version}-%{release}
Provides:       mplayer-backend
Recommends:     (yt-dlp or youtube-dl)
Suggests:       yt-dlp

%description
Mpv is a movie player based on MPlayer and mplayer2. It supports a wide variety
of video file formats, audio and video codecs, and subtitle types.

Mpv has an OpenGL, Vulkan, and D3D11 based video output that is capable of many
features loved by videophiles, such as video scaling with popular high quality
algorithms, color management, frame timing, interpolation, HDR, and more.

This package is a git master snapshot, not an official Fedora build.

%package libs
Summary:        Dynamic library for Mpv frontends
Requires:       vapoursynth-libs%{?_isa}
Provides:       mpv-libs = %{version}-%{release}
Obsoletes:      mpv-libs < %{version}-%{release}
Recommends:     (yt-dlp or youtube-dl)
Suggests:       yt-dlp

%description libs
This package contains the dynamic library libmpv, which provides access to Mpv.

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
%autosetup -n %{pkgname}-%{commit}
sed -e "s|/usr/local/etc|%{_sysconfdir}/%{pkgname}|" -i etc/%{pkgname}.conf

%build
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
%meson_install
install -d -m 0755 %{buildroot}%{_sysconfdir}/%{pkgname}

%files
%docdir %{_docdir}/%{pkgname}/
%license LICENSE.GPL LICENSE.LGPL Copyright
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
%license LICENSE.GPL LICENSE.LGPL Copyright
%{_libdir}/lib%{pkgname}.so.*

%files devel
%{_includedir}/%{pkgname}/
%{_libdir}/lib%{pkgname}.so
%{_libdir}/pkgconfig/%{pkgname}.pc
