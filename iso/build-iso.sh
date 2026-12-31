#!/bin/bash
# Makes the live and install ISO from an EMPTY Debian 13 and the devzos-desktop package, never from the computer it runs on.
#   sudo iso/build-iso.sh FILE.deb OUT_DIR      needs: mmdebstrap squashfs-tools xorriso mtools dosfstools grub-common grub-pc-bin
set -eo pipefail; [ "$(id -u)" = 0 ] || { echo "Run with sudo"; exit 1; }
H=$(dirname "$(readlink -f "$0")"); DEB=$(readlink -f "$1"); O=$(readlink -f "$2"); W=$O/work; T=$W/root; I=$W/iso; export LC_ALL=C PATH=/usr/sbin:/usr/bin:/sbin:/bin DEBIAN_FRONTEND=noninteractive; umask 022
V=$(dpkg-deb -f "$DEB" Version); [ -d "$O" ] || exit 1
P(){ echo "$1 ${*:2}" > $O/progress; echo "== $1% ${*:2}"; }
off(){ for m in var/cache/apt/archives dev/pts dev proc sys; do mountpoint -q $T/$m && umount -l $T/$m; done; true; }
trap 'r=$?; off; [ $r = 0 ] || echo "FAILED at: $(cat $O/progress)" | tee $O/progress' EXIT
off; for m in $(awk -v t=$T '$2 ~ "^"t {print 1}' /proc/mounts); do echo "Something is still mounted in $T"; exit 1; done
rm -rf --one-file-system $W; mkdir -p $W $I/{live,boot/grub,EFI/BOOT,.disk}
in_(){ chroot $T /usr/bin/env -i PATH=$PATH LC_ALL=C DEBIAN_FRONTEND=noninteractive HOME=/root "$@"; }
P 2 "Empty Debian"; M=http://deb.debian.org/debian
mmdebstrap --variant=minbase --include=ca-certificates trixie $T $M > $O/debian.log 2>&1 || { tail -40 $O/debian.log; exit 1; }
printf 'Types: deb\nURIs: %s\nSuites: trixie trixie-updates\nComponents: main non-free-firmware\nSigned-By: /usr/share/keyrings/debian-archive-keyring.gpg\n\nTypes: deb\nURIs: http://security.debian.org/debian-security\nSuites: trixie-security\nComponents: main non-free-firmware\nSigned-By: /usr/share/keyrings/debian-archive-keyring.gpg\n' $M > $T/etc/apt/sources.list.d/debian.sources; rm -f $T/etc/apt/sources.list
P 8 "Package lists"; mount --bind /dev $T/dev; mount -t devpts devpts $T/dev/pts; mount -t proc proc $T/proc; mount -t sysfs -o ro sys $T/sys; mkdir -p $T/var/cache/apt/archives; mount --bind /var/cache/apt/archives $T/var/cache/apt/archives
printf '#!/bin/sh\nexit 101\n' > $T/usr/sbin/policy-rc.d; chmod 755 $T/usr/sbin/policy-rc.d; cp /etc/resolv.conf $T/etc/resolv.conf; echo devzos > $T/etc/hostname; printf '127.0.0.1\tlocalhost\n127.0.1.1\tdevzos\n::1\tlocalhost ip6-localhost ip6-loopback\n' > $T/etc/hosts
in_ apt-get update -qq; cp "$DEB" $T/tmp/devzos-desktop.deb; L=$(sed 's/#.*//' $H/packages)
A="apt-get -y -q --no-install-recommends -o Dpkg::Use-Pty=0"
P 10 "Downloading programs"; m=$(in_ $A --print-uris install $L /tmp/devzos-desktop.deb | awk "/^'http/{s+=\$3}END{print int(s/1e6)}"); z=$(du -sm /var/cache/apt/archives | cut -f1)
in_ $A -d install $L /tmp/devzos-desktop.deb > $O/apt.log 2>&1 & a=$!; while kill -0 $a 2>/dev/null; do d=$(($(du -sm /var/cache/apt/archives | cut -f1)-z)); [ $m -gt 0 ] && echo "$((10 + 15*(d<m?d:m)/m)) Downloading, $d of $m MB" > $O/progress; sleep 1; done; wait $a || { tail -15 $O/apt.log; exit 1; }
n=$(in_ $A -s install $L /tmp/devzos-desktop.deb | grep -c ^Inst); c=0; P 25 "Installing $n programs"
in_ $A install $L /tmp/devzos-desktop.deb > $O/apt.log 2>&1 & a=$!; while kill -0 $a 2>/dev/null; do c=$(grep -c '^Setting up' $O/apt.log || true); u=$(grep -c '^Unpacking' $O/apt.log || true); echo "$((25 + 30*(c+u)/(2*n))) Installing programs, $c of $n" > $O/progress; sleep 1; done; wait $a || { tail -15 $O/apt.log; exit 1; }
P 56 "Settings"
printf 'en_US.UTF-8 UTF-8\nbn_BD UTF-8\n' | while read -r l; do sed -i "s/^# *\($l\)/\1/" $T/etc/locale.gen; done; in_ locale-gen >/dev/null; echo LANG=en_US.UTF-8 > $T/etc/default/locale
printf 'XKBMODEL="pc105"\nXKBLAYOUT="us"\nXKBVARIANT=""\nXKBOPTIONS=""\nBACKSPACE="guess"\n' > $T/etc/default/keyboard; printf 'ALGO=zstd\nPERCENT=50\nPRIORITY=100\n' > $T/etc/default/zramswap
in_ systemctl enable -q lightdm NetworkManager bluetooth zramswap systemd-timesyncd devzos-live.service; in_ systemctl set-default -q graphical.target; in_ passwd -ql root
P 58 "Start-up files"; in_ update-initramfs -u 2>&1 | grep -iE "error|fail" || true
# the memory test is only on the USB drive, not in the system
in_ sh -c 'cd /tmp && apt-get -q download memtest86+ && dpkg-deb -x memtest86+_*.deb mt' >/dev/null; for x in bin efi; do cp $T/tmp/mt/boot/memtest86+x64.$x $W/memtest.$x; done
# ---- the installer must be there and able to open
for f in usr/bin/devz-installer usr/libexec/devz-install-run usr/libexec/devz-live usr/share/devzos/devzos-installer.desktop usr/share/devzos/stage.css usr/bin/gio; do [ -s $T/$f ] || { echo "Missing in the image: $f"; exit 1; }; done
for c in $(sed -n "s/^lack = .* in '\([^']*\)'.*/\1/p" $H/../installer/devz-install-run) grub-install update-grub update-initramfs locale-gen useradd chpasswd os-prober efibootmgr nmcli setxkbmap pkexec; do in_ sh -c "command -v $c" >/dev/null || { echo "Missing program in the image: $c"; exit 1; }; done
in_ python3 -I -c 'import gi; gi.require_version("Gtk","3.0"); from gi.repository import GdkPixbuf; GdkPixbuf.Pixbuf.new_from_file("/usr/share/devzos/glyphs/logo.svg")'
# ---- nothing of this work stays inside
in_ apt-get clean 2>/dev/null & umount $T/var/cache/apt/archives; wait || true; off
rm -rf $T/var/lib/apt/lists/* $T/tmp/* $T/var/tmp/* $T/run/* $T/var/log/{apt,*.log} $T/var/cache/debconf/*-old $T/usr/sbin/policy-rc.d $T/etc/resolv.conf $T/root/.[a-z]*_history $T/var/lib/systemd/random-seed $T/etc/ssh/ssh_host_* $T/var/lib/dbus/machine-id; mkdir -p $T/var/lib/apt/lists/partial $T/var/log/apt; : > $T/etc/machine-id
in_ dpkg-query -W > $O/packages.txt; cp $T/boot/vmlinuz-* $I/live/vmlinuz; cp $T/boot/initrd.img-* $I/live/initrd
P 60 "Compressing"; mksquashfs $T $I/live/filesystem.squashfs -comp zstd -Xcompression-level 15 -b 512K -noappend -no-xattrs -percentage 2>/dev/null | tr '\r' '\n' | while read -r x; do case $x in ''|*[!0-9]*) ;; *) echo "$((60 + x*34/100)) Compressing, $x%" > $O/progress;; esac; done
[ -s $I/live/filesystem.squashfs ]; du -sx --block-size=1 $T | cut -f1 > $I/live/filesystem.size
P 95 "Boot menu"; echo "devzOS $V amd64" > $I/.disk/info; G=$I/boot/grub; cp -r $T/usr/share/devzos/boot/theme $G/theme; cp -r $T/usr/lib/grub/i386-pc $G/; mkdir -p $G/x86_64-efi; cp $T/usr/lib/grub/x86_64-efi/*.{mod,lst} $G/x86_64-efi/; cp $T/usr/share/grub/unicode.pf2 $G/; mv $G/theme/usb.txt $G/theme/theme.txt; mv $W/memtest.{bin,efi} $I/boot/; cp $H/grub.cfg $G/grub.cfg
printf 'search --no-floppy --set=root --file /live/filesystem.squashfs\nset prefix=($root)/boot/grub\nconfigfile ($root)/boot/grub/grub.cfg\n' > $W/early.cfg
# old BIOS: "normal", not "configfile", or GRUB never learns which file has the command linux
sed 's/^configfile/normal/' $W/early.cfg > $W/early-bios.cfg
grub-mkimage -d $T/usr/lib/grub/i386-pc -O i386-pc-eltorito -p /boot/grub -c $W/early-bios.cfg -o $G/bios.img biosdisk iso9660 part_msdos part_gpt search search_fs_file configfile normal
E=$W/efi.img; cp $T/usr/lib/shim/shimx64.efi.signed $I/EFI/BOOT/BOOTX64.EFI; cp $T/usr/lib/shim/mmx64.efi.signed $I/EFI/BOOT/mmx64.efi; cp $T/usr/lib/grub/x86_64-efi-signed/gcdx64.efi.signed $I/EFI/BOOT/grubx64.efi; cp $W/early.cfg $I/EFI/BOOT/grub.cfg
truncate -s 12M $E; mkfs.vfat -n DEVZOS_EFI $E >/dev/null; mmd -i $E ::/EFI ::/EFI/BOOT ::/EFI/debian; mcopy -i $E $I/EFI/BOOT/* ::/EFI/BOOT/; mcopy -i $E $W/early.cfg ::/EFI/debian/grub.cfg
F=$O/devzos-$V-amd64.iso; P 97 "Writing the ISO"
xorriso -as mkisofs -quiet -iso-level 3 -V DEVZOS -J -joliet-long -R -o $F -b boot/grub/bios.img -no-emul-boot -boot-load-size 4 -boot-info-table --grub2-boot-info --grub2-mbr $T/usr/lib/grub/i386-pc/boot_hybrid.img -partition_offset 16 -append_partition 2 0xef $E -eltorito-alt-boot -e --interval:appended_partition_2:all:: -no-emul-boot $I
(cd $O; sha256sum ${F##*/} > ${F##*/}.sha256); P 100 "Ready: $(du -h $F | cut -f1)"
