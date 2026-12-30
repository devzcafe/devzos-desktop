#!/bin/bash
# devzOS step 3: login, lock, GRUB and boot screens.   sudo bash install-login.sh          put them in
#                                                      sudo bash install-login.sh --undo   back to Debian's own
cd "$(dirname "$(readlink -f "$0")")" || exit 1; [ "$(id -u)" = 0 ] || { echo "Run with sudo"; exit 1; }
export LC_ALL=C PATH=/usr/sbin:/usr/bin:/sbin:/bin; bad=0; no() { echo "FAILED: $*"; bad=$((bad+1)); }; B=/var/backups/devzos; mkdir -p $B; P=/usr/share/plymouth/themes/devzos
if [ "$1" = --undo ]; then
  rm -f /etc/lightdm/lightdm.conf.d/50-devzos.conf /etc/default/grub.d/devzos.cfg; plymouth-set-default-theme details; dpkg-divert --list /etc/grub.d/10_linux | grep -q . && { rm -f /etc/grub.d/10_linux; dpkg-divert --quiet --local --rename --remove /etc/grub.d/10_linux; }
  update-initramfs -u && update-grub 2>&1 | tail -1; echo "LOGIN-UNDONE failed=$bad"; exit; fi
gcc -O2 -Wall -Wextra -Wno-deprecated-declarations -Wno-misleading-indentation -s -o /tmp/devz-greeter.new login/devz-greeter.c $(pkg-config --cflags --libs gtk+-3.0 liblightdm-gobject-1 x11) || { echo "Build failed, nothing changed"; exit 1; }
install -m755 /tmp/devz-greeter.new /usr/libexec/devz-greeter; rm -f /tmp/devz-greeter.new; install -m755 login/devz-greeter-run /usr/libexec/devz-greeter-run; install -Dm644 login/greeter.css /usr/share/devzos/greeter.css
printf '[Desktop Entry]\nName=devzOS login\nExec=/usr/libexec/devz-greeter-run\nType=Application\n' > /usr/share/xgreeters/devz-greeter.desktop
mkdir -p /etc/lightdm/lightdm.conf.d; printf '[Seat:*]\ngreeter-session=devz-greeter\nuser-session=icewm-session\ngreeter-hide-users=false\n' > /etc/lightdm/lightdm.conf.d/50-devzos.conf
# GRUB
[ -f $B/grub.cfg ] || cp -p /boot/grub/grub.cfg $B/grub.cfg; T=/boot/grub/themes/devzos; mkdir -p $T /etc/default/grub.d /usr/share/devzos/grub; cp boot/grub/* $T/
grub-mkfont -s 20 -n Devz -o $T/f20.pf2 fonts/Figtree-Medium.ttf && grub-mkfont -s 16 -n Devz -o $T/f16.pf2 fonts/Figtree-Regular.ttf && grub-mkfont -s 16 -n "Devz Mono" -o $T/m16.pf2 "$(fc-match -f '%{file}' 'JetBrains Mono:style=Regular')" || no "GRUB fonts"
printf 'GRUB_DISTRIBUTOR=devzOS\nGRUB_TIMEOUT=3\nGRUB_CMDLINE_LINUX_DEFAULT="quiet splash loglevel=3 vt.global_cursor_default=0"\nGRUB_GFXMODE=auto\nGRUB_GFXPAYLOAD_LINUX=keep\nGRUB_THEME=/boot/grub/themes/devzos/theme.txt\n' > /etc/default/grub.d/devzos.cfg
if ! dpkg-divert --list /etc/grub.d/10_linux | grep -q .; then dpkg-divert --quiet --local --rename --divert /usr/share/devzos/grub/10_linux --add /etc/grub.d/10_linux || no "GRUB names"; fi; [ -x /usr/share/devzos/grub/10_linux ] && install -m755 boot/10_linux /etc/grub.d/10_linux || no "GRUB menu maker"
# boot screen
mkdir -p $P; cp boot/plymouth/* $P/; chmod 644 $P/*; plymouth-set-default-theme devzos || no "boot screen"; update-initramfs -u 2>&1 | grep -iE "error|warn|fail"
update-grub >/tmp/ug.log 2>&1 || { no update-grub; cat /tmp/ug.log; }; grub-script-check /boot/grub/grub.cfg && grep -q "^menuentry 'devzOS'" /boot/grub/grub.cfg && grep -q "vmlinuz" /boot/grub/grub.cfg || { no "the new boot menu; the old one is put back"; cp -p $B/grub.cfg /boot/grub/grub.cfg; }
echo "LOGIN-FINISHED failed=$bad"
