# Small shared kit for devzOS's own apps: window, side list, cards, rows, choices kept in settings.ini, and work done off the main thread.
import os, sys, re, subprocess, threading, configparser
os.environ['NO_AT_BRIDGE'] = '1'; os.environ['GDK_GL'] = 'disable'  # no 3D driver for plain windows
import gi
gi.require_version('Gtk', '3.0'); gi.require_version('Gdk', '3.0')
from gi.repository import Gtk, Gdk, GLib, Gio, GdkPixbuf, Pango
os.environ.pop('GDK_GL', None)  # what we start may use it
DATA = '/usr/share/devzos'; CONF = os.path.join(GLib.get_user_config_dir(), 'devzos'); INI = os.path.join(CONF, 'settings.ini')

class Conf:
    def __init__(s): s.load()
    def load(s):
        s.d = {}
        try:
            for l in open(INI, encoding='utf-8'):
                if '=' in l and l[0] not in '#[': k, v = l.rstrip('\n').split('=', 1); s.d[k.strip()] = v
        except OSError: pass
    def get(s, k, d=''): return s.d.get(k, d) or d
    def num(s, k, d=0):
        try: return int(float(s.get(k, d)))
        except ValueError: return d
    def set(s, *a, **kv):
        s.load(); s.d.update({k: str(v).replace('\n', ' ') for k, v in kv.items()}); os.makedirs(CONF, exist_ok=True)
        with open(INI + '.new', 'w', encoding='utf-8') as f: f.write('[devzos]\n' + ''.join(f'{k}={v}\n' for k, v in sorted(s.d.items())))
        os.replace(INI + '.new', INI)
        if a: later('apply:' + ' '.join(a), lambda: spawn('/usr/libexec/devz-apply', *a))
conf = Conf()
_names = None
def appname(i):
    "the devzOS name of a program (Files, Photos...)"
    global _names
    if _names is None: _names = configparser.ConfigParser(interpolation=None, strict=False); _names.optionxform = str; _names.read(DATA + '/apps.conf')
    k = (i.get_id() or '').removesuffix('.desktop'); return _names.get(k, 'Name', fallback=None) or i.get_display_name()
def is_dark():
    t = conf.get('theme', 'dark'); h = GLib.DateTime.new_now_local().get_hour(); return t == 'dark' or (t == 'auto' and (h >= 18 or h < 6))

# ---- running things
_wait = {}
def later(key, fn, ms=350):
    "run once, after the last of many quick calls (sliders)"
    if key in _wait: GLib.source_remove(_wait[key])
    def go(): _wait.pop(key, None); fn(); return False
    _wait[key] = GLib.timeout_add(ms, go)
