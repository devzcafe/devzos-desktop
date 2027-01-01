# The work of devz-git on one project, without any window: status, lines of a diff, commits, rewriting history, unfinished merges, GitHub.
import os, re, shlex, shutil, subprocess, tempfile
from types import SimpleNamespace as NS
MARK = '!!GitHub_Desktop<'  # stashes that belong to a branch are named as GitHub Desktop does, so both programs find them
SAFE = ('--literal-pathspecs', '-c', 'core.quotepath=off', '-c', 'color.ui=false')
def environ(quiet=False):
    "quiet: never ask anything (work in the background)"
    e = {**os.environ, 'LC_ALL': 'C.UTF-8', 'GIT_TERMINAL_PROMPT': '0', 'GIT_OPTIONAL_LOCKS': '0', 'GIT_EDITOR': 'true'}; c = [('credential.helper', 'cache --timeout=28800')]
    if shutil.which('gh'): c.append(('credential.https://github.com.helper', '!gh auth git-credential'))
    e['GIT_CONFIG_COUNT'] = str(len(c))
    for i, (k, v) in enumerate(c): e[f'GIT_CONFIG_KEY_{i}'] = k; e[f'GIT_CONFIG_VALUE_{i}'] = v
    ask = '/usr/libexec/devz-askpass'
    if quiet or not os.access(ask, os.X_OK): e['GIT_SSH_COMMAND'] = 'ssh -oBatchMode=yes'; e['GIT_ASKPASS'] = 'false'
    else: e.update(SSH_ASKPASS=ask, SSH_ASKPASS_REQUIRE='force', GIT_ASKPASS=ask)
    return e
def run(*a, cwd=None, inp=None, t=600, env=None, quiet=False, line=None):
    "-> ok, out (bytes), err (text); line(text) gets what a long work says"
    if isinstance(inp, str): inp = inp.encode('utf-8', 'surrogateescape')
    e = {**environ(quiet), **(env or {})}
    try:
        if line:
            p = subprocess.Popen(a, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=e); buf = b''; part = b''
            while True:
                b = os.read(p.stdout.fileno(), 4096)
                if not b: break
                buf = (buf + b)[-20000:]; part += b; *full, part = re.split(rb'[\r\n]+', part); [line(x.decode('utf-8', 'replace')) for x in full[-1:] if x.strip()]
            return NS(ok=p.wait() == 0, out=buf, err=buf.decode('utf-8', 'replace'))
        r = subprocess.run(a, cwd=cwd, capture_output=True, timeout=t, env=e, **({'input': inp} if inp is not None else {'stdin': subprocess.DEVNULL})); return NS(ok=r.returncode == 0, out=r.stdout, err=r.stderr.decode('utf-8', 'replace'))
    except (OSError, subprocess.TimeoutExpired) as x: return NS(ok=False, out=b'', err=str(x))
def bad(t): return NS(ok=False, out=b'', err=t)
GOOD = NS(ok=True, out=b'', err='')
def nice(f): return f.encode('utf-8', 'surrogateescape').decode('utf-8', 'replace')
def said(r):
    "the words of git that matter to a person"
    l = [x.strip() for x in (r.err + '\n' + r.out.decode('utf-8', 'replace')).replace('\r', '\n').split('\n') if x.strip() and not x.startswith(('hint:', 'To ', 'Updating ', 'Aborting', 'remote: Resolving', 'remote: \n'))]
    k = [x for x in l if x.startswith(('fatal:', 'error:', 'remote:', ' !', '!', 'CONFLICT'))] or l[-4:]; return re.sub(r'://[^/@\s]+@', '://', '\n'.join(dict.fromkeys(re.sub(r'^(fatal|error|remote): ?', '', x) for x in k[:6])))[:700]

