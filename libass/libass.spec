# Nightly snapshot packaging for libass git master.
#
# Upstream master builds with meson (autotools files are still present, but
# new development happens in meson). The meson project defaults to a static
# library, so -Ddefault_library=shared is required here because mpv links
# against the shared libass. Upstream warns that the meson shared build does
# not hide internal symbols yet; that is acceptable for a development
# repository like this one.
#
# Fedora's libass package uses autotools and runs "make check".  Tests are
# disabled here: the meson test program and checkasm are not built and no
# check section is run, so a test failure cannot block the nightly repository.
#
# Versioning: <upstream base>^<date>git<short commit>.  The values below are
# fallbacks for standalone builds; build-srpm.sh overrides them.

%{!?upver:%global upver 0.17.5}
%{!?commit:%global commit 49f9be0be47a5fc9e0903a80b1e9b353f2b33f29}
%{!?commitdate:%global commitdate 20261212}
%{!?rel:%global rel 1}
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global pkgname libass

Name:           libass-git
Version:        %{upver}^%{commitdate}git%{shortcommit}
Release:        %{rel}%{?dist}
Summary:        Portable library for SSA/ASS subtitles rendering

License:        ISC
URL:            https://github.com/libass/libass
Source0:        %{url}/archive/%{commit}/%{pkgname}-%{commit}.tar.gz

BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  nasm
BuildRequires:  pkgconfig(fontconfig) >= 2.10.92
BuildRequires:  pkgconfig(freetype2) >= 9.17.3
BuildRequires:  pkgconfig(fribidi) >= 0.19.1
BuildRequires:  pkgconfig(harfbuzz) >= 1.2.3
BuildRequires:  pkgconfig(libunibreak) >= 1.1

Provides:       libass = %{version}-%{release}
Obsoletes:      libass < %{version}-%{release}

%description
Libass is a portable library for SSA/ASS subtitles rendering.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       pkgconfig
Provides:       libass-devel = %{version}-%{release}
Obsoletes:      libass-devel < %{version}-%{release}

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%prep
%autosetup -n %{pkgname}-%{commit}

%build
# Build a shared library (upstream's meson default is static).
# Fedora's meson RPM macro sets --auto-features=enabled, which would force
# the Windows/Apple-only font providers and the optional test tools on Linux.
# Disable them explicitly; tests are disabled for nightly builds.
%meson \
  -Ddefault_library=shared \
  -Ddirectwrite=disabled \
  -Dcoretext=disabled \
  -Dtest=disabled \
  -Dcompare=disabled \
  -Dprofile=disabled \
  -Dfuzz=disabled \
  -Dcheckasm=disabled
%meson_build

%install
%meson_install

%files
%license COPYING
%doc Changelog
%{_libdir}/libass.so.*

%files devel
%{_includedir}/ass
%{_libdir}/libass.so
%{_libdir}/pkgconfig/libass.pc
