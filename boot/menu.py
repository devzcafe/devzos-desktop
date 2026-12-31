#!/usr/bin/python3 -I
# Makes the lines of the GRUB menu as in design 502: devzOS | older kernel | Recovery mode | other systems | UEFI settings.   menu.py NAME FILE [ICON_DIR]
# Prints nothing and fails when the text is not as expected; the caller then keeps Debian's own.
import os, re, sys
name, src = sys.argv[1:3]; ICONS = sys.argv[3] if len(sys.argv) > 3 else '/boot/grub/themes/devzos/icons'
RECOVERY = 'quiet splash loglevel=3 vt.global_cursor_default=0 systemd.unit=devzos-recovery.target'

def picture(kind, words, base):
    "the picture of a line, with the grey words at its right; without them the plain one stays"
    try:
        import cairo, gi
        gi.require_version('Pango', '1.0'); gi.require_version('PangoCairo', '1.0')
        from gi.repository import Pango, PangoCairo
        s = cairo.ImageSurface.create_from_png(f'/usr/share/devzos/boot/theme/icons/{base}.png'); c = cairo.Context(s); l = PangoCairo.create_layout(c); d = Pango.FontDescription('Figtree'); d.set_weight(500); d.set_absolute_size(13.5 * Pango.SCALE)
        l.set_font_description(d); l.set_text(words, -1); c.move_to(526 - l.get_size()[0] / Pango.SCALE, 17 - l.get_baseline() / Pango.SCALE); c.set_source_rgb(.765, .8, .867); PangoCairo.show_layout(c, l); s.write_to_png(f'{ICONS}/{kind}.png'); return kind
    except Exception as e: print('devzOS menu picture:', e, file=sys.stderr); return base

def blocks(lines, indent=''):
    "[(kind, title, lines)]; kind is None for text outside the entries"
    r, i = [], 0
    while i < len(lines):
        m = re.match(indent + r"(menuentry|submenu) '([^']*)'", lines[i])
        if not m: r.append((None, '', [lines[i]])); i += 1; continue
        j = next(k for k in range(i + 1, len(lines)) if lines[k].rstrip() == indent + '}'); r.append((m[1], m[2], lines[i:j + 1])); i = j + 1
    return r
def entry(b, title, kind):
    "the same entry with another title and picture. GRUB takes the first class that has a picture"
    return [re.sub(r"^\s*menuentry '[^']*'", lambda _: f"menuentry '{title}' --class {kind}", b[0], count=1)] + b[1:]

lines = open(src).read().split('\n'); out = []
if name == '10_linux':
    top = blocks(lines); inner = [b for k, _, ls in top if k == 'submenu' for b in blocks(ls[1:-1], '\t') if b[0]] or [b for b in top if b[0] == 'menuentry']
    ver = lambda t: (re.search(r'with Linux ([^ ]+)', t) or [None, ''])[1]; rec = [b for b in inner if 'recovery mode' in b[1]]; nor = [b for b in inner if 'recovery mode' not in b[1]]
    first = next(b for b in top if b[0] == 'menuentry'); newest = ver(nor[0][1]) if nor else ''; old = [b for b in nor if ver(b[1]) != newest]
    for k, _, ls in top:
        if k is None: out += ls
    while out and not out[-1]: out.pop()
    out += entry(first[2], 'devzOS', picture('dz-main-v', newest, 'dz-main') if newest else 'dz-main')
    if old: out += entry(old[0][2], 'devzOS, older kernel', picture('dz-old-v', ver(old[0][1]), 'dz-old'))
    if rec: out += [re.sub(r'\bsingle\b', RECOVERY, l) if re.match(r'\s*linux\s', l) else l for l in entry(rec[0][2], 'Recovery mode', 'dz-recovery')]
    if len(old) > 1: out += ["submenu 'More kernels' --class dz-more {"] + [l for b in old[1:] for l in entry(b[2], 'devzOS, kernel ' + ver(b[1]), 'dz-old')] + ['}']
elif name == '30_os-prober':
    n = 0
    for k, t, ls in blocks(lines):
        m = re.fullmatch(r'(.*?) \(on (/dev/[^)]+)\)', t)
        if k == 'menuentry' and m: n += 1; base = 'dz-windows' if 'windows' in t.lower() else 'dz-other'; out += entry(ls, m[1], picture(f'dz-os{n}', m[2], base))
        elif k == 'submenu': out += [ls[0].replace('submenu ', 'submenu ', 1).rstrip()[:-1] + '--class dz-more {'] + ls[1:]
        else: out += ls
elif name == '30_uefi-firmware': out = [re.sub(r"menuentry '[^']*'", "menuentry 'UEFI settings' --class dz-uefi", l) for l in lines]
else: sys.exit(1)
print('\n'.join(out).rstrip('\n'))