# ---- lines of a diff
def parse(raw):
    "-> hunks: [old start, old count, [(sign, bytes, ends with newline, old no, new no)], heading]"
    H = []; o = n = 0; left = [0, 0]
    for l in raw.split(b'\n'):
        m = re.match(rb'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@ ?(.*)', l) if left == [0, 0] else None
        if m: o, n = int(m[1]), int(m[3]); left = [int(m[2] or 1), int(m[4] or 1)]; H.append([o, left[0], [], m[5].decode('utf-8', 'replace')]); continue
        if not H: continue
        s = l[:1]
        if s == b'\\':
            if H[-1][2]: x = H[-1][2][-1]; H[-1][2][-1] = (x[0], x[1], False, x[3], x[4])
            continue
        if left == [0, 0]: continue
        if s == b'+': H[-1][2].append(('+', l[1:], True, None, n)); n += 1; left[1] -= 1
        elif s == b'-': H[-1][2].append(('-', l[1:], True, o, None)); o += 1; left[0] -= 1
        else: H[-1][2].append((' ', l[1:], True, o, n)); o += 1; n += 1; left[0] -= 1; left[1] -= 1
    return H
def key(l): return (l[0], l[3] if l[0] == '-' else l[4])
def keys(H): return {key(l) for h in H for l in h[2] if l[0] != ' '}
def mix(old, H, take):
    "the old text with only those changes for which take((sign, number)) is true"
    p = old.split(b'\n'); L = [x + b'\n' for x in p[:-1]] + ([p[-1]] if p[-1] else []); o = []; at = 0
    for start, cnt, ls, _ in H:
        s = start - 1 if cnt else start; o += L[at:s]; at = s
        for l in ls:
            if l[0] == '+':
                if take(key(l)): o.append(l[1] + (b'\n' if l[2] else b''))
            else:
                if l[0] == ' ' or not take(key(l)): o.append(L[at])
                at += 1
    o += L[at:]; return b''.join(x if x.endswith(b'\n') or i == len(o) - 1 else x + b'\n' for i, x in enumerate(o))

def weburl(u):
    "the page of a remote address, or None"
    m = re.match(r'(?:https?://(?:[^/@]+@)?|ssh://(?:[^/@]+@)?|[\w.-]+@)([\w.-]+)(?::\d+(?=/))?[:/](.+?)(?:\.git)?/?$', u or ''); return f'https://{m[1]}/{m[2].lstrip("/")}' if m else None
def slug(u): w = weburl(u) or ''; return w[19:] if w.startswith('https://github.com/') and w.count('/') == 4 else None
CLONE = re.compile(r'(https?://[^\s-][^\s]*|ssh://[^\s-][^\s]*|(?!-)[\w.-]+@[\w.][\w.-]*:\S+)')
def address(t): t = t.strip(); return 'https://github.com/' + t + '.git' if re.fullmatch(r'[\w][\w.-]*/[\w.][\w.-]*', t) else t if CLONE.fullmatch(t) else None

