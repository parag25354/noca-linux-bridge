Name: noca-linux-bridge
Version: 0.1.0
Release: 1%{?dist}
Summary: Monitor sharing checks and an isolated NOCA fixture
License: Apache-2.0 AND CC0-1.0
Source0: %{name}-%{version}.tar.gz
BuildArch: noarch
Requires: python3 >= 3.11
Requires: python3-pyside6, python3-gobject, python3-pillow, python3-gstreamer1
Requires: xdg-desktop-portal, pipewire-gstreamer, gstreamer1-plugins-base, gstreamer1-plugins-good
Recommends: xorg-x11-server-Xvfb, python3-xlib
%global debug_package %{nil}
%global __brp_python_bytecompile %{nil}
%description
Monitor selection through desktop portals, local diagnostics and a disposable
controller check. The optional NOCA controller is supplied separately.
%prep
%setup -q
%install
sh packaging/stage.sh "%{buildroot}"
%files
/usr/bin/noca-bridge
/usr/bin/noca-linux-bridge
/usr/share/noca-linux-bridge
/usr/share/applications/*.desktop
/usr/share/icons/hicolor/scalable/apps/*.svg
/usr/share/metainfo/*.xml
