%global LIBVER  2.1.0

Name:           gpm
Version:        1.20.7
Release:        1%{?dist}
Summary:        Console mouse support daemon and utilities
Summary(ru):    Демон и утилиты поддержки мыши в текстовом режиме

License:        GPL-2.0-or-later AND LicenseRef-OFSFDL
URL:            https://www.nico.schottelius.org/software/gpm/
Source0:        https://anduin.linuxfromscratch.org/BLFS/gpm/gpm-1.20.7.tar.bz2
Source1:        gpm.service

Patch0:         https://github.com/telmich/gpm/compare/1.20.7...e82d1a653ca94aa4ed12441424da6ce780b1e530.diff
Patch1:         https://src.fedoraproject.org/rpms/gpm/raw/rawhide/f/gpm-1.20.6-multilib.patch
Patch2:         https://src.fedoraproject.org/rpms/gpm/raw/rawhide/f/gpm-1.20.1-lib-silent.patch
Patch3:         https://src.fedoraproject.org/rpms/gpm/raw/rawhide/f/gpm-1.20.5-close-fds.patch
Patch4:         https://src.fedoraproject.org/rpms/gpm/raw/rawhide/f/gpm-1.20.1-weak-wgetch.patch
Patch5:         https://src.fedoraproject.org/rpms/gpm/raw/rawhide/f/gpm-1.20.7-rhbz-668480-gpm-types-7-manpage-fixes.patch
Patch6:         https://src.fedoraproject.org/rpms/gpm/raw/rawhide/f/0001-src-daemon-remove-obvious-use-of-unitialized-data.patch
Patch7:         https://src.fedoraproject.org/rpms/gpm/raw/rawhide/f/0002-src-daemon-reindent-switch-statement-to-avoid-compil.patch
Patch8:         https://src.fedoraproject.org/rpms/gpm/raw/rawhide/f/0003-configure-drop-broken-configure-code.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  bison
BuildRequires:  gawk
BuildRequires:  libcap-ng-devel
BuildRequires:  libtool
BuildRequires:  make
BuildRequires:  ncurses-devel
BuildRequires:  sed
BuildRequires:  systemd-rpm-macros
BuildRequires:  texinfo

Suggests:       linuxconsoletools

Requires:       %{name}-libs = %{version}-%{release}

%description
GPM (General Purpose Mouse) is a daemon providing mouse support in Linux text
consoles. It enables mouse usage in terminal applications and editors, supports
multiple mouse types and protocols, and also provides helper utilities.

%description -l ru
GPM (General Purpose Mouse) — демон, обеспечивающий поддержку мыши в текстовой
консоли Linux. Он позволяет использовать мышь в терминальных приложениях и
редакторах, поддерживает различные типы мышей и протоколы, а также включает
вспомогательные утилиты.

%package        libs
Summary:        GPM mouse management libraries
Summary(ru):    Библиотеки для управления мышью GPM

%description -n %{name}-libs
Runtime shared libraries for console mouse support. This subpackage contains
the shared libgpm library used by other programs.

%description -l ru -n %{name}-libs
Разделяемые библиотеки для поддержки мыши в консоли. Подпакет содержит libgpm,
которую используют другие программы.

%package        devel
Summary:        Development files for GPM
Summary(ru):    Файлы разработки для GPM
Requires:       %{name} = %{version}-%{release}
Requires:       %{name}-libs = %{version}-%{release}

%description -n %{name}-devel
Header files and development symlinks for building applications against the
GPM library.

%description -l ru -n %{name}-devel
Заголовочные файлы и ссылки для разработки, необходимые для сборки приложений,
использующих библиотеку GPM.

%package        static
Summary:        Static libraries for GPM
Summary(ru):    Статические библиотеки для GPM
Requires:       %{name} = %{version}-%{release}

%description -n %{name}-static
Static libgpm library for applications that want to link against GPM
statically.

%description -l ru -n %{name}-static
Статическая библиотека libgpm для приложений, которым требуется статическая
линковка с GPM.

%prep
%autosetup -p1

%build
export CFLAGS="$CFLAGS -std=gnu17 -Wno-unused-result -Wno-sign-compare -Wno-pointer-sign"
./autogen.sh
%configure
%make_build

%install
%make_install

# RU: В исходном spec используются явные chmod/ln для SONAME; сохраняем порядок и результат.
# EN: The original spec uses explicit chmod/ln for SONAME; keep the same order and outcome.
chmod 0755 %{buildroot}%{_libdir}/libgpm.so.%{LIBVER}
ln -sf libgpm.so.%{LIBVER} %{buildroot}%{_libdir}/libgpm.so

rm -f %{buildroot}%{_datadir}/emacs/site-lisp/t-mouse.el

%ifnarch s390 s390x
install -d %{buildroot}%{_sysconfdir}
install -d %{buildroot}%{_unitdir}
install -m 0644 conf/gpm-* %{buildroot}%{_sysconfdir}
install -m 0644 %{SOURCE1} %{buildroot}%{_unitdir}/gpm.service
rm -rf %{buildroot}%{_initrddir}
%else
rm -rf %{buildroot}%{_sbindir}
rm -rf %{buildroot}%{_bindir}
rm -rf %{buildroot}%{_mandir}
%endif

%post
%ifnarch s390 s390x
%systemd_post gpm.service
%endif

%preun
%ifnarch s390 s390x
%systemd_preun gpm.service
%endif

%postun
%ifnarch s390 s390x
%systemd_postun_with_restart gpm.service
%endif

%post -n %{name}-libs -p /sbin/ldconfig
%postun -n %{name}-libs -p /sbin/ldconfig

%files
%doc COPYING README TODO
%doc doc/README* doc/FAQ doc/Announce doc/changelog
%{_infodir}/*
%ifnarch s390 s390x
%config(noreplace) %{_sysconfdir}/gpm-*
%{_unitdir}/gpm.service
%{_bindir}/*
%if "%{_sbindir}" != "%{_bindir}"
%{_sbindir}/*
%endif
%{_mandir}/man?/*
%endif

%files -n %{name}-libs
%attr(0755,root,root) %{_libdir}/libgpm.so.*

%files -n %{name}-devel
%{_includedir}/*
%attr(0755,root,root) %{_libdir}/libgpm.so

%files -n %{name}-static
%{_libdir}/libgpm.a

%changelog
* Fri Jan 09 2026 NiceOS Team <niceos@ncsgp.ru> - 1.20.7-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