class Repo:
    def __init__(s, d): s.d = d
    def git(s, *a, **k): return run('git', *SAFE[a[0] == 'stash':], *a, cwd=s.d, **k)  # stash -u forgets new files with literal paths
    def txt(s, *a, **k): return s.git(*a, **k).out.decode('utf-8', 'surrogateescape').rstrip('\n')
    def dir(s): return s.txt('rev-parse', '--absolute-git-dir')
    def path(s, f): return os.path.join(s.d, f)
    def base(s): return 'HEAD' if s.git('rev-parse', '-q', '--verify', 'HEAD').ok else s.txt('hash-object', '-t', 'tree', '/dev/null')
    # ---- what is there
    def status(s):
        r = s.git('status', '--porcelain=v2', '--branch', '-uall', '-z'); o = NS(ok=r.ok, err=r.err, oid='', br='', up='', ahead=0, behind=0, files=[], raw=r.out); p = r.out.decode('utf-8', 'surrogateescape').split('\0'); i = 0
        while i < len(p):
            l = p[i]; i += 1
            if l.startswith('# branch.oid'): o.oid = '' if '(initial)' in l else l[13:]
            elif l.startswith('# branch.head'): o.br = '' if l[14:] == '(detached)' else l[14:]
            elif l.startswith('# branch.upstream'): o.up = l[18:]
            elif l.startswith('# branch.ab'): a, b = l[12:].split(); o.ahead, o.behind = int(a), -int(b)
            elif l[:2] == '1 ': q = l.split(' ', 8); o.files.append(NS(f=q[8], xy=q[1], old=None, sub=q[2][0] == 'S'))
            elif l[:2] == '2 ': q = l.split(' ', 9); o.files.append(NS(f=q[9], xy=q[1], old=p[i], sub=q[2][0] == 'S')); i += 1
            elif l[:2] == 'u ': q = l.split(' ', 10); o.files.append(NS(f=q[10], xy=q[1], old=None, sub=False, clash=True))
            elif l[:2] == '? ': o.files.append(NS(f=l[2:].rstrip('/'), xy='??', old=None, sub=l.endswith('/')))
        for f in o.files: f.clash = getattr(f, 'clash', False); f.kind = 'Conflict' if f.clash else 'New' if f.xy == '??' or 'A' in f.xy else 'Deleted' if 'D' in f.xy else 'Renamed' if f.old else 'Changed'
        o.files = [f for f in o.files if f.xy != 'AD']; o.up_ok = bool(o.up) and s.git('rev-parse', '-q', '--verify', '@{u}').ok; return o
    def sign(s):
        "changes whenever something on disk or in git did"
        st = s.status(); m = []
        for f in st.files[:500]:
            try: m.append(os.lstat(s.path(f.f)).st_mtime_ns)
            except OSError: m.append(0)
        return hash((st.raw, tuple(m), s.txt('for-each-ref'), s.txt('stash', 'list'), str(s.op())))
    def op(s):
        "an unfinished work, or None"
        g = s.dir(); h = lambda n: os.path.exists(f'{g}/{n}')
        return 'rebase' if h('rebase-merge') or h('rebase-apply') else 'merge' if h('MERGE_HEAD') else 'cherry-pick' if h('CHERRY_PICK_HEAD') else 'revert' if h('REVERT_HEAD') else 'squash' if h('SQUASH_MSG') and s.txt('diff', '--cached', '--name-only') else 'stash' if s.txt('ls-files', '-u') else None
    def remotes(s): return [x for x in s.txt('remote').split('\n') if x]
    def remote(s, br=None):
        r = s.remotes(); m = s.txt('config', f'branch.{br}.remote') if br else ''; return m if m in r else 'origin' if 'origin' in r else r[0] if r else None
    def url(s, br=None): r = s.remote(br); return s.addr(r) if r else ''
    def addr(s, r):
        "the address of a remote; git may have been told to go elsewhere for it (insteadOf)"
        u = s.txt('remote', 'get-url', r); w = s.txt('config', f'remote.{r}.url'); return u if weburl(u) or not weburl(w) else w
    def default(s):
        "the main branch of the project"
        r = s.remote() or 'origin'; h = s.txt('symbolic-ref', '-q', '--short', f'refs/remotes/{r}/HEAD').removeprefix(r + '/'); L = s.txt('for-each-ref', 'refs/heads', 'refs/remotes', '--format=%(refname:short)').split('\n')
        return next((n for n in (h, s.txt('config', 'init.defaultBranch'), 'main', 'master') if n and (n in L or f'{r}/{n}' in L)), None)
    def pushed(s, sha): return s.git('merge-base', '--is-ancestor', sha, '@{u}').ok
    def who(s): return s.txt('config', 'user.name'), s.txt('config', 'user.email')
    # ---- diffs
    def diff(s, base, tip, f, old=None, ctx=3, ws=False):
        a = ['--no-ext-diff', '--no-textconv', '--no-color', '--src-prefix=a/', '--dst-prefix=b/', f'-U{ctx}', *(['-w'] if ws else [])]
        if base is None: return s.git('diff', *a, '--no-index', '--', '/dev/null', f).out
        return s.git('diff', *a, '-M', base, *([tip] if tip else []), '--', f, *([old] if old else [])).out
    def work(s, f, **k):
        "the diff of a file that is not committed yet"
        return s.diff(None if f.xy == '??' else s.base(), None, f.f, f.old, **k)
    def blob(s, rev, f): r = s.git('cat-file', 'blob', f'{rev}:{f}'); return r.out if r.ok else None
    def files(s, base, tip):
        p = s.git('diff', '--name-status', '-M', '-z', base, tip).out.decode('utf-8', 'surrogateescape').split('\0'); o = []; i = 0
        while i + 1 < len(p): k = p[i][:1]; old = p[i + 1] if k in 'RC' else None; f = p[i + 2] if old else p[i + 1]; i += 3 if old else 2; o.append(NS(f=f, old=old, kind={'A': 'New', 'D': 'Deleted', 'R': 'Renamed'}.get(k, 'Changed')))
        return o
    def parent(s, sha): r = s.git('rev-parse', '-q', '--verify', sha + '^1'); return r.out.decode().strip() if r.ok else s.txt('hash-object', '-t', 'tree', '/dev/null')
    # ---- commit and discard
    def names(s, *a, fs, **k): return s.git(*a, '--pathspec-from-file=-', '--pathspec-file-nul', inp='\0'.join(fs), **k)
    def commit(s, fs, msg, part=None, amend=False):
        "fs: files of status(); part: {file: take}, for those that go in only partly. What else is staged stays as it is"
        part = part or {}; I = s.dir() + '/index'; T = I + '.devzos'; e = {'GIT_INDEX_FILE': T}; B = s.base()
        try:
            if os.path.exists(I): shutil.copy2(I, T)
            r = s.git('read-tree', '--reset', B, env=e) if B == 'HEAD' else s.git('read-tree', '--empty', env=e)
            if not r.ok: return r
            whole = [x for f in fs if f.f not in part for x in (f.f, f.old) if x]
            if whole:
                r = s.names('add', '-A', fs=whole, env=e)
                if not r.ok: return r
            for f in fs:
                if f.f not in part: continue
                H = parse(s.work(f)); new = mix(s.blob(B, f.old or f.f) or b'', H, part[f.f]); m = s.txt('ls-tree', B, '--', f.old or f.f)[:6] or ('100755' if os.access(s.path(f.f), os.X_OK) else '100644'); r = s.git('hash-object', '-w', '--stdin', inp=new)
                if r.ok and f.old: r2 = s.git('update-index', '--force-remove', '--', f.old, env=e); r = r if r2.ok else r2
                if r.ok: r = s.git('update-index', '--add', '--cacheinfo', f'{m},{r.out.decode().strip()},{f.f}', env=e)
                if not r.ok: return r
            r = s.git('commit', '-q', '-F', '-', *(['--amend'] if amend else []), inp=msg, env=e)
            if r.ok and fs: s.names('reset', '-q', fs=[x for f in fs for x in (f.f, f.old) if x])
            return r
        finally:
            for x in (T, T + '.lock'):
                try: os.unlink(x)
                except OSError: pass
    def undo(s):
        "takes the last commit back and keeps its changes"
        return s.git('reset', '--soft', 'HEAD^') if s.git('rev-parse', '-q', '--verify', 'HEAD^').ok else s.git('update-ref', '-d', 'HEAD')
    def discard(s, fs):
        "the files go to the trash first"
        from gi.repository import Gio, GLib
        B = s.base(); has = set()
        for f in fs:
            p = s.path(f.f)
            if f.sub: return bad(f'{nice(f.f)} is a project of its own. Open it to change it')
            if os.path.lexists(p):
                try: Gio.File.new_for_path(os.fsencode(p)).trash(None)
                except (GLib.Error, TypeError) as x: return bad(f'{nice(f.f)} could not be put in the trash, so nothing was thrown away: {getattr(x, "message", x)}')
            has |= {x for x in (f.f, f.old) if x and B == 'HEAD' and s.git('cat-file', '-e', f'HEAD:{x}').ok}
        al = [x for f in fs if f.xy != '??' for x in (f.f, f.old) if x]
        if al:
            r = s.names('reset', '-q', fs=al) if B == 'HEAD' else s.names('rm', '-q', '--cached', '-f', fs=al)
            if not r.ok: return r
        return s.names('checkout', '-q', fs=sorted(has)) if has else GOOD
    def discard_lines(s, f, throw):
        "throw(key): which changed lines go away"
        H = parse(s.work(f)); old = s.blob(s.base(), f.old or f.f) or b''; p = s.path(f.f)
        if os.path.islink(p): return bad('This is a link, not a text')
        try: now = open(p, 'rb').read()
        except OSError as x: return bad(str(x))
        if mix(old, H, lambda k: True) != now: return bad('Single lines of this file cannot be thrown away. Throw the whole file away, or change it in the editor')
        with open(p, 'wb') as o: o.write(mix(old, H, lambda k: not throw(k)))
        return GOOD
    def ignore(s, pat):
        p = s.path('.gitignore'); t = open(p, encoding='utf-8', errors='surrogateescape').read() if os.path.exists(p) else ''
        if pat in t.split('\n'): return GOOD
        with open(p, 'w', encoding='utf-8', errors='surrogateescape') as f: f.write(t + ('\n' if t and not t.endswith('\n') else '') + pat + '\n')
        return GOOD
    # ---- history
    def log(s, *rng, n=200):
        F = '%H%x1f%P%x1f%s%x1f%D%x1f%ct%x1f%an%x1f%ae%x1f%b%x1e'; L = [l.lstrip('\n').split('\x1f') for l in s.git('log', '--topo-order', '--decorate-refs-exclude=refs/stash', '-n', str(n), f'--format={F}', *rng, '--').out.decode('utf-8', 'replace').split('\x1e')]
        return [NS(h=l[0], ps=l[1].split(), s=l[2], dec=l[3], t=int(l[4]), an=l[5], ae=l[6], b=l[7].strip()) for l in L if len(l) == 8]
    def rewrite(s, what, sha, msg=None):
        "what: reword, squash (into the one before it), up (newer), down (older)"
        L = s.txt('rev-list', '--first-parent', 'HEAD').split('\n')
        if sha not in L: return bad('This commit is not on the branch you are on')
        i = L.index(sha); lo = i + (what in ('squash', 'down')); up = i - 1
        if lo >= len(L) or (what == 'up' and up < 0): return bad('There is no commit on that side')
        if s.txt('rev-list', '--merges', f'{L[lo]}^..HEAD' if lo + 1 < len(L) else 'HEAD'): return bad('There is a merge after this commit, so its place in history is fixed')
        todo = [['pick', h] for h in reversed(L[:lo + 1])]; k = lo - i
        if what == 'reword': todo[k][0] = 'reword'
        elif what == 'squash': todo[k][0] = 'squash'
        elif what == 'up': todo[k], todo[k + 1] = todo[k + 1], todo[k]
        else: todo[k], todo[k - 1] = todo[k - 1], todo[k]
        with tempfile.TemporaryDirectory(prefix='devz-git-') as t:
            open(t + '/todo', 'w').write(''.join(f'{a} {h}\n' for a, h in todo)); open(t + '/msg', 'w', encoding='utf-8').write((msg or '') + '\n'); cp = lambda f: f'cp -- {shlex.quote(t + "/" + f)}'
            return s.git('-c', 'rebase.missingCommitsCheck=ignore', '-c', 'rebase.autoSquash=false', '-c', 'rebase.updateRefs=false', '-c', 'commit.cleanup=whitespace', 'rebase', '-i', '--autostash', '--empty=keep', *([L[lo + 1]] if lo + 1 < len(L) else ['--root']), env={'GIT_SEQUENCE_EDITOR': cp('todo'), 'GIT_EDITOR': cp('msg') if msg else 'true'})
    # ---- branches
    def branches(s):
        o = []
        for l in s.txt('for-each-ref', 'refs/heads', 'refs/remotes', '--sort=-committerdate', '--format=%(refname)%1f%(committerdate:unix)%1f%(subject)%1f%(upstream:short)%1f%(upstream:track,nobracket)%1f%(symref)').split('\n'):
            p = l.split('\x1f')
            if len(p) == 6 and not p[5]: r = p[0].startswith('refs/remotes/'); o.append(NS(n=p[0].split('/', 2)[2], far=r, t=int(p[1] or 0), s=nice(p[2]), up=p[3], track=p[4]))
        mine = {b.n for b in o if not b.far}; ups = {b.up for b in o if not b.far}; return [b for b in o if not b.far or (b.n not in ups and b.n.split('/', 1)[-1] not in mine)]
    def switch(s, n, far=False): return s.git('switch', *(['-c', n.split('/', 1)[1], '--track', n] if far else [n]))
    def leave(s, br): return s.git('stash', 'push', '-q', '-u', '-m', f'{MARK}{br}>')
    def switch_with(s, n, far=False):
        "to another branch, and the changes come along"
        r = s.switch(n, far)
        if r.ok or 'would be overwritten' not in r.err: return r
        r = s.git('stash', 'push', '-q', '-u', '-m', 'Changes on the way to ' + n)
        if not r.ok: return r
        r = s.switch(n, far); p = s.git('stash', 'pop', '-q', '--index'); p = p if p.ok or s.txt('ls-files', '-u') else s.git('stash', 'pop', '-q'); return r if not r.ok else p
    def stashes(s):
        o = []
        for l in s.txt('stash', 'list', '--format=%H%x1f%gd%x1f%s%x1f%ct').split('\n'):
            p = l.split('\x1f')
            if len(p) == 4: m = re.search(re.escape(MARK) + '(.+)>$', p[2]); o.append(NS(h=p[0], n=p[1], s=f'Changes left on {m[1]}' if m else nice(p[2]), br=m[1] if m else None, t=int(p[3])))
        return o
    def preview(s, ref):
        "-> (commits that come in, files that will clash)"
        n = s.txt('rev-list', '--count', f'HEAD..{ref}'); r = s.git('merge-tree', '--write-tree', '--name-only', '--no-messages', 'HEAD', ref); return int(n or 0), [] if r.ok else [x for x in r.out.decode('utf-8', 'replace').split('\n')[1:] if x]
    # ---- unfinished work
    def marks(s, f):
        "places in the file that are still to be solved; -1: one side has to be chosen"
        if f.xy not in ('UU', 'AA'): return -1
        try: b = open(s.path(f.f), 'rb').read()
        except OSError: return -1
        return -1 if b'\0' in b[:8000] else len(re.findall(rb'^<{7}( |\r?$)', b, re.M))
    def take(s, f, side):
        "side: ours or theirs"
        if s.txt('ls-files', '-u', '--', f.f).count(' ' + ('2' if side == 'ours' else '3') + '\t') == 0: return s.git('rm', '-q', '-f', '--', f.f)
        r = s.git('checkout', f'--{side}', '--', f.f); return s.git('add', '--', f.f) if r.ok else r
    def go_on(s):
        o = s.op(); u = [f for f in s.status().files if f.clash]; w = [f for f in u if s.marks(f)]
        if w: return bad('Not solved yet: ' + ', '.join(nice(f.f) for f in w[:5]))
        if u:
            r = s.names('add', '-A', fs=[f.f for f in u])
            if not r.ok: return r
        if o == 'stash': return s.git('reset', '-q')
        if not o: return GOOD
        if o in ('merge', 'squash'): return s.git('commit', '-q', '--no-edit')
        r = s.git(o, '--continue')
        if not r.ok and re.search(r'nothing to commit|is now empty|No changes', r.err + r.out.decode('utf-8', 'replace')) and not s.txt('ls-files', '-u'): r = s.git(o, '--skip')
        return r
    def stop(s): o = s.op(); return s.git(o, '--abort') if o in ('merge', 'rebase', 'cherry-pick', 'revert') else s.git('reset', '--merge')
    # ---- the server
    def target(s, st):
        "-> (remote, name of the branch there)"
        r = s.remote(st.br); m = s.txt('config', f'branch.{st.br}.merge').removeprefix('refs/heads/'); return r, m if st.up and m else st.br
    def push(s, st, lease=None, **k):
        r, b = s.target(st); return s.git('push', '--follow-tags', *(['-u'] if not st.up_ok else []), *([f'--force-with-lease=refs/heads/{b}:{lease}'] if lease else []), r, f'refs/heads/{st.br}:refs/heads/{b}', **k)
    def pull(s, st):
        r, b = s.target(st); c = s.txt('config', 'pull.rebase') or s.txt('config', f'branch.{st.br}.rebase'); return s.git('pull', '--no-edit', '--ff', *([] if c else ['--no-rebase']), r, b)
    def fetch(s, r=None, quiet=False): return s.git('fetch', '--prune', '--no-auto-gc', *([r] if r else ['--all']), quiet=quiet, t=120)

# ---- GitHub, through its own program gh
def gh(*a, **k): return run('gh', *a, env={'GH_PROMPT_DISABLED': '1', 'NO_COLOR': '1', 'GH_NO_UPDATE_NOTIFIER': '1'}, **k)
def has_gh(): return bool(shutil.which('gh'))
def signed(): return has_gh() and gh('auth', 'token', '-h', 'github.com', t=15).ok
def api(path, jq, *a, **k):
    "rows of texts"
    r = gh('api', path, '--jq', jq + ' | @tsv', *a, t=60, **k); un = lambda t: re.sub(r'\\([tnr\\])', lambda m: {'t': ' ', 'n': ' ', 'r': '', '\\': '\\'}[m[1]], t)
    return [[un(x) for x in l.split('\t')] for l in r.out.decode('utf-8', 'replace').split('\n') if l] if r.ok else None
