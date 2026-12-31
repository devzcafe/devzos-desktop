# Pictures of folders and files for devzOS Files. They are drawn from a few shapes, so they are sharp at every size.
import re
from gi.repository import GdkPixbuf, Gio, GLib
# back, front above, front below, sign
TONE = {'blue': ('#3f6fbd', '#aecbfb', '#5b8ade', '#274a86'), 'amber': ('#93692a', '#f5d59f', '#d3a050', '#6a4711'), 'sea': ('#317f81', '#a8dcd9', '#4c9fa1', '#195557'), 'violet': ('#6355ad', '#cbc2f7', '#8574d0', '#43378c'), 'red': ('#a8505a', '#f0b4ba', '#c9656f', '#7a2c36')}
INK = {True: {'blue': '#7ea6f0', 'amber': '#e2b466', 'sea': '#6cc0bd', 'violet': '#a99bea', 'red': '#e88791'}, False: {'blue': '#3a68b8', 'amber': '#93692a', 'sea': '#2b7577', 'violet': '#6355ad', 'red': '#a8505a'}}  # line glyphs in colour: on dark, on light
def pix(svg, w, h): return GdkPixbuf.Pixbuf.new_from_stream_at_scale(Gio.MemoryInputStream.new_from_bytes(GLib.Bytes.new(svg.encode())), max(int(w), 1), max(int(h), 1), True, None)
def sign(data, g, colour):
    "the lines of a glyph in another colour"
    try: t = open(f'{data}/glyphs/{g}.svg', encoding='utf-8').read()
    except OSError: return ''
    return re.sub(r'^.*?<svg[^>]*>|</svg>\s*$', '', t, flags=re.S).replace('#dfe6f3', colour)
def line(data, g, colour, px): return pix(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="{px}" height="{px}">{sign(data, g, colour)}</svg>', px, px)
def folder(data, tone, g, w):
    a, b, c, ink = TONE[tone]; mark = f'<g transform="translate(33.500 33) scale(.875)">{sign(data, g, ink)}</g>' if g else ''
    return pix(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 88 66" width="88" height="66"><defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient><clipPath id="k"><path d="M7 21.500H81Q88 21.500 87.300 28.500L84 58Q83.200 65 76 65H12Q4.800 65 4 58L.7 28.500Q0 21.500 7 21.500z"/></clipPath></defs>
<path d="M3.500 44V8Q3.500 1 10.500 1H29Q33 1 35 4L37.500 8H77.500Q84.500 8 84.500 15V44z" fill="{a}"/><path d="M14 40 16.500 9.500Q16.800 6.500 19.800 6.700L71 10.500Q74 10.700 73.800 13.700L72 40z" fill="#cfd8ea"/><path d="M9 42V17Q9 13.500 12.500 13.500H76Q79.500 13.500 79.500 17V42z" fill="#f7f9fd"/>
<g clip-path="url(#k)"><path d="M0 20H88V66H0z" fill="url(#f)"/><path d="M0 47Q24 45 44 36T88 27V20H0z" fill="#fff" opacity=".16"/><path d="M0 21.500H88V22.700H0z" fill="#fff" opacity=".55"/></g>{mark}</svg>''', w, w * .75)
def page(tone, word, w, dark=True):
    "a sheet with a folded corner; word: the kind of file, or empty"
    a = TONE[tone][0]; n = len(word); size = 11.5 if n < 4 else 10.5 if n == 4 else 8.8; edge = '' if dark else ' stroke="#d5dcea" stroke-width="1"'; word = GLib.markup_escape_text(word)
    tag = f'<rect x="9" y="39" width="42" height="21" rx="5" fill="{a}"/><text x="30" y="{49.5 + size * .36:.1f}" text-anchor="middle" font-family="Figtree" font-weight="700" font-size="{size}" fill="#fff">{word}</text>' if word else '<path d="M10 36H46M10 46H46M10 56H32" stroke="#c9d2e3" stroke-width="3" stroke-linecap="round"/>'
    return pix(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 74" width="60" height="74"><path d="M6 1H40L59 20V68Q59 73 54 73H6Q1 73 1 68V6Q1 1 6 1z" fill="#f7f9fd"{edge}/><path d="M40 1 59 20H44Q40 20 40 16z" fill="{a}"/><path d="M10 18H30M10 27H36" stroke="#c9d2e3" stroke-width="3" stroke-linecap="round"/>{tag}</svg>', w, w * 74 / 60)
KIND = {'amber': 'zip tar gz tgz xz txz bz2 7z rar zst iso img deb rpm jar mp4 mkv webm avi mov m4v', 'sea': 'xls xlsx ods csv tsv sh bash py rb pl sql db', 'violet': 'php js ts jsx tsx vue css scss html htm xml json yaml yml toml c h cpp cc hpp ino rs go java kt mp3 ogg opus flac wav m4a aac', 'red': 'pdf ppt pptx odp ps', 'blue': 'md txt doc docx odt rtf log conf ini cfg png jpg jpeg gif svg webp ttf otf'}
KIND = {e: t for t, l in KIND.items() for e in l.split()}
def kind(name):
    "(colour, word) for a file name"
    e = name.rsplit('.', 1)[1].lower() if '.' in name[1:] else ''
    return (KIND.get(e, 'blue'), e.upper()) if e and len(e) <= 5 and e.isalnum() and not (len(e) > 3 and e not in KIND) else ('blue', '')
