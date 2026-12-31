# Design-er chhobi onujayi ja baki (31 Dec 2026)
Chhobi-r nombor dhore. Kaj shesh hole [x]. ISO shudhu user bolle.

## A. Taskbar ar desktop
- [ ] 103, 104, 106: calendar-er shathe notification list, Clear all, Do not disturb
- [ ] 103-106: Start search-e file, setting ar local site khoja
- [ ] 107: shob window-er chhobi, desktop-er naam deya ar notun desktop jog
- [ ] 108: desktop right click-e New submenu ar Paste
- [x] 109: taskbar-e window preview
- [ ] 109: "needs you" chinho, recent folder
- [ ] 110: alada chhoto popup: Wi-Fi list, Bluetooth, volume (output ar app dhore), battery, keyboard, server, USB
## B. Developer
- [x] Developer profile 15 ta (Devz Corner > Environments, ar Installer-e internet thakle)
- [x] 201-207-er Flutter ar Node (nvm)
- [x] Mailpit (Devz Corner ar installer)
- [ ] 201-207: ek shathe koyekta PHP, HTTPS, Laravel installer
- [ ] 208: VS Code-er devzOS theme
- [ ] 210-212: phpMyAdmin-er devzOS theme
## C. App
- [ ] 305: Software-e app-er chhobi ar "login-e chalu hobe"
- [ ] 307: Text Editor-er nijer toolbar
- [ ] 308: screen-er video record
- [ ] 311: Playlist
- [ ] 312: ISO Maker (ISO-r shathe)
- [ ] 313: disk bhore jacche, app atke geche, port byasto, Wi-Fi nije connect - ei dialog gulo
## D. Settings
- [ ] 401 Hotspot | 404 mic level, system sound | 405 battery saver-e server thamano
- [ ] 407 taskbar-er jayga, lukano | 408 Start list/full screen, recent app | 409 app dhore notification, lock screen-e
- [ ] 412 user-er chhobi, guest, developer access | 413 ditiyo bhasha, currency, spelling | 415 clipboard history
- [ ] 417 printer queue, option, share | 418 notun version-er khobor | 419 location ityadi
## E. Boot, login, installer
- [x] 501, 502, 503, 505, 709: boot menu, start screen, Recovery (code; asol boot-e dekha baki)
- [x] 601-614: installer notun kore. Disk: Erase everything (auto, recommended), Install alongside (auto, khali jayga lage), Custom
- [ ] 504 boot details (Esc chaple Debian-er shada lekha ashe)
- [ ] Install alongside: Windows partition nijei chhoto kora
- [ ] 703 session bachai, on-screen keyboard, guest | 704 lock screen-e notification | 708 "save hoyni" shotorko | 710 light login

## Shudhu alochona (user bolle banano hobe)
- [ ] Devzos Connect: phone ar PC, prothom pair Wi-Fi-te, pore internet thaklei

## Ekhono porikkha hoyni
- [ ] Boro tool puro namiye: Flutter, Android Studio, Android SDK, PyTorch, Rust, .NET, Arduino, Blender, Wireshark
- [ ] Laptop restart: boot screen, login, keyring-e SSH password save
- [ ] Software "Get" (password lage, user nije)
- [ ] Notun boot menu, Recovery ar installer VM-e ar laptop-e (engine shudhu nokol command diye dekha)
- [ ] Installer: Windows-er pashe, partition bachai, purono BIOS, install kora system asole chalu kora
- [ ] SSH hosts: key diye login, onno computer-er server
- [ ] Files-e drag and drop, USB; Photos theke wallpaper ar favourite; web kit remove

## ISO-r age laptop theke shorate hobe
- [ ] Shob developer package (Apache, MariaDB, PHP, phpMyAdmin, Composer, Git, PostgreSQL, Python tools, Terraform, Bruno) ar /etc/devzos/devkit, firstboot
- [ ] Home-er tool: ~/.nvm, ~/.venvs, ~/Notebooks, pipx, Godot, ~/.config/devzos/env
- [ ] Bruno ar HashiCorp-er source file (/etc/apt/sources.list.d, /etc/apt/keyrings)

## Update system
- [x] .deb package (packaging/), laptop-e install, update, uninstall test
- [x] Code: signed repo (packaging/make-repo.sh), Release workflow, package-e thikana ar key, testing ar stable
- [ ] User: public repo `devzos-desktop-packages`, key, secret, Pages (packaging/RELEASE.md), tarpor prothom release
- [ ] Taskbar-e update prompt ar "ki notun"
- [x] License: GPL-3.0-or-later (font Figtree: OFL)
- [x] installer/map.png notun kore aaka (Natural Earth, public domain)

## ISO
- [x] iso/build-iso.sh: khali Debian 13 + devzos-desktop package, laptop-er kichu dhoke na. 1.0.0 = 1.1 GB (2026-12-31), Ventoy pendrive-e
- [ ] Live boot: UEFI, Secure Boot, purano BIOS, Ventoy
- [ ] ISO theke asol install, tarpor prothom boot
- [ ] Browser ISO-te dewa hobe kina (firefox-esr 80 MB) - user bolbe
