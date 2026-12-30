#!/bin/bash
# devzOS step 1: the plain desktop on a minimal Debian 13.
#   bash base.sh --check       show what would be installed, change nothing
#   sudo bash base.sh          do it
#   sudo bash base.sh --wifi-back   give Wi-Fi back to the old Debian setup
export LC_ALL=C DEBIAN_FRONTEND=noninteractive PATH=/usr/sbin:/usr/bin:/sbin:/bin; bad=0; no() { echo "FAILED: $*"; bad=$((bad+1)); }
B=/var/backups/devzos; I=/etc/network/interfaces; NMC=/etc/NetworkManager/system-connections/devzos-wifi.nmconnection
DESK="xserver-xorg-core xserver-xorg-input-libinput x11-xserver-utils x11-utils xinit xauth xdotool wmctrl scrot xclip icewm lightdm lightdm-gtk-greeter libgl1-mesa-dri"
SYS="network-manager wpasupplicant pipewire pipewire-pulse pipewire-alsa wireplumber libspa-0.2-bluetooth bluez pulseaudio-utils alsa-utils dunst lxpolkit gnome-keyring libpam-gnome-keyring xdg-utils xdg-user-dirs xdg-desktop-portal-gtk gvfs udisks2 upower brightnessctl zram-tools intel-microcode ca-certificates curl"
LANGS="ibus ibus-avro ibus-gtk3 fonts-noto-core fonts-jetbrains-mono dconf-cli"
APPS="libvte-2.91-0 mousepad ristretto atril mpv file-roller"
INST="parted dosfstools cryptsetup cryptsetup-initramfs grub-pc-bin rsync plymouth-label" # for the installer: encrypted disks and old PCs without UEFI
APT="apt-get -o APT::Install-Recommends=false -o DPkg::Lock::Timeout=120"
if [ "$1" = --check ]; then
  s=$($APT -s install $DESK $SYS $LANGS $APPS $INST 2>&1); grep ^E: <<<"$s"; echo "new packages: $(grep -c ^Inst <<<"$s")  removed: $(grep -c ^Remv <<<"$s")"; grep ^Remv <<<"$s"
  echo "wrong for a light system: $(grep -oE "^Inst (gnome-shell|plasma[^ ]*|libreoffice[^ ]*|xfce4-panel|exim4[^ ]*|gdm3|sddm|apache2[^ ]*|mariadb[^ ]*|snapd|packagekit) " <<<"$s" | tr '\n' ' ')"; exit; fi
[ "$(id -u)" = 0 ] || { echo "Run with: sudo bash $0"; exit 1; }
if [ "$1" = --wifi-back ]; then [ -f $B/interfaces ] || { echo "Nothing to give back"; exit 1; }; cp -p $B/interfaces $I && rm -f $NMC && echo "WIFI-BACK done, restart now"; exit; fi
mkdir -p $B; chmod 700 $B
apt-get update -qq || no "package lists"
$APT -y install $DESK $SYS $LANGS $APPS $INST || { echo "Install stopped, nothing else was changed"; exit 1; }

timedatectl set-timezone Asia/Dhaka || no "time zone"
hostnamectl set-hostname devzos && { grep -q "^127.0.1.1" /etc/hosts && sed -i 's/^127\.0\.1\.1.*/127.0.1.1\tdevzos/' /etc/hosts || printf '127.0.1.1\tdevzos\n' >> /etc/hosts; } || no "computer name"
printf 'ALGO=zstd\nPERCENT=50\nPRIORITY=100\n' > /etc/default/zramswap; systemctl enable -q zramswap || no zram
printf 'vm.swappiness=100\nvm.page-cluster=0\n' > /etc/sysctl.d/60-devzos.conf
mkdir -p /etc/systemd/journald.conf.d; printf '[Journal]\nSystemMaxUse=50M\n' > /etc/systemd/journald.conf.d/devzos.conf
systemctl enable -q lightdm NetworkManager bluetooth || no "services"; systemctl set-default -q graphical.target || no "graphical start"

# ---- Wi-Fi: hand the saved network to NetworkManager. It takes over at the next restart, so the connection stays now.
W=$(sed -nE 's/^ *iface +(wl[^ ]*) .*/\1/p' $I | head -1)
if [ -n "$W" ] && [ ! -f $NMC ]; then
  [ -f $B/interfaces ] || cp -p $I $B/interfaces
  python3 - "$I" "$NMC" <<'P' || no "Wi-Fi hand-over"
import os,re,subprocess,sys
src,dst=sys.argv[1:]; t=open(src).read()
g=lambda k:(re.search(r'^\s*'+k+r'\s+(.*?)\s*$',t,re.M) or [None,None])[1]
q=lambda v:v[1:-1] if v and len(v)>1 and v[0]==v[-1]=='"' else v
ssid=q(g('wpa-ssid') or g('wireless-essid')); psk=q(g('wpa-psk'))
if not ssid: sys.exit("no network name found")
c=["nmcli","--offline","connection","add","type","wifi","con-name","devzos-wifi","ssid",ssid]
if psk: c+=["wifi-sec.key-mgmt","wpa-psk","wifi-sec.psk",psk]
r=subprocess.run(c,capture_output=True,text=True)
if r.returncode or "[wifi]" not in r.stdout: sys.exit("nmcli refused")
fd=os.open(dst,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600); os.write(fd,r.stdout.encode()); os.close(fd)
P
  if [ -s $NMC ]; then sed -i -E "/^ *(auto|allow-hotplug) +$W/d; /^ *iface +$W /,/^( *(auto|allow-|iface|source)|$)/{/^ *(auto|allow-|iface +lo|source)/!d}" $I; grep -q "$W" $I && { cp -p $B/interfaces $I; rm -f $NMC; no "Wi-Fi file edit, put back"; } || echo "OK: Wi-Fi handed over, used after the restart"; fi
fi
dpkg --audit | grep -q . && no "package database"
echo "BASE-FINISHED failed=$bad"; [ $bad = 0 ] && echo "Now restart: sudo reboot"
