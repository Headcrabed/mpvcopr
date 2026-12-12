# Nightly snapshot packaging for FFmpeg git master.
#
# Relationship with Fedora's ffmpeg-free and RPM Fusion's ffmpeg:
#   - This spec produces ffmpeg-git / ffmpeg-git-libs / ffmpeg-git-devel.
#   - Provides/Obsoletes take over Fedora's ffmpeg-free, libav*-free and
#     the corresponding -devel packages, avoiding file conflicts.
#   - The enabled feature set mirrors Fedora's default (free) build as
#     closely as possible. See COMPARISON.md for the detailed diff.
#   - RPM Fusion free codecs (x264, x265, vvenc) are enabled by default via
#     the "fusion" bcond. The Copr build root must provide the RPM Fusion
#     free repository (see README.md).
#   - RPM Fusion nonfree codecs (fdk-aac, faac) are opt-in via
#     "--with nonfree"; they also enable --enable-nonfree and require the
#     RPM Fusion nonfree repository. Such binaries are not redistributable.
#
# Versioning: <upstream base>^<date>git<short commit>.
# The values below are only fallbacks for standalone builds; build-srpm.sh
# overrides them with --define.

%{!?upver:%global upver 9.1}
%{!?commit:%global commit 5846b863c809e37b3493732008e1917b3678c792}
%{!?commitdate:%global commitdate 20261212}
%{!?rel:%global rel 1}
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%global pkgname ffmpeg
%global ghurl https://github.com/FFmpeg/FFmpeg

# RPM Fusion free features, enabled by default. Build with --without fusion
# for a Fedora-only build (then the RPM Fusion repository is not needed).
%bcond_without fusion

# RPM Fusion nonfree features, disabled by default. Requires RPM Fusion
# nonfree and produces a binary built with --enable-nonfree.
%bcond_with nonfree

Name:           ffmpeg-git
Version:        %{upver}^%{commitdate}git%{shortcommit}
Release:        %{rel}%{?dist}
Summary:        A complete solution to record, convert and stream audio and video

# Building with --with nonfree adds --enable-nonfree, so the resulting
# binaries are not redistributable.
License:        GPL-3.0-or-later
URL:            https://ffmpeg.org/
Source0:        %{ghurl}/archive/%{commit}/%{pkgname}-%{commit}.tar.gz

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  nasm
BuildRequires:  texinfo
BuildRequires:  perl(Pod::Man)

