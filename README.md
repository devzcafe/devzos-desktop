# devzOS Desktop

A light, clean and developer friendly desktop on Debian 13, IceWM and systemd.

- `base.sh`: base packages on a plain Debian 13
- `packaging/`: makes `devzos-desktop_VERSION_amd64.deb` (`packaging/build.sh`, on Debian 13); the version and what is new are in `packaging/changelog`
- `install-ui.sh`: for developers, builds this folder and installs it
- `installer/`: the graphical installer
- `ui/profiles.conf`, `ui/software.conf`: developer environments and the tools in them
- `BAKI.md`: what is still to do

## License

Copyright 2026 DevzCafe

devzOS Desktop is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version. It comes without any warranty. The full text is in [LICENSE](LICENSE).

Not covered by it:

- The font Figtree in `fonts/`: SIL Open Font License 1.1, see `fonts/OFL.txt`
- The world map in the installer: made with [Natural Earth](https://www.naturalearthdata.com), public domain. `installer/make-map.py` draws it
- The name devzOS and the devzOS logo. You may use and change the code, but give a changed system its own name and logo
- Names and marks of other programs, such as Chrome, Firefox and VS Code. They belong to their owners and are only used to show which program is meant
