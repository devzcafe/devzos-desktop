#!/usr/bin/python3
# Tries the work of devz-git (ui/devzgit.py) on real repositories in a temporary folder.   python3 packaging/test-git.py
import os, sys, subprocess, tempfile, shutil
H = tempfile.mkdtemp(prefix='devz-git-test-'); os.environ.update(HOME=H, XDG_CONFIG_HOME=H + '/.config', XDG_DATA_HOME=H + '/.local/share', GIT_CONFIG_NOSYSTEM='1'); [os.environ.pop(k) for k in list(os.environ) if k.startswith('GIT_') and k != 'GIT_CONFIG_NOSYSTEM']
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../ui'); from devzgit import *
bad_ = 0; N = [0]
def ok(name, a, b=True):
    global bad_; N[0] += 1
    if a != b: bad_ += 1; print('WRONG', name, '\n   got ', repr(a)[:600], '\n   want', repr(b)[:600])
def sh(*a, d=None): r = subprocess.run(['git', *a], cwd=d, capture_output=True, text=True); assert r.returncode == 0, (a, r.stderr); return r.stdout.strip()
def new(n, files=None):
    d = f'{H}/{n}'; sh('init', '-q', d); r = Repo(d); [w(r, f, t) for f, t in (files or {}).items()]
    if files: sh('add', '-A', d=d); sh('commit', '-qm', 'first', d=d)
    return r