def spawn(*a):
    try: subprocess.Popen(a, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError as e: print(e, file=sys.stderr)
def out(*a, inp=None, t=20):
    try: r = subprocess.run(a, input=inp, capture_output=True, text=True, timeout=t, env={**os.environ, 'LC_ALL': 'C.UTF-8'}, stdin=None if inp is not None else subprocess.DEVNULL); return r.returncode, r.stdout, r.stderr
    except (OSError, subprocess.TimeoutExpired) as e: return 127, '', str(e)
def text(*a, **k): return out(*a, **k)[1].strip()
def bg(work, done=None):
    def f():
        try: r = work()
        except Exception as e: print('devzOS:', repr(e), file=sys.stderr); r = None
        if done: GLib.idle_add(lambda: (done(r), False)[1])
    threading.Thread(target=f, daemon=True).start()
def admin(*a, inp=None, done=None, line=None):
    "one task as administrator; done(ok, message); line(text) gets the output while it runs"
    def work():
        try: p = subprocess.Popen(['pkexec', '/usr/libexec/devz-admin', *a], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
        except OSError as e: return False, str(e)
        if inp is not None: p.stdin.write(inp)
        p.stdin.close(); last = ''
        for l in p.stdout:
            l = l.rstrip()
            if l:
                last = l
                if line: GLib.idle_add(lambda l=l: (line(l), False)[1])
        c = p.wait(); return c == 0, 'Not changed: no password was given' if c in (126, 127) else last
    bg(work, lambda r: done and done(*(r or (False, 'Something went wrong'))))

# ---- widgets
def cls(w, *c):
    for x in c: w.get_style_context().add_class(x)
    return w
def on(w, name, yes): (w.get_style_context().add_class if yes else w.get_style_context().remove_class)(name)
def label(t='', *c, wrap=False, **p):
    l = Gtk.Label(label=t, xalign=0); cls(l, *c)
    if wrap: l.set_line_wrap(True); l.set_max_width_chars(70)
    else: l.set_ellipsize(Pango.EllipsizeMode.END)
    for k, v in p.items(): l.set_property(k, v)
    return l
def glyph(n, px=18, white=False):
    d = 'glyphs' if white or is_dark() else 'glyphs-light'
    try: return Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_size(f'{DATA}/{d}/{n}.svg', px, px))
    except GLib.Error: return Gtk.Image()
_badge = {}
def badge(n, colour='#2f6fed', px=20):
    b = Gtk.Box(valign=Gtk.Align.CENTER); b.add(glyph(n, px, True)); cls(b, 'badge'); p = Gtk.CssProvider(); p.load_from_data(f'* {{ background-color: {colour}; }}'.encode()); b.get_style_context().add_provider(p, 900); b._p = p; return b
def icon(name, px=32):
    i = Gtk.Image(); i.set_pixel_size(px)
    if isinstance(name, Gio.Icon): i.set_from_gicon(name, Gtk.IconSize.DND)
    else: i.set_from_icon_name(name, Gtk.IconSize.DND)
    return i
def box(v=False, gap=8, *kids, **p):
    b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL if v else Gtk.Orientation.HORIZONTAL, spacing=gap)
    for k in kids: b.pack_start(k, False, False, 0)
    for k, x in p.items(): b.set_property(k, x)
    return b
def button(t, fn=None, *c, g=None):
    b = Gtk.Button(valign=Gtk.Align.CENTER); cls(b, *c); h = box(False, 7, halign=Gtk.Align.CENTER)
    if g: h.add(glyph(g, 16, 'go' in c or 'red' in c))
    if t: h.add(Gtk.Label(label=t))
    b.add(h)
    if fn: b.connect('clicked', lambda *_: fn())
    return b
def latin(e): e.set_property('im-module', 'gtk-im-context-simple'); return e  # names and addresses: the Bangla keyboard stays out
def switch(val, fn):
    "fn(on) -> may return False to put the switch back"
    s = Gtk.Switch(active=bool(val), valign=Gtk.Align.CENTER); s._q = False
    def ch(*_):
        if not s._q: fn(s.get_active())
    s.connect('notify::active', ch)
    def quiet(v): s._q = True; s.set_active(bool(v)); s._q = False
    s.quiet = quiet; return s
def combo(items, cur, fn, w=190):
    "items: [(value, text)]"
    c = Gtk.ComboBoxText(valign=Gtk.Align.CENTER); c.set_size_request(w, -1); c.set_popup_fixed_width(False)
    for v, t in items: c.append(str(v), t)
    c.set_active_id(str(cur)); c.connect('changed', lambda *_: c.get_active_id() and fn(c.get_active_id())); return c
def slider(val, fn, lo=0, hi=100, w=230):
    s = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, lo, hi, 1); s.set_draw_value(False); s.set_size_request(w, -1); s.set_valign(Gtk.Align.CENTER); s.set_value(val); s.connect('value-changed', lambda *_: fn(int(s.get_value())))
    s.connect('scroll-event', lambda w, e: (Gtk.Widget.stop_emission_by_name(w, 'scroll-event'), False)[1]); return s
