# devzOS Desktop

A light, clean and developer friendly desktop on Debian 13, IceWM and systemd.

- `base.sh`: base packages on a plain Debian 13
- `packaging/`: makes `devzos-desktop_VERSION_amd64.deb` (`packaging/build.sh`, on Debian 13); the version and what is new are in `packaging/changelog`
- `install-ui.sh`: for developers, builds this folder and installs it
- `installer/`: the graphical installer
- `ui/profiles.conf`, `ui/software.conf`: developer environments and the tools in them
- `BAKI.md`: what is still to do