BuildRequires:  AMF-devel
BuildRequires:  flite-devel >= 2.2
BuildRequires:  game-music-emu-devel
BuildRequires:  gsm-devel
BuildRequires:  ladspa-devel
BuildRequires:  lame-devel
BuildRequires:  libgcrypt-devel
BuildRequires:  gmp-devel
BuildRequires:  libklvanc-devel
BuildRequires:  libmysofa-devel
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(aom)
BuildRequires:  pkgconfig(aribb24) >= 1.0.3
BuildRequires:  pkgconfig(bzip2)
BuildRequires:  pkgconfig(caca)
BuildRequires:  pkgconfig(codec2)
BuildRequires:  pkgconfig(dav1d)
BuildRequires:  pkgconfig(dvdnav)
BuildRequires:  pkgconfig(dvdread)
%if 0%{?fedora} > 44
# Keep the older nv-codec-headers for compatibility with older cards.
BuildRequires:  nv-codec-headers13.0
%else
BuildRequires:  pkgconfig(ffnvcodec)
%endif
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(frei0r)
BuildRequires:  pkgconfig(fribidi)
BuildRequires:  pkgconfig(gl)
BuildRequires:  pkgconfig(gnutls)
BuildRequires:  pkgconfig(harfbuzz)
BuildRequires:  pkgconfig(libilbc)
BuildRequires:  pkgconfig(jack)
BuildRequires:  pkgconfig(lc3) >= 1.1.0
BuildRequires:  pkgconfig(lcms2) >= 2.13
BuildRequires:  pkgconfig(libaribcaption) >= 1.1.1
BuildRequires:  pkgconfig(libass)
BuildRequires:  pkgconfig(libbluray)
BuildRequires:  pkgconfig(libbs2b)
BuildRequires:  pkgconfig(libcdio)
BuildRequires:  pkgconfig(libcdio_paranoia)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libjxl) >= 0.7.0
BuildRequires:  pkgconfig(libmodplug)
BuildRequires:  pkgconfig(libopenjp2)
BuildRequires:  pkgconfig(libopenmpt)
BuildRequires:  pkgconfig(libplacebo) >= 4.192.0
BuildRequires:  pkgconfig(libpulse)
BuildRequires:  pkgconfig(libqrencode)
BuildRequires:  pkgconfig(librabbitmq)
BuildRequires:  pkgconfig(librist)
BuildRequires:  pkgconfig(librsvg-2.0)
BuildRequires:  pkgconfig(libssh)
BuildRequires:  pkgconfig(libv4l2)
BuildRequires:  pkgconfig(libva)
BuildRequires:  pkgconfig(libva-drm)
BuildRequires:  pkgconfig(libva-x11)
BuildRequires:  pkgconfig(libwebp)
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(libzmq)
BuildRequires:  pkgconfig(lilv-0)
BuildRequires:  pkgconfig(lv2)
BuildRequires:  pkgconfig(oapv)
BuildRequires:  pkgconfig(ogg)
BuildRequires:  pkgconfig(openal)
BuildRequires:  pkgconfig(opencore-amrnb)
BuildRequires:  pkgconfig(OpenCL)
BuildRequires:  pkgconfig(openh264)
BuildRequires:  pkgconfig(opus)
BuildRequires:  pkgconfig(rav1e)
BuildRequires:  pkgconfig(rubberband)
BuildRequires:  pkgconfig(sdl2)
BuildRequires:  pkgconfig(smbclient)
BuildRequires:  pkgconfig(snappy)
BuildRequires:  pkgconfig(soxr)
BuildRequires:  pkgconfig(speex)
BuildRequires:  pkgconfig(srt)
BuildRequires:  pkgconfig(SvtAv1Enc) >= 0.9.0
BuildRequires:  pkgconfig(tesseract)
BuildRequires:  pkgconfig(theora)
BuildRequires:  pkgconfig(twolame)
BuildRequires:  pkgconfig(vdpau)
BuildRequires:  pkgconfig(vidstab)
BuildRequires:  pkgconfig(vorbis)
BuildRequires:  pkgconfig(vo-amrwbenc)
BuildRequires:  pkgconfig(vpx)
BuildRequires:  pkgconfig(vulkan) >= 1.3.255
BuildRequires:  pkgconfig(wavpack)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xcb-render)
BuildRequires:  pkgconfig(xcb-shape)
BuildRequires:  pkgconfig(xcb-shm)
BuildRequires:  pkgconfig(xcb-xfixes)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xext)
BuildRequires:  pkgconfig(xv)
BuildRequires:  pkgconfig(zimg)
BuildRequires:  pkgconfig(zlib)
BuildRequires:  pkgconfig(zvbi-0.2)
BuildRequires:  pkgconfig(libavc1394)
BuildRequires:  pkgconfig(libdc1394-2)
BuildRequires:  pkgconfig(libiec61883)
BuildRequires:  pkgconfig(xevdb)
BuildRequires:  pkgconfig(xeveb)
BuildRequires:  xvidcore-devel

%ifarch x86_64
BuildRequires:  pkgconfig(libvmaf)
BuildRequires:  pkgconfig(vpl) >= 2.6
%endif

%if %{with fusion}
BuildRequires:  pkgconfig(libvvenc)
BuildRequires:  pkgconfig(x264)
BuildRequires:  pkgconfig(x265)
%endif

%if %{with nonfree}
BuildRequires:  pkgconfig(fdk-aac)
BuildRequires:  faac-devel
%endif

Requires:       %{name}-libs%{?_isa} = %{version}-%{release}
# Take over Fedora's ffmpeg-free and RPM Fusion's ffmpeg main packages.
Provides:       ffmpeg-free = %{version}-%{release}
Obsoletes:      ffmpeg-free < %{version}-%{release}
Provides:       ffmpeg = %{version}-%{release}
Obsoletes:      ffmpeg < %{version}-%{release}

%description
FFmpeg is a leading multimedia framework, able to decode, encode, transcode,
mux, demux, stream, filter and play pretty much anything that humans and
machines have created.

This package is built from FFmpeg git master with the GPL components enabled.
It is a development snapshot, not an official Fedora or RPM Fusion build.

