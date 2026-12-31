#!/bin/bash
# Installs the package on an EMPTY Debian 13 (a container, never a computer in use), checks it and removes it.   test-install.sh FILE.deb
[ -f /.dockerenv ] || [ -n "$CI" ] || { echo "Only for a container"; exit 1; }
export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8; bad=0; ok(){ if "${@:2}"; then echo "ok    $1"; else echo "WRONG $1"; bad=1; fi; }; none(){ [ -z "$1" ] || { echo "$1"; false; }; }
apt-get update -qq; apt-get -y -qq -o Dpkg::Use-Pty=0 --no-install-recommends install "$(readlink -f "$1")" >/tmp/log 2>&1; ok "install" [ $? = 0 ] || { tail -40 /tmp/log; exit 1; }
grep -iE "devzos-desktop: |warning: |error" /tmp/log | head
ok "package database" none "$(dpkg --audit)"; ok "files as shipped" none "$(dpkg -V devzos-desktop)"
ok "programs find their libraries" none "$(ldd /usr/libexec/devz-shell /usr/libexec/devz-greeter /usr/libexec/devz-auth /usr/bin/devz-terminal | grep 'not found')"
for m in gi cairo mutagen; do ok "python $m" python3 -I -c "import $m"; done
ok "python GTK" python3 -I -c 'import gi; gi.require_version("Gtk","3.0"); gi.require_version("Secret","1"); from gi.repository import Gtk, Secret, Gio, GdkPixbuf'
for c in icewm-session lightdm dunst xss-lock xsettingsd nft sshfs brightnessctl wpctl nmcli ibus-daemon; do ok "has $c" test -n "$(PATH=$PATH:/usr/sbin:/sbin type -P $c)"; done
ok "sound profiles for laptop microphones" test -d /usr/share/alsa/ucm2/Intel/sof-hda-dsp; ok "terminal" [ "$(readlink -f /usr/bin/x-terminal-emulator)" = /usr/bin/devz-terminal ]; ok "login screen" grep -q devz-greeter /usr/share/lightdm/lightdm.conf.d/50-devzos.conf; ok "font" grep -q Figtree <(fc-list)
ok "updates of devzOS come by themselves" test "$(apt-config dump | grep -cE 'Origins-Pattern.*origin=devzOS|^APT::Periodic::Unattended-Upgrade "1"')" = 2
ok "no web server or developer tools" none "$(dpkg-query -W -f '${db:Status-Abbrev} ${Package}\n' apache2 mariadb-server php8.4-fpm nodejs git gcc 2>/dev/null | grep ^ii)"
apt-get -y -qq -o Dpkg::Use-Pty=0 purge devzos-desktop >/tmp/log 2>&1; ok "remove" [ $? = 0 ] || tail -20 /tmp/log
ok "nothing left behind" none "$(find /usr /etc /var/lib/devzos /boot -name '*devz*' -not -path '/usr/share/doc/*' 2>/dev/null; dpkg-divert --list | grep devzos)"
echo "packages: $(dpkg-query -W | wc -l)"; [ $bad = 0 ] && echo "ALL GOOD"; exit $bad
