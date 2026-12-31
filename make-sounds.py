#!/usr/bin/python3
# Makes the devzOS sounds. No recordings: every tone is worked out here.   make-sounds.py FOLDER
# Short electronic plucks, a soft push of bass, and an echo that goes from left to right. Mostly D, A and E, so they
# sound like one family. In goes up, out goes down.
import math, os, struct, sys
SR = 48000; TAU = 2 * math.pi
def hz(n): return 440 * 2 ** ((n - 69) / 12)  # a MIDI number: 62 is D4
D3, A3, B3, D4, E4, FS4, A4, B4, D5, E5, FS5, A5, B5 = map(hz, (50, 57, 59, 62, 64, 66, 69, 71, 74, 76, 78, 81, 83))

class Sound:
    def __init__(s, secs): s.n = int(secs * SR); s.l = [0.0] * s.n; s.r = [0.0] * s.n
    def add(s, at, x, vol=1.0, pan=0.0):
        a = int(at * SR); gl, gr = vol * math.cos((pan + 1) * math.pi / 4), vol * math.sin((pan + 1) * math.pi / 4)
        for i in range(min(len(x), s.n - a)): s.l[a + i] += x[i] * gl; s.r[a + i] += x[i] * gr
        return s
    def pluck(s, at, f, vol=1.0, pan=0.0, secs=.5, bright=1.0, hold=1.0):
        """An electronic pluck: opens bright and closes at once, like a filter shutting"""
        n = min(int(secs * SR), s.n - int(at * SR)); x = [0.0] * n
        for m in range(1, 13):
            if f * m > 8000: break
            k = (5 + 9 * (m - 1) / bright) / hold; w1, w2 = TAU * f * m * .9985 / SR, TAU * f * m * 1.0015 / SR; q = math.exp(-k / SR); e = 1 / m ** 1.25
            for i in range(n): x[i] += e * (math.sin(w1 * i) + math.sin(w2 * i + .7)); e *= q
        up, dn = int(.004 * SR), int(.03 * SR)
        for i in range(min(up, n)): x[i] *= i / up
        for i in range(min(dn, n)): x[n - 1 - i] *= i / dn
        return s.add(at, x, vol * .5, pan)
    def sub(s, at, vol=1.0, f=62.0):  # a soft push from below
        ph = 0.0; x = []
        for i in range(int(.28 * SR)): t = i / SR; ph += TAU * f * (1 + 1.6 * math.exp(-t * 40)) / SR; x.append(math.sin(ph) * math.exp(-t * 14) * min(1, t * 400))
        return s.add(at, x, vol)
    def echo(s, gap, back=.34, times=4):
        """Answers left, then right, each one darker"""
        l, r = s.l[:], s.r[:]; src = [(a + b) * .5 for a, b in zip(l, r)]
        for t in range(1, times + 1):
            d = int(gap * t * SR); lp = 0.0; o, u = (s.l, s.r) if t % 2 else (s.r, s.l); g = back ** t; new = [0.0] * s.n
            for i in range(s.n): lp += .3 * (src[i] - lp); new[i] = lp
            src = new
            for i in range(s.n - d): o[i + d] += g * new[i]; u[i + d] += .3 * g * new[i]
        return s
    def save(s, path, loud):
        # the same loudness for all: the loudest 100 ms decides, and no peak goes over the top
        w = SR // 10; best = max(sum(s.l[i] ** 2 + s.r[i] ** 2 for i in range(a, min(a + w, s.n))) / (2 * w) for a in range(0, s.n, w // 2)); g = min(loud / math.sqrt(best), .7 / max(max(map(abs, s.l)), max(map(abs, s.r)))); f = int(.12 * SR); d = bytearray(int(.03 * SR) * 4)
        for i in range(s.n): e = g * min(1.0, (s.n - i) / f) * 32767; d += struct.pack('<hh', int(s.l[i] * e), int(s.r[i] * e))
        with open(path, 'wb') as o: o.write(b'RIFF' + struct.pack('<I', 36 + len(d)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 2, SR, SR * 4, 4, 16) + b'data' + struct.pack('<I', len(d)) + d)

def line(secs, notes, sub=None, gap=.12, back=.4, bright=2.2):
    s = Sound(secs)
    for i, (t, f, v, h) in enumerate(notes): s.pluck(t, f, v * .5, (-.25, .25)[i % 2], secs, bright, h)
    if sub is not None: s.sub(sub, .8)
    return s.echo(gap, back, 5)
ALL = dict(charge=lambda: line(1.5, ((0, D4, .7, .5), (.09, A4, .7, .5), (.18, D5, .8, 1.2), (.18, E5, .5, 1.4)), 0), unplug=lambda: line(1.1, ((0, D5, .6, .4), (.09, A4, .7, .5), (.18, D4, .8, .9)), .18),
    full=lambda: line(2.1, ((0, D4, .6, .5), (.09, A4, .6, .5), (.18, E5, .6, .5), (.36, D4, .6, 1.8), (.36, FS5, .5, 1.8), (.36, A5, .35, 1.8)), .36), low=lambda: line(1.4, ((0, FS4, .8, .6), (.12, B3, .9, .8), (.48, FS4, .5, .6), (.6, B3, .6, .8)), 0, .12, .25, 1.4),
    usb_in=lambda: line(.8, ((0, A4, .6, .3), (.06, D5, .8, .6)), 0, .09, .3), usb_out=lambda: line(.8, ((0, D5, .6, .3), (.06, A4, .8, .6)), .06, .09, .3), eject=lambda: line(1.1, ((0, A4, .5, .3), (.06, D5, .5, .3), (.12, A5, .6, .7)), None, .09, .4),
    net_on=lambda: line(1.0, ((0, E5, .6, .3), (.12, B5, .6, .5)), None, .08, .5), net_off=lambda: line(1.0, ((0, B4, .6, .3), (.12, E4, .7, .6)), None, .08, .35),
    login=lambda: line(2.8, ((0, D3, .7, 3), (0, A3, .5, 3), (.18, D4, .5, .6), (.27, A4, .5, .6), (.36, E5, .5, .6), (.54, FS5, .5, 2.4), (.54, A4, .5, 2.4)), .0, .135, .42))
LOUD = dict(charge=.11, unplug=.09, full=.11, low=.12, usb_in=.09, usb_out=.09, eject=.09, net_on=.08, net_off=.08, login=.11)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n, f in ALL.items(): f().save(f'{o}/{n}.wav', LOUD[n])