def row(title, sub=None, *right, g=None, lead=None):
    h = cls(Gtk.Box(spacing=12), 'rw')
    if g: h.pack_start(glyph(g, 19), False, False, 0)
    if lead: h.pack_start(lead, False, False, 0)
    v = box(True, 1, label(title), valign=Gtk.Align.CENTER); h.sub = label(sub or '', 'dim'); h.title = v.get_children()[0]
    v.pack_start(h.sub, False, False, 0); h.sub.set_no_show_all(not sub); h.pack_start(v, True, True, 0)
    for r in right: h.pack_start(r, False, False, 0)
    return h
def setsub(r, t): r.sub.set_text(t or ''); r.sub.set_no_show_all(not t); r.sub.set_visible(bool(t))
def card(*rows, pad=0):
    b = cls(Gtk.Box(orientation=Gtk.Orientation.VERTICAL), 'card')
    for r in rows: b.pack_start(r, False, False, pad)
    return b
def refill(b, rows):
    for c in b.get_children(): c.destroy()
    for r in rows: b.pack_start(r, False, False, 0)
    b.show_all()
def pick(title, sub, active, fn, img=None):
    b = cls(Gtk.Button(hexpand=True), 'pick'); v = box(True, 6)
    if img: v.pack_start(img, False, False, 0); img.set_halign(Gtk.Align.START) if not isinstance(img, Gtk.Image) else None
    v.pack_start(label(title, 't'), False, False, 0)
    if sub: v.pack_start(label(sub, 'dim'), False, False, 0)
    b.add(v); on(b, 'on', active); b.connect('clicked', lambda *_: fn()); return b
def picks(items, cur, fn):
    "items: [(value, title, sub, image)] ; one of them is chosen"
    g = Gtk.Box(spacing=12, homogeneous=True); bs = {}
    def go(v):
        for k, b in bs.items(): on(b, 'on', k == v)
        fn(v)
    for v, t, s, i in items: bs[v] = pick(t, s, v == cur, lambda v=v: go(v), i); g.pack_start(bs[v], True, True, 0)
    g.mark = lambda v: [on(b, 'on', k == v) for k, b in bs.items()]; return g

def head(*w):
    "widgets at the right of the page title"
    b = box(False, 8, *w, valign=Gtk.Align.CENTER); b.head = True; return b