def w(r, f, t): p = r.path(f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(t if isinstance(t, bytes) else t.encode())
def rd(r, f): return open(r.path(f), 'rb').read().decode()
def F(r, f): return next(x for x in r.status().files if x.f == f)
def subj(r, *a): return [c.s for c in r.log(*(a or ['HEAD']))]
def C(r, f, t, m): w(r, f, t); x = r.commit(r.status().files, m); assert x.ok, x.err; return r.txt('rev-parse', 'HEAD')
run('git', 'config', '--global', 'user.name', 'Test'); [run('git', 'config', '--global', *x) for x in (('user.email', 'test@example.com'), ('init.defaultBranch', 'main'), ('protocol.file.allow', 'always'))]

# first commit in an empty project, strange names, files left out
r = new('a'); w(r, 'one.txt', '1\n2\n3\n'); w(r, 'বাংলা নাম.txt', 'ক\n'); w(r, '*.txt', 'star\n'); w(r, ':x', 'x'); w(r, 'sub/new\nline', 'n'); st = r.status(); ok('five new files', sorted((f.f, f.kind) for f in st.files), sorted((f, 'New') for f in ('one.txt', 'বাংলা নাম.txt', '*.txt', ':x', 'sub/new\nline')))
ok('commit only *.txt', r.commit([F(r, '*.txt')], 'star').ok); ok('the star took only itself', r.txt('ls-files'), '*.txt'); ok('commit the rest', r.commit(r.status().files, 'rest\n\n# keeps this line\n').ok); ok('message whole', r.log()[0].b, '# keeps this line'); ok('clean', r.status().files, [])
# staged work of somebody else stays staged
w(r, 'one.txt', 'x\n'); w(r, 'two', '2'); sh('add', 'two', d=r.d); ok('commit one', r.commit([F(r, 'one.txt')], 'c').ok); ok('two is still staged', F(r, 'two').xy, 'A.'); ok('two is not committed', 'two' in r.txt('ls-tree', '-r', '--name-only', 'HEAD').split('\n'), False)
# rename, deletion, mode
sh('mv', 'one.txt', 'uno.txt', d=r.d); f = F(r, 'uno.txt'); ok('renamed', (f.kind, f.old), ('Renamed', 'one.txt')); ok('commit rename', r.commit([f], 'mv').ok); ok('old name gone', 'one.txt' in r.txt('ls-tree', '--name-only', 'HEAD').split('\n'), False)
os.unlink(r.path(':x')); ok('commit deletion', r.commit([F(r, ':x')], 'rm').ok); ok('two still staged', [f.f for f in r.status().files], ['two'])
# parts of a file
base = ''.join(f'line {i}\n' for i in range(1, 31)); r = new('b', {'f': base, 'n': 'a\nb', 'x': '#!/bin/sh\n'}); w(r, 'f', base.replace('line 2\n', 'TWO\n').replace('line 20\n', 'line 20\nextra\n').replace('line 30\n', '')); f = F(r, 'f'); K = keys(parse(r.work(f))); ok('changed lines', K, {('-', 2), ('+', 2), ('+', 21), ('-', 30)})
ok('same lines with the whole file shown', keys(parse(r.work(f, ctx=99999))), K); ok('mix all', mix(base.encode(), parse(r.work(f)), lambda k: True).decode(), rd(r, 'f')); ok('mix none', mix(base.encode(), parse(r.work(f)), lambda k: False).decode(), base)
ok('commit one line', r.commit([f], 'extra only', {'f': lambda k: k == ('+', 21)}).ok); ok('only that line', r.blob('HEAD', 'f').decode(), base.replace('line 20\n', 'line 20\nextra\n')); ok('file on disk untouched', rd(r, 'f').startswith('line 1\nTWO\n')); ok('rest is open', keys(parse(r.work(F(r, 'f')))), {('-', 2), ('+', 2), ('-', 31)})
ok('throw a line away', r.discard_lines(F(r, 'f'), lambda k: k == ('-', 31)).ok); ok('it is back', rd(r, 'f').endswith('line 30\n') and 'TWO' in rd(r, 'f'))
w(r, 'n', 'a\nb\nc'); ok('no newline at the end', r.commit([F(r, 'n')], 'n', {'n': lambda k: k[0] == '+' and k[1] == 3}).ok); ok('joined well', r.blob('HEAD', 'n'), b'a\nb\nc')
w(r, 'new', '1\n2\n3\n'); ok('part of a new file', r.commit([F(r, 'new')], 'new', {'new': lambda k: k == ('+', 2)}).ok); ok('only line 2', r.blob('HEAD', 'new'), b'2\n'); os.chmod(r.path('x'), 0o755); w(r, 'x', '#!/bin/sh\n1\n2\n'); r.commit([F(r, 'x')], 'x', {'x': lambda k: k[1] == 2}); ok('part of x', r.blob('HEAD', 'x'), b'#!/bin/sh\n1\n')
w(r, 'crlf', b'a\r\nb\r\nc\x0bd\n\xff\n'); r.commit([F(r, 'crlf')], 'crlf'); w(r, 'crlf', b'a\r\nB\r\nc\x0bd\n\xfe\n'); r.commit([F(r, 'crlf')], 'part', {'crlf': lambda k: k[1] == 2}); ok('odd bytes', r.blob('HEAD', 'crlf'), b'a\r\nB\r\nc\x0bd\n\xff\n')
w(r, 'dash', '-- a\n++ b\n@@ -1 +1 @@\n'); r.commit([F(r, 'dash')], 'd'); w(r, 'dash', 'z\n'); ok('lines that look like a diff', keys(parse(r.work(F(r, 'dash')))), {('-', 1), ('-', 2), ('-', 3), ('+', 1)})
# amend, undo, discard, ignore
n = len(subj(r)); w(r, 'am', '1'); ok('amend', r.commit([F(r, 'am')], 'new words', amend=True).ok); ok('no new commit', (len(subj(r)), subj(r)[0]), (n, 'new words')); ok('amend only words', r.commit([], 'again', amend=True).ok); ok('undo', r.undo().ok); ok('undone', len(subj(r)), n - 1); ok('work is kept', 'am' in [f.f for f in r.status().files])
fs = [f for f in r.status().files]; w(r, 'f', 'lost?\n'); ok('discard', r.discard(r.status().files).ok); ok('all clean', r.status().files, []); T = H + '/.local/share/Trash/files'; ok('in the trash', any(open(f'{T}/{x}', 'rb').read() == b'lost?\n' for x in os.listdir(T)))
r1 = new('c'); w(r1, 'q', '1'); r1.commit(r1.status().files, 'q'); ok('undo the very first', r1.undo().ok); ok('q is back', [f.f for f in r1.status().files], ['q']); sh('add', 'q', d=r1.d); ok('discard without commits', r1.discard(r1.status().files).ok); ok('empty', r1.status().files, [])
w(r, 'log/a.log', 'x'); r.ignore('*.log'); r.ignore('*.log'); ok('ignored', [f.f for f in r.status().files], ['.gitignore']); ok('once', rd(r, '.gitignore'), '*.log\n')
# a hook says no
os.makedirs(r.dir() + '/hooks', exist_ok=True); h = r.dir() + '/hooks/pre-commit'; open(h, 'w').write('#!/bin/sh\necho "tests failed" >&2; exit 1\n'); os.chmod(h, 0o755); x = r.commit(r.status().files, 'hook'); ok('hook stops it', (x.ok, said(x)), (False, 'tests failed')); ok('no leftovers', [x for x in os.listdir(r.dir()) if 'devzos' in x], []); os.unlink(h); r.commit(r.status().files, 'ok')
# rewrite history
r = new('h', {'a': '1'}); [C(r, f'f{i}', str(i), f'c{i}') for i in range(1, 5)]; L = lambda: subj(r)[::-1]; sha = lambda s: next(c.h for c in r.log('HEAD') if c.s == s); w(r, 'a', 'dirty'); ok('reword', r.rewrite('reword', sha('c2'), 'two "quoted" $x\n\nbody').ok); ok('words', L(), ['first', 'c1', 'two "quoted" $x', 'c3', 'c4']); ok('body', r.log()[2].b, 'body'); ok('open work is kept', rd(r, 'a'), 'dirty')
ok('move up', r.rewrite('up', sha('c3')).ok); ok('order', L()[-2:], ['c4', 'c3']); ok('move down', r.rewrite('down', sha('c3')).ok); ok('order 2', L()[-2:], ['c3', 'c4']); ok('squash', r.rewrite('squash', sha('c4'), 'c3 and c4').ok); ok('joined', L(), ['first', 'c1', 'two "quoted" $x', 'c3 and c4']); ok('files of both', len(r.files('HEAD^', 'HEAD')), 2); ok('first one too', r.rewrite('reword', sha('first'), 'start').ok); ok('start', L()[0], 'start'); ok('top cannot go up', r.rewrite('up', sha('c3 and c4')).ok, False); ok('first cannot go down', r.rewrite('down', sha('start')).ok, False)
# merge with a clash, both ways out
def clash(n): r = new(n, {'f': 'a\nb\nc\n', 'del': 'x\n'}); sh('switch', '-qc', 'side', d=r.d); w(r, 'f', 'a\nSIDE\nc\n'); w(r, 'del', 'changed\n'); r.commit(r.status().files, 'side'); r.switch('main'); w(r, 'f', 'a\nMAIN\nc\n'); os.unlink(r.path('del')); r.commit(r.status().files, 'main'); return r
r = clash('m1'); ok('told before', r.preview('side'), (1, ['del', 'f'])); ok('clash', r.git('merge', '--no-edit', 'side').ok, False); ok('op', r.op(), 'merge'); u = {f.f: r.marks(f) for f in r.status().files if f.clash}; ok('marks', u, {'f': 1, 'del': -1}); ok('cannot go on', r.go_on().ok, False); w(r, 'f', 'a\nBOTH\nc\n'); ok('take theirs', r.take(F(r, 'del'), 'theirs').ok); ok('go on', r.go_on().ok); ok('merged', (r.op(), len(r.log()[0].ps), rd(r, 'f'), rd(r, 'del')), (None, 2, 'a\nBOTH\nc\n', 'changed\n'))
r = clash('m2'); r.git('merge', '--no-edit', 'side'); r.take(F(r, 'f'), 'ours'); ok('take ours, deleted', r.take(F(r, 'del'), 'ours').ok); ok('on', r.go_on().ok); ok('ours', (rd(r, 'f'), os.path.exists(r.path('del'))), ('a\nMAIN\nc\n', False))
r = clash('m3'); r.git('merge', 'side'); ok('stop', r.stop().ok); ok('as before', (r.op(), r.status().files), (None, [])); ok('rebase clash', r.git('rebase', 'side').ok, False); ok('op rebase', r.op(), 'rebase'); [r.take(f, 'theirs') for f in r.status().files if f.clash]; ok('rebase on', r.go_on().ok); ok('line', subj(r), ['main', 'side', 'first']); ok('no op', r.op(), None)
r = clash('m4'); ok('squash clash', r.git('merge', '--squash', 'side').ok, False); ok('op squash', r.op(), 'squash'); [r.take(f, 'theirs') for f in r.status().files if f.clash]; ok('squash on', r.go_on().ok); ok('one parent', len(r.log()[0].ps), 1)
r = clash('m5'); ok('cherry clash', r.git('cherry-pick', 'side').ok, False); ok('op cherry', r.op(), 'cherry-pick'); [r.take(f, 'ours') for f in r.status().files if f.clash]; ok('nothing left of it', r.go_on().ok); ok('clean again', (r.op(), subj(r)), (None, ['main', 'first'])); ok('revert', r.git('revert', '--no-edit', 'HEAD').ok); ok('reverted', rd(r, 'f'), 'a\nb\nc\n')
# branches with open work
r = new('s', {'f': '1\n', 'g': '1\n'}); sh('branch', 'x', d=r.d); w(r, 'f', 'mine\n'); w(r, 'u', 'new'); ok('leave', r.leave('main').ok); ok('clean', r.status().files, []); ok('stash knows its branch', [(x.br, x.s) for x in r.stashes()], [('main', 'Changes left on main')]); r.git('stash', 'pop', '-q'); C(r, 'f', 'main\n', 'm'); w(r, 'f', 'open\n'); x = r.switch_with('x'); ok('clash on the way', (r.status().br, r.op()), ('x', 'stash')); ok('the stash is safe', len(r.stashes()), 1); r.take(F(r, 'f'), 'theirs'); ok('solved', r.go_on().ok); ok('open work', (rd(r, 'f'), F(r, 'f').xy), ('open\n', 'M.'))
r.discard(r.status().files); w(r, 'g', 'bring\n'); w(r, 'f', '1\n'); ok('bring', r.switch_with('main').ok); ok('brought', (r.status().br, rd(r, 'g')), ('main', 'bring\n'))
# server
sh('init', '-q', '--bare', H + '/srv.git'); r = new('p', {'f': '1\n'}); sh('remote', 'add', 'origin', H + '/srv.git', d=r.d); ok('not there yet', r.status().up, ''); ok('publish', r.push(r.status()).ok); ok('linked', (r.status().up, r.status().up_ok), ('origin/main', True)); sh('tag', '-a', 'v1', '-m', 'v1', d=r.d); C(r, 'f', '2\n', 'two'); ok('ahead', r.status().ahead, 1); ok('push', r.push(r.status()).ok); ok('tag went along', sh('tag', d=H + '/srv.git'), 'v1')
sh('clone', '-q', H + '/srv.git', H + '/p2'); q = Repo(H + '/p2'); C(q, 'g', 'q\n', 'from q'); q.push(q.status()); C(r, 'h', 'r\n', 'from r'); x = r.push(r.status()); ok('rejected', bool(re.search('fetch first|non-fast-forward', x.err))); ok('fetch', r.fetch().ok); ok('both', (r.status().ahead, r.status().behind), (1, 1)); ok('pull', r.pull(r.status()).ok); ok('merged', r.status().behind, 0); ok('push 2', r.push(r.status()).ok)
old = r.txt('rev-parse', '@{u}'); r.commit([], 'changed words', amend=True); ok('force', r.push(r.status(), old).ok); q.fetch(); C(q, 'z', '1', 'z'); q.pull(q.status()); q.push(q.status()); r.commit([], 'again', amend=True); ok('never over the work of others', r.push(r.status(), r.txt('rev-parse', '@{u}')).ok, False)
q.git('switch', '-c', 'feat/x'); C(q, 'fx', '1', 'fx'); q.push(q.status()); r.fetch(); b = [b for b in r.branches() if b.far]; ok('branch of the server', [x.n for x in b], ['origin/feat/x']); ok('take it', r.switch('origin/feat/x', True).ok); ok('tracks', (r.status().br, r.status().up), ('feat/x', 'origin/feat/x')); ok('default', r.default(), 'main')
q.git('switch', '-c', 'mine', '--track', 'origin/feat/x'); ok('other name there', q.target(q.status()), ('origin', 'feat/x'))
# small things
for u, v in (('git@github.com:a/b.git', 'https://github.com/a/b'), ('https://tok@github.com/a/b.git', 'https://github.com/a/b'), ('ssh://git@gitlab.com:22/g/s/b', 'https://gitlab.com/g/s/b'), (H + '/srv.git', None)): ok('url ' + u, weburl(u), v)
ok('slug', (slug('git@github.com:a/b.git'), slug('https://gitlab.com/a/b')), ('a/b', None)); ok('addresses', [address(x) for x in ('a/b', '--upload-pack=x', 'ext::sh', 'https://x.y/z', 'git@h:a/b', '-x@h:a', '/etc', 'file:///x')], ['https://github.com/a/b.git', None, None, 'https://x.y/z', 'git@h:a/b', None, None, None]); ok('no password in messages', 'tok' in said(bad('fatal: https://tok@h/x failed')), False)
s1 = r.sign(); ok('same sign', r.sign(), s1); w(r, 'f', 'sign\n'); ok('new sign', r.sign() != s1)
shutil.rmtree(H); print(f'{N[0]} checks, {bad_} wrong'); sys.exit(bad_ > 0)
