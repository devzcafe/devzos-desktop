#!/bin/bash
# For developers: builds the package from this folder and installs it.  sudo bash install-ui.sh [user]
cd "$(dirname "$(readlink -f "$0")")" || exit 1; [ "$(id -u)" = 0 ] || { echo "Run with sudo"; exit 1; }
U=${1:-$SUDO_USER}; export DEBIAN_FRONTEND=noninteractive
need=$(cat packaging/build-tools)
dpkg -s $need >/dev/null 2>&1 || apt-get -y -qq --no-install-recommends install $need >/dev/null || { echo "FAILED: build tools"; exit 1; }
runuser -u "$U" -- packaging/build.sh "$(sed -n '1s/.*(\(.*\)).*/\1/p' packaging/changelog)~dev$(date +%Y%m%d%H%M%S)" || { echo "FAILED: build, nothing changed"; exit 1; }
apt-get -y -q --allow-downgrades --no-install-recommends -o Dpkg::Options::=--force-confnew install ./build/*.deb && echo "UI-FINISHED failed=0" || echo "UI-FINISHED failed=1"