def grid(ws, n=3, gap=12):
    g = Gtk.Grid(column_homogeneous=True, column_spacing=gap, row_spacing=gap)
    for i, w in enumerate(ws): w.set_hexpand(True); g.attach(w, i % n, i // n, 1, 1)
    for i in range(len(ws), n): g.attach(Gtk.Box(), i, 0, 1, 1)
    return g
def table(heads, rows, mono=False, wide=0):
    "a card with column names; rows are lists of texts or widgets; column no. `wide` takes the free room"
    b = cls(Gtk.Box(orientation=Gtk.Orientation.VERTICAL), 'card', 'tbl'); gs = [Gtk.SizeGroup(mode=Gtk.SizeGroupMode.HORIZONTAL) for _ in heads]
    for n, r in enumerate([[label(h, 'th', *(['mono'] if mono else [])) for h in heads]] + rows):
        h = cls(Gtk.Box(spacing=22), 'rw')
        for i, w in enumerate(r):
            if isinstance(w, str): w = label(w, *(['mono'] if mono else []))
            gs[i].add_widget(w) if i != wide else None; h.pack_start(w, i == wide, True, 0)
        b.pack_start(h, False, False, 0)
    b.groups = gs; return b
def desktop_open(*a):
    "open a file with the program set for it"
    spawn('xdg-open', *a)
def ago(t):
    import time; d = time.time() - t; return 'just now' if d < 60 else f'{int(d / 60)} min ago' if d < 3600 else f'{int(d / 3600)} h ago' if d < 86400 else 'Yesterday' if d < 172800 else f'{int(d / 86400)} days ago' if d < 2592000 else time.strftime('%d %b %Y', time.localtime(t))
def catalog():
    c = configparser.ConfigParser(interpolation=None, strict=False); c.optionxform = str; c.read(DATA + '/software.conf'); return {k: dict(c[k]) for k in c.sections()}
def have():
    "names of all installed packages"
    return {l.split('\t')[0].split(':')[0] for l in text('dpkg-query', '-W', '-f', '${Package}\t${db:Status-Status}\n').split('\n') if l.endswith('\tinstalled')}
def profiles():
    c = configparser.ConfigParser(interpolation=None, strict=False); c.optionxform = str; c.read(DATA + '/profiles.conf'); r = {}
    for k in c.sections(): a, _, b = c[k]['Items'].partition('|'); r[k] = {**c[k], 'on': a.split(), 'more': b.split()}
    return r
def is_ready(c, i, h):
    "is program i of catalog c there? h = have()"
    import glob; k = c[i].get('Check'); return h is not None and all(p in h for p in c[i].get('Pkgs', '').split()) and (not k or bool(glob.glob(os.path.expanduser(k)))) and (i != 'devkit' or os.path.exists('/etc/devzos/devkit'))
def memory():
    "GB of memory, rounded up as sold"
    return round(int(re.search(r'MemTotal:\s+(\d+)', open('/proc/meminfo').read())[1]) / 1e6 + .35)
def heavy(c, i): return int(c[i].get('Ram', 0)) > memory()
def choice(c, p, h=()):
    "what is ticked at first for profile p on this computer"
    r = []
    for i in p['on']: r += [i] if not heavy(c, i) else c[i].get('Light', '').split()
    return [i for i in with_needs(c, r) if not is_ready(c, i, h)]
def with_needs(c, ids):
    "the same list with what they need, in the right order"
    r = []
    def add(i):
        if i in r or i not in c: return
        for n in c[i].get('Needs', '').split(): add(n)
        r.append(i)
    for i in ids: add(i)
    return r
def online():
    "can Debian be reached? (asks for one small file; takes up to 6 seconds)"
    import urllib.request
    try: return urllib.request.urlopen(urllib.request.Request('http://deb.debian.org/debian/dists/stable/InRelease', method='HEAD'), timeout=6).status == 200
    except OSError: return False
class Job:
    "installs or removes programs; .busy maps id -> [fraction, words]; watchers are called on each change"
    busy = {}; see = []
    @classmethod
    def tell(c): [w() for w in list(c.see)]
    @classmethod
    def run(c, what, i, done): c.many(what, with_needs(catalog(), [i]) if what == 'install' else [i], done)
    @classmethod
    def many(c, what, ids, done):
        "first everything that needs root in one go (one password), then the tools of the home folder one by one"
        C = catalog(); h = have(); ids = [i for i in ids if what == 'remove' or not is_ready(C, i, h)]; home = [i for i in ids if C[i].get('User')]; root = [i for i in ids if C[i].get('Pkgs') and not (what == 'remove' and C[i].get('User')) and (what == 'remove' or C[i].get('Repo') or i == 'devkit' or not all(p in h for p in C[i]['Pkgs'].split()))]; bad = []
        if what == 'install' and 'platformio' in ids and 'platformio' not in root: root.append('platformio') # its user group
        for i in ids: c.busy[i] = [0.02, 'Waiting' if i in home and root else 'Starting']
        def line(l):
            p = l.split(':', 3)
            if len(p) > 3 and p[0] in ('dlstatus', 'pmstatus'):
                try: f = float(p[2].replace(',', '.')) / 100
                except ValueError: return
                b = [f * .6, 'Downloading'] if p[0] == 'dlstatus' else [.6 + f * .4, 'Installing' if what == 'install' else 'Removing']
                for i in root:
                    if i not in home: c.busy[i] = b
                c.tell()
        def step(ok=True, m=''):
            for i in root: i in home or c.busy.pop(i, None)
            if not ok: [c.busy.pop(i, None) for i in ids]; done(False, m); return c.tell()
            nxt()
        def nxt():
            if not home: done(not bad, '; '.join(bad)); return c.tell()
            i = home.pop(0); c.busy[i] = [.02, 'Starting' if what == 'install' else 'Removing']; c.tell()
            def set_(l):
                f, _, w = l[4:].partition(' ')
                try: c.busy[i] = [float(f), w]
                except ValueError: return
                c.tell()
            def w():
                p = subprocess.Popen(['/usr/libexec/devz-env', what, i], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace'); last = ''
                for l in p.stdout:
                    l = l.strip()
                    if l.startswith('PCT '): GLib.idle_add(lambda l=l: (set_(l), False)[1])
                    elif l: last = l
                return p.wait() == 0, last
            def end(r):
                c.busy.pop(i, None); ok, m = r or (False, 'Something went wrong'); ok or bad.append(f"{C[i]['Name']}: {m}"); nxt()
            bg(w, end)
        admin('pkg', what, *root, done=step, line=line) if root else step(); c.tell()

def load_css(extra='', dark=None):
    p = Gtk.CssProvider(); t = open(f'{DATA}/colors-{"dark" if (is_dark() if dark is None else dark) else "light"}.css').read(); a = conf.get('accent')
    if len(a) == 7 and a[0] == '#' and all(c in '0123456789abcdefABCDEF' for c in a[1:]): t += f'@define-color accent {a};\n'
    p.load_from_data((t + open(f'{DATA}/ui.css').read() + (open(f'{DATA}/{extra}').read() if extra else '')).encode()); return p

class App(Gtk.Application):
    "pages: [(id, title, glyph, build)]; build(app) returns the list of widgets of that page"
    def __init__(s, wid, title, pages, size=(1200, 780)):
        super().__init__(application_id='org.' + wid.replace('-', '.'), flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE); GLib.set_prgname(wid); Gdk.set_program_class(wid)
        s.wid, s.name, s.pages, s.size, s.win, s.css, s.cur, s.leave = wid, title, pages, size, None, None, None, []
    def do_command_line(s, cl):
        a = cl.get_arguments()[1:]; s.start(a[0] if a else None); return 0
    def style(s):
        sc = Gdk.Screen.get_default()
        if s.css: Gtk.StyleContext.remove_provider_for_screen(sc, s.css)
        s.css = load_css(); Gtk.StyleContext.add_provider_for_screen(sc, s.css, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
    def start(s, page):
        if not s.win:
            s.style(); m = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0); g = m.get_workarea()
            s.win = cls(Gtk.ApplicationWindow(application=s, title=s.name), 'devz'); s.win.set_icon_name(s.wid); s.win.set_default_size(min(s.size[0], g.width - 40), min(s.size[1], g.height - 50)); s.win.set_position(Gtk.WindowPosition.CENTER); s.build()
        s.show(page if page in [p[0] for p in s.pages] else s.cur or s.pages[0][0]); s.win.present()
    def build(s):
        for c in s.win.get_children(): c.destroy()
        s.btn = {}; side = cls(box(True, 2), 'side'); side.set_size_request(230, -1)
        for i, t, g, _ in s.pages:
            b = Gtk.Button(); b.add(box(False, 12, glyph(g, 18), label(t))); b.connect('clicked', lambda _, i=i: s.show(i)); s.btn[i] = b; side.pack_start(b, False, False, 0)
        ss = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); ss.add(side); ss.set_propagate_natural_width(True); s.sc = cls(Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER), 'content')
        s.note = Gtk.Revealer(halign=Gtk.Align.CENTER, valign=Gtk.Align.END, margin_bottom=22, transition_duration=0); s.nl = Gtk.Label(); s.nl.set_line_wrap(True); s.nl.set_max_width_chars(70); s.note.add(cls(box(False, 0, s.nl), 'toast'))
        o = Gtk.Overlay(); o.add(s.sc); o.add_overlay(s.note); o.set_overlay_pass_through(s.note, True); h = Gtk.Box(); len(s.pages) > 1 and h.pack_start(ss, False, False, 0); h.pack_start(o, True, True, 0); s.win.add(h); s.win.show_all()
    def show(s, i):
        for f in s.leave: f()
        s.leave = []; s.cur = i; [on(b, 'on', k == i) for k, b in s.btn.items()]; s.btn[i].grab_focus() if len(s.pages) > 1 else None; p = next(p for p in s.pages if p[0] == i)
        v = box(True, 12, margin_top=22, margin_bottom=26, margin_start=30, margin_end=30); tl = label(p[1], 'h1', margin_bottom=4); v.pack_start(tl, False, False, 0)
        for w in p[3](s):
            if isinstance(w, str): tl.set_text(w)
            elif getattr(w, 'head', False): t = v.get_children()[0]; v.remove(t); h = box(False, 8, t); h.pack_end(w, False, False, 0); v.pack_start(h, False, False, 0); v.reorder_child(h, 0)
            else: v.pack_start(w, False, False, 0)
        c = s.sc.get_child()
        if c: c.destroy()
        s.sc.add(v); s.sc.get_vadjustment().set_value(0); s.sc.show_all()
    def custom(s, build):
        "a page that is not in the side list"
        for f in s.leave: f()
        s.leave = []; v = box(True, 12, margin_top=22, margin_bottom=26, margin_start=30, margin_end=30); [v.pack_start(w, False, False, 0) for w in build(s)]; c = s.sc.get_child(); c and c.destroy(); s.sc.add(v); s.sc.show_all()
    def again(s): s.show(s.cur)
    def restyle(s): s.style(); s.build(); s.show(s.cur)
    def every(s, sec, fn):
        "call fn regularly, only while this page is open"
        i = GLib.timeout_add(int(sec * 1000), lambda: (fn(), True)[1]); s.leave.append(lambda: GLib.source_remove(i))
    def live(s, page): return s.win and s.cur == page
    def say(s, t, sec=5):
        s.nl.set_text(t); s.note.set_reveal_child(True); s.note.show_all(); k = s._k = object(); GLib.timeout_add_seconds(sec, lambda: (s._k is k and s.note.set_reveal_child(False), False)[1])
    def told(s, good):
        "a done() for admin(): show the outcome"
        return lambda ok, m: s.say(good if ok else (m or 'It did not work'))
    def ask(s, title, fields=(), go='OK', text=None, red=False, extra=None, back='Cancel'):
        "small window; fields: [(key, label, secret, start)]; extra: one more widget. Returns a dict, or None"
        d = cls(Gtk.Dialog(transient_for=s.win, modal=True, title=title), 'devz', 'dlg'); d.set_default_size(430, -1); b = d.get_content_area(); b.set_spacing(8)
        for m in ('start', 'end', 'top', 'bottom'): getattr(b, 'set_margin_' + m)(20)
        b.add(label(title, 'h3')); text and b.add(label(text, 'dim', wrap=True)); es = {}
        for k, t, secret, st in fields:
            b.add(label(t)); e = Gtk.Entry(text=st or '', visibility=not secret, activates_default=True); b.add(e); es[k] = e
        if extra: b.add(extra)
        h = box(False, 8, halign=Gtk.Align.END, margin_top=10); ok = button(go, lambda: d.response(1), 'red' if red else 'go'); back and h.add(button(back, lambda: d.response(0))); h.add(ok); b.add(h); ok.set_can_default(True); ok.grab_default(); d.show_all()
        next(iter(es.values()), ok).grab_focus(); r = d.run(); v = {k: e.get_text() for k, e in es.items()}; d.destroy(); return v if r == 1 else None

