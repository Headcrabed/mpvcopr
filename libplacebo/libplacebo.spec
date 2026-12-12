# Nightly snapshot packaging for libplacebo git master.
#
# Versioning: <upstream version>^<UTC date>git<short commit>
# Example: 7.415.0^20261212git4111c32
#
# The values below are only fallbacks for standalone/offline builds.
# build-srpm.sh overrides them with --define 'commit ...' / 'upver ...'.

%{!?upver:%global upver 7.415.0}
%{!?commit:%global commit 4111c329c9470493badec000110c818536445fc4}
%{!?commitdate:%global commitdate 20261212}
%{!?rel:%global rel 1}
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global pkgname libplacebo

Name:           libplacebo-git
Version:        %{upver}^%{commitdate}git%{shortcommit}
Release:        %{rel}%{?dist}
Summary:        Reusable library for GPU-accelerated video/image rendering primitives

License:        LGPL-2.0-or-later
URL:            https://github.com/haasn/libplacebo
Source0:        %{url}/archive/%{commit}/%{pkgname}-%{commit}.tar.gz

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  meson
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

# Do NOT obsolete Fedora's libplacebo: this snapshot has a different soname
# (libplacebo.so.415 vs the distro's libplacebo.so.360), so both runtime
# libraries can coexist.  Fedora's ffmpeg/libavfilter still link against the
# distro soname, while mpv-git links against this one.

%description
libplacebo is essentially the core rendering algorithms and ideas of
mpv turned into a library. This grew out of an interest to accomplish
the following goals:

- Clean up mpv's internal API and make it reusable for other projects.
- Provide a standard library of useful GPU-accelerated image processing
  primitives based on GLSL, so projects like VLC or Firefox can use them
  without incurring a heavy dependency on `libmpv`.
- Rewrite core parts of mpv's GPU-accelerated video renderer on top of
  redesigned abstractions.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%prep
%autosetup -n %{pkgname}-%{commit}

%build
%meson \
  -Dd3d11=disabled \
  -Ddemos=false \
  -Dtests=false \
  -Dunwind=disabled
%meson_build

%install
%meson_install

%files
%license LICENSE
%doc README.md
# Use a wildcard instead of a hard-coded .so.387: upstream bumps the
# ABI version on master.
%{_libdir}/libplacebo.so.*

%files devel
%{_includedir}/libplacebo/
%{_libdir}/libplacebo.so
%{_libdir}/pkgconfig/libplacebo.pc
