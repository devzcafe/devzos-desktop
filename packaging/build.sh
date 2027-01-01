#!/bin/bash
# Makes devzos-desktop_VERSION_amd64.deb in build/. Run it on Debian 13, without sudo.   packaging/build.sh [version]
set -eo pipefail; cd "$(dirname "$(readlink -f "$0")")/.."; export LC_ALL=C; umask 022
V=${1:-$(sed -n '1s/.*(\(.*\)).*/\1/p' packaging/changelog)}; O=$PWD/build; R=$O/root; D=$R/usr/share/devzos; rm -rf "$O"; mkdir -p $R/DEBIAN $D/keys $D/localhost $R/usr/{bin,libexec}
export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-$(date -d "$(sed -n 's/^ -- .*>  //p' packaging/changelog | head -1)" +%s)}
i(){ install -Dm"$1" -t "$R/$2" "${@:3}"; }
cc_(){ gcc -O2 -Wall -Wextra -Wno-deprecated-declarations -Wno-cast-function-type -Wno-misleading-indentation -s -o "$1" "$2" $(pkg-config --cflags --libs ${@:3}) -lm; }
# ---- programs
cc_ $R/usr/libexec/devz-shell shell/devz-shell.c gtk+-3.0 gio-unix-2.0 libwnck-3.0 libpulse libpulse-mainloop-glib xi xscrnsaver x11 & a=$!
cc_ $R/usr/bin/devz-terminal terminal/devz-terminal.c vte-2.91 gtk+-3.0 & b=$!
cc_ $R/usr/libexec/devz-greeter login/devz-greeter.c gtk+-3.0 liblightdm-gobject-1 x11 & c=$!
cc_ $R/usr/libexec/devz-auth login/devz-auth.c gtk+-3.0 gio-unix-2.0 & d=$!
wait $a; wait $b; wait $c; wait $d
for f in ui/devz ui/devz-*; do case $f in *-admin|*-apply|*-mkkeyring|*-env) i 755 usr/libexec $f;; *) i 755 usr/bin $f;; esac; done
i 755 usr/libexec terminal/devz-hosts terminal/devz-askpass login/devz-greeter-run installer/devz-install-run installer/devz-live installer/devz-recovery; i 755 usr/bin installer/devz-installer
i 644 usr/lib/python3/dist-packages ui/devzui.py ui/devzart.py ui/devzgit.py; i 644 usr/share/polkit-1/actions ui/org.devzos.admin.policy; i 644 usr/lib/systemd/system installer/devzos-firstboot.service installer/devzos-live.service installer/devzos-recovery.service installer/devzos-recovery.target
i 644 usr/share/applications ui/*.desktop terminal/devzos-terminal.desktop; install -m644 ui/devzos-devcenter.desktop.in $D/devzos-devcenter.desktop; cp $D/devzos-devcenter.desktop $R/usr/share/applications/
# ---- look
cp -r assets/glyphs assets/glyphs-light assets/thumbs assets/devzos-*.png ui/colors-*.css ui/ui.css ui/stage.css shell/shell.css shell/apps.conf terminal/terminal.css login/greeter.css login/auth.css ui/software.conf ui/profiles.conf installer/map.png installer/devzos-installer.desktop home/dunstrc $D/
python3 make-sounds.py $D/sounds; cp ui/localhost/* $D/localhost/; cp ui/keys/bruno.asc $D/keys/; mkdir -p $R/usr/share/icons; cp -r assets/icons/devzOS $R/usr/share/icons/
i 644 usr/share/icewm/themes/devzOS assets/icewm/*; i 644 usr/share/icewm/themes/devzOS-light assets/icewm-light/*; i 644 usr/share/fonts/truetype/devzos fonts/*.ttf; i 644 usr/share/gtksourceview-4/styles gtk/styles/*.xml
for v in dark:devzOS:gtk-contained-dark light:devzOS-light:gtk-contained; do IFS=: read -r c t f <<< "$v"; T=$R/usr/share/themes/$t; mkdir -p $T/gtk-3.0
  { echo "@import url(\"resource:///org/gtk/libgtk/theme/Adwaita/$f.css\");"; cat ui/colors-$c.css gtk/gtk.css; } > $T/gtk-3.0/gtk.css; printf '[Desktop Entry]\nType=X-GNOME-Metatheme\nName=%s\n[X-GNOME-Metatheme]\nGtkTheme=%s\nIconTheme=devzOS\n' $t $t > $T/index.theme; done
# ---- what every user starts with. A file of the same name in ~/.icewm wins
i 644 etc/X11/icewm home/preferences home/keys home/winoptions; i 755 etc/X11/icewm home/startup; echo 'Theme="devzOS/default.theme"' > $R/etc/X11/icewm/theme; printf 'GTK_IM_MODULE=ibus\nQT_IM_MODULE=ibus\nXMODIFIERS=@im=ibus\n# Chrome, VS Code and Claude keep passwords in GNOME Keyring only when they see a desktop they know\nGNOME_DESKTOP_SESSION_ID=devzos\n' > $R/etc/X11/icewm/env
i 644 etc/profile.d home/devzos-env.sh; install -m644 home/bash-devzos.sh $R/etc/profile.d/devzos-prompt.sh; i 644 etc/xdg/xfce4/xfconf/xfce-perchannel-xml gtk/xfconf/ristretto.xml; i 644 etc/dconf/db/local.d packaging/files/50-devzos packaging/files/60-devzos-apps
# ---- where devzOS gets its own updates. Without a key there is no source: apt would only complain about it
if [ -s packaging/devzos-archive.asc ]; then i 644 usr/share/keyrings packaging/devzos-archive.asc; i 644 etc/apt/sources.list.d packaging/files/devzos.sources; i 644 etc/apt/apt.conf.d packaging/files/52devzos-upgrades; else echo "NOTE: no packaging/devzos-archive.asc, so this package gets no updates by itself"; fi
# ---- system settings, below what the administrator writes in /etc
s(){ mkdir -p "$R/$(dirname "$1")"; printf "$2" > "$R/$1"; }
s usr/lib/systemd/logind.conf.d/50-devzos.conf '[Login]\nHandlePowerKey=ignore\n'; s usr/lib/systemd/journald.conf.d/50-devzos.conf '[Journal]\nSystemMaxUse=50M\n'; s usr/lib/sysctl.d/60-devzos.conf 'vm.swappiness=100\nvm.page-cluster=0\n'
# the watcher that lets a running upgrade finish before the computer goes off takes 18 MB, so it runs only during an upgrade
s usr/lib/systemd/system/unattended-upgrades.service.d/50-devzos.conf '[Unit]\nConditionPathExists=/run/devzos-upgrading\n'
s usr/lib/systemd/system/apt-daily-upgrade.service.d/50-devzos.conf '[Service]\nExecStartPre=-/usr/bin/touch /run/devzos-upgrading\nExecStartPre=-/usr/bin/systemctl --no-block start unattended-upgrades.service\nExecStopPost=-/usr/bin/rm -f /run/devzos-upgrading\nExecStopPost=-/usr/bin/systemctl --no-block stop unattended-upgrades.service\n'
s usr/share/lightdm/lightdm.conf.d/50-devzos.conf '[Seat:*]\ngreeter-session=devz-greeter\nuser-session=icewm-session\ngreeter-hide-users=false\n'; s usr/share/xgreeters/devz-greeter.desktop '[Desktop Entry]\nName=devzOS login\nExec=/usr/libexec/devz-greeter-run\nType=Application\n'
# ---- boot: kept in /usr/share, put in place by postinst
G=usr/share/devzos/boot; i 644 $G/theme boot/grub/*.*; i 755 $G boot/grub-part; i 644 $G boot/menu.py; i 644 $G/theme/icons boot/grub/icons/*.png; i 644 usr/share/plymouth/themes/devzos boot/plymouth/*; i 644 etc/default/grub.d packaging/files/devzos.cfg
mkf(){ grub-mkfont -s "$1" -n "$2" -o "$R/$G/theme/$3.pf2" "$4"; }; mkf 16 Devz r16 fonts/Figtree-Regular.ttf; mkf 16 'Devz Semi' b16 fonts/Figtree-SemiBold.ttf; mkf 15 Devz r15 fonts/Figtree-Regular.ttf; mkf 16 'Devz Mono' m16 "$(fc-match -f '%{file}' 'JetBrains Mono:style=Regular')"
# ---- papers and control files
mkdir -p $R/usr/share/doc/devzos-desktop; gzip -9n < packaging/changelog > $R/usr/share/doc/devzos-desktop/changelog.gz
{ printf 'devzOS Desktop, Copyright 2026 DevzCafe\n\nThis is free software: you can redistribute it and/or modify it under the terms of the\nGNU General Public License as published by the Free Software Foundation, either version 3\nof the License, or (at your option) any later version. It comes without any warranty.\nThe full text is in /usr/share/common-licenses/GPL-3. The name devzOS and its logo are not\npart of this license.\n\nSource: https://github.com/devzcafe/devzos-desktop\n\nThe font Figtree (/usr/share/fonts/truetype/devzos and the GRUB fonts):\n\n'; cat fonts/OFL.txt; } > $R/usr/share/doc/devzos-desktop/copyright
install -m755 packaging/{preinst,postinst,prerm,postrm} $R/DEBIAN/; (cd $R; find etc -type f | sort | sed 's,^,/,' > DEBIAN/conffiles; find usr -type f -print0 | sort -z | xargs -0 md5sum > DEBIAN/md5sums)
mkdir -p $O/s/debian; printf 'Source: devzos-desktop\n\nPackage: devzos-desktop\nArchitecture: any\n' > $O/s/debian/control
L=$(cd $O/s; dpkg-shlibdeps -O $R/usr/libexec/devz-shell $R/usr/libexec/devz-greeter $R/usr/libexec/devz-auth $R/usr/bin/devz-terminal | sed -n 's/^shlibs:Depends=//p')
sed "s/@VERSION@/$V/; s/@SIZE@/$(du -sk --exclude=DEBIAN $R | cut -f1)/; s/@LIBS@/$L/" packaging/control.in > $R/DEBIAN/control
find $R -exec touch -hd @$SOURCE_DATE_EPOCH {} +; dpkg-deb --root-owner-group -Zxz -b $R $O/devzos-desktop_${V}_amd64.deb