class Stage(Gtk.Overlay):
    "fills the screen with the wallpaper; one card in the middle, and questions above it"
    def __init__(s, win, shade=.42):
        super().__init__(); s.win, s.shade, s.pic, s.asking = win, shade, None, None; m = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0); g = m.get_geometry(); s.w, s.h = g.width, g.height
        cls(win, 'devz', 'stage'); win.set_decorated(False); win.set_default_size(s.w, s.h); win.move(g.x, g.y); win.fullscreen(); s.mid = Gtk.Box(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER); a = Gtk.DrawingArea(); a.connect('draw', s.paint); s.add(a); s.add_overlay(s.mid)
        s.note = Gtk.Revealer(halign=Gtk.Align.CENTER, valign=Gtk.Align.END, margin_bottom=24, transition_duration=0); s.nl = Gtk.Label(); s.nl.set_line_wrap(True); s.nl.set_max_width_chars(80); s.note.add(cls(box(False, 0, s.nl), 'toast')); s.add_overlay(s.note); s.set_overlay_pass_through(s.note, True); win.add(s)
    def paint(s, w, c):
        W, H = w.get_allocated_width(), w.get_allocated_height()
        if not s.pic or s.pic[0] != (W, H):
            p = GdkPixbuf.Pixbuf.new_from_file(f'{DATA}/devzos-dark.png'); k = max(W / p.get_width(), H / p.get_height()); s.pic = ((W, H), p.scale_simple(round(p.get_width() * k), round(p.get_height() * k), GdkPixbuf.InterpType.BILINEAR))
        q = s.pic[1]; Gdk.cairo_set_source_pixbuf(c, q, (W - q.get_width()) / 2, (H - q.get_height()) / 2); c.paint(); c.set_source_rgba(.055, .078, .133, s.shade); c.paint()
    def place(s, w):
        for c in s.mid.get_children(): s.mid.remove(c)
        s.mid.add(w); s.mid.show_all(); s.win.set_focus(None)
    def say(s, t, sec=5):
        s.nl.set_text(t); s.note.set_reveal_child(True); s.note.show_all(); k = s._k = object(); GLib.timeout_add_seconds(sec, lambda: (s._k is k and s.note.set_reveal_child(False), False)[1])
    def modal(s, inner, w=480, esc=None):
        "a card above everything; close() takes it away"
        s.close(); m = cls(Gtk.EventBox(), 'shade'); c = cls(box(True, 16, margin=0), 'bigcard'); inner.set_property('margin', 24); c.add(inner); c.set_size_request(w, -1); h = Gtk.Box(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER); h.add(c); m.add(h); s.add_overlay(m); s.asking = m; s.reorder_overlay(m, 1); s.mid.set_sensitive(False); s.esc = esc; m.show_all()
    def close(s):
        if s.asking: s.asking.destroy(); s.asking = None; s.mid.set_sensitive(True)
    def ask(s, title, go, fn, text='', sub='', g='info', colour='#2f6fed', red=False, fields=(), back='Go back', extra=None):
        "fields: [(key, label, secret, start)]; fn gets a dict and may return a text that says what is wrong"
        es = {}; bad = label('', 'bad', wrap=True, no_show_all=True)
        def ok(*_):
            e = fn({k: e.get_text() for k, e in es.items()})
            if isinstance(e, str): bad.set_text(e); bad.show()
        ob = button(go, lambda: (s.close() if not es and not extra else None, ok()), 'big', 'red' if red else 'go'); b = cls(badge(g, colour, 24), 'big'); v = box(True, 14, box(False, 10, b, box(True, 0, label(title, 'h3'), *([label(sub, 'dim')] if sub else []), valign=Gtk.Align.CENTER)))
        if text: v.add(label(text, 't15', wrap=True, max_width_chars=44))
        for k, t, secret, st in fields: e = latin(Gtk.Entry(text=st or '', visibility=not secret)); e.connect('activate', ok); es[k] = e; v.add(box(True, 6, label(t, 'dim'), e))
        if extra: v.add(extra)
        v.add(bad); bk = button(back, s.close, 'big'); v.add(box(False, 8, bk, ob, halign=Gtk.Align.END)); s.modal(v); (next(iter(es.values())) if es else bk).grab_focus()