%package libs
Summary:        FFmpeg shared libraries
License:        GPL-3.0-or-later
# Take over Fedora's per-library runtime packages and RPM Fusion's libs.
Provides:       ffmpeg-libs = %{version}-%{release}
Obsoletes:      ffmpeg-libs < %{version}-%{release}
Provides:       libavcodec-free = %{version}-%{release}
Obsoletes:      libavcodec-free < %{version}-%{release}
Provides:       libavdevice-free = %{version}-%{release}
Obsoletes:      libavdevice-free < %{version}-%{release}
Provides:       libavfilter-free = %{version}-%{release}
Obsoletes:      libavfilter-free < %{version}-%{release}
Provides:       libavformat-free = %{version}-%{release}
Obsoletes:      libavformat-free < %{version}-%{release}
Provides:       libavutil-free = %{version}-%{release}
Obsoletes:      libavutil-free < %{version}-%{release}
Provides:       libswresample-free = %{version}-%{release}
Obsoletes:      libswresample-free < %{version}-%{release}
Provides:       libswscale-free = %{version}-%{release}
Obsoletes:      libswscale-free < %{version}-%{release}

%description libs
This package contains the FFmpeg shared libraries: libavcodec, libavdevice,
libavfilter, libavformat, libavutil, libswresample and libswscale.

%package devel
Summary:        Development files for FFmpeg
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}
Requires:       pkgconfig
Provides:       ffmpeg-devel = %{version}-%{release}
Obsoletes:      ffmpeg-devel < %{version}-%{release}
Provides:       ffmpeg-free-devel = %{version}-%{release}
Obsoletes:      ffmpeg-free-devel < %{version}-%{release}
Provides:       libavcodec-free-devel = %{version}-%{release}
Obsoletes:      libavcodec-free-devel < %{version}-%{release}
Provides:       libavdevice-free-devel = %{version}-%{release}
Obsoletes:      libavdevice-free-devel < %{version}-%{release}
Provides:       libavfilter-free-devel = %{version}-%{release}
Obsoletes:      libavfilter-free-devel < %{version}-%{release}
Provides:       libavformat-free-devel = %{version}-%{release}
Obsoletes:      libavformat-free-devel < %{version}-%{release}
Provides:       libavutil-free-devel = %{version}-%{release}
Obsoletes:      libavutil-free-devel < %{version}-%{release}
Provides:       libswresample-free-devel = %{version}-%{release}
Obsoletes:      libswresample-free-devel < %{version}-%{release}
Provides:       libswscale-free-devel = %{version}-%{release}
Obsoletes:      libswscale-free-devel < %{version}-%{release}

%description devel
This package contains the FFmpeg headers, pkg-config files and unversioned
shared library links needed to build applications against this FFmpeg.

%prep
%autosetup -n FFmpeg-%{commit}

%build
# FFmpeg's configure is not autoconf-generated, so the configure macro cannot be used.
# External libraries are auto-detected by default; the BuildRequires above
# make sure they are present.
./configure \
    --prefix=%{_prefix} \
    --bindir=%{_bindir} \
    --datadir=%{_datadir}/ffmpeg \
    --docdir=%{_docdir}/ffmpeg \
    --incdir=%{_includedir}/ffmpeg \
    --libdir=%{_libdir} \
    --shlibdir=%{_libdir} \
    --mandir=%{_mandir} \
    --disable-static \
    --enable-shared \
    --enable-pic \
    --enable-gpl \
    --enable-version3 \
%if %{with fusion}
    --enable-libvvenc \
    --enable-libx264 \
    --enable-libx265 \
%endif
%if %{with nonfree}
    --enable-libfaac \
    --enable-libfdk-aac \
    --enable-nonfree \
%endif
    --disable-htmlpages \
    --disable-stripping \
    --enable-amf \
    --enable-alsa \
    --enable-avcodec \
    --enable-avdevice \
    --enable-avfilter \
    --enable-avformat \
    --enable-bzlib \
    --enable-cuvid \
    --enable-frei0r \
    --enable-gcrypt \
    --enable-gmp \
    --enable-gnutls \
    --enable-gray \
    --enable-iconv \
    --enable-ladspa \
    --enable-lcms2 \
    --enable-libaom \
    --enable-libaribb24 \
    --enable-libaribcaption \
    --enable-libass \
    --enable-libbluray \
    --enable-libbs2b \
    --enable-libcaca \
    --enable-libcdio \
    --enable-libcodec2 \
    --enable-libdav1d \
    --enable-libdc1394 \
    --enable-libdrm \
    --enable-libdvdnav \
    --enable-libdvdread \
    --enable-libflite \
    --enable-libfontconfig \
    --enable-libfreetype \
    --enable-libfribidi \
    --enable-libgme \
    --enable-libgsm \
    --enable-libharfbuzz \
    --enable-libiec61883 \
    --enable-libilbc \
    --enable-libjack \
    --enable-libjxl \
    --enable-libklvanc \
    --enable-liblc3 \
    --enable-libmodplug \
    --enable-libmp3lame \
    --enable-libmysofa \
    --enable-liboapv \
    --enable-libopencore-amrnb \
    --enable-libopencore-amrwb \
    --enable-libopenh264 \
    --enable-libopenjpeg \
    --enable-libopenmpt \
    --enable-libopus \
    --enable-libplacebo \
    --enable-libpulse \
    --enable-libqrencode \
    --enable-librabbitmq \
    --enable-librav1e \
    --enable-librist \
    --enable-librsvg \
    --enable-librubberband \
    --enable-libsmbclient \
    --enable-libsnappy \
    --enable-libsoxr \
    --enable-libspeex \
    --enable-libsrt \
    --enable-libssh \
    --enable-libsvtav1 \
    --enable-libtesseract \
    --enable-libtheora \
    --enable-libtwolame \
    --enable-libv4l2 \
    --enable-libvidstab \
    --enable-libvorbis \
    --enable-libvo-amrwbenc \
    --enable-libvpx \
    --enable-libwavpack \
    --enable-libwebp \
    --enable-libxcb \
    --enable-libxcb-shape \
    --enable-libxcb-shm \
    --enable-libxcb-xfixes \
    --enable-libxeveb \
    --enable-libxevdb \
    --enable-libxml2 \
    --enable-libxvid \
%ifarch x86_64
    --enable-libvpl \
    --enable-libvmaf \
%endif
    --enable-libzimg \
    --enable-libzmq \
    --enable-libzvbi \
    --enable-lv2 \
    --enable-lzma \
    --enable-nvdec \
    --enable-nvenc \
    --enable-openal \
    --enable-opencl \
    --enable-pthreads \
    --enable-sdl2 \
    --enable-swresample \
    --enable-swscale \
    --enable-v4l2-m2m \
    --enable-vaapi \
    --enable-vdpau \
    --enable-vulkan \
    --enable-xlib \
    --enable-zlib \
    --disable-chromaprint \
    --disable-cuda-nvcc \
    --disable-libdavs2 \
    --disable-liblensfun \
    --disable-libnpp \
    --disable-libopencv \
    --disable-libquirc \
    --disable-libshine \
    --disable-libtensorflow \
    --disable-vapoursynth \
    --disable-libtorch \
    --disable-libuavs3d \
    --disable-libxavs \
    --disable-libxavs2 \
    --disable-openssl \
    --optflags="%{optflags}" \
    --extra-cflags="%{optflags}" \
    --extra-cxxflags="%{optflags}" \
    --extra-ldflags="%{?__global_ldflags}"
# FATE/tests are not built or run for nightly builds.
%make_build
%make_build documentation

%install
%make_install

%files
%license COPYING.GPLv3
%doc README.md
%{_bindir}/ffmpeg
%{_bindir}/ffplay
%{_bindir}/ffprobe
%{_mandir}/man1/ff*.1*
%dir %{_datadir}/ffmpeg
%{_datadir}/ffmpeg/*

%files libs
%license COPYING.GPLv3
%license LICENSE.md
%{_libdir}/libavcodec.so.*
%{_libdir}/libavdevice.so.*
%{_libdir}/libavfilter.so.*
%{_libdir}/libavformat.so.*
%{_libdir}/libavutil.so.*
%{_libdir}/libswresample.so.*
%{_libdir}/libswscale.so.*

%files devel
%{_includedir}/ffmpeg/libavcodec
%{_includedir}/ffmpeg/libavdevice
%{_includedir}/ffmpeg/libavfilter
%{_includedir}/ffmpeg/libavformat
%{_includedir}/ffmpeg/libavutil
%{_includedir}/ffmpeg/libswresample
%{_includedir}/ffmpeg/libswscale
%{_libdir}/libav*.so
%{_libdir}/libsw*.so
%{_libdir}/pkgconfig/libav*.pc
%{_libdir}/pkgconfig/libsw*.pc
