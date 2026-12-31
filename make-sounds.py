#!/usr/bin/python3
# Makes the devzOS sounds. No recordings: a plucked string that bends like an ektara, and drops of water, worked out sample by sample.
#   make-sounds.py FOLDER
# All of them use the same five notes (D E F# A B), so they sound like one family. In goes up, out goes down.
import math, os, random, struct, sys
SR = 48000; TAU = 2 * math.pi
D4, E4, FS4, A4, B4 = 293.66, 329.63, 369.99, 440.0, 493.88; D5, E5, FS5, A5, B5, D6 = 587.33, 659.26, 739.99, 880.0, 987.77, 1174.66

class Sound:
    def __init__(s, secs): s.n = int(secs * SR); s.l = [0.0] * s.n; s.r = [0.0] * s.n
    def add(s, at, x, vol=1.0, pan=0.0):
        a = int(at * SR); gl, gr = vol * math.cos((pan + 1) * math.pi / 4), vol * math.sin((pan + 1) * math.pi / 4)
        for i in range(min(len(x), s.n - a)): s.l[a + i] += x[i] * gl; s.r[a + i] += x[i] * gr
        return s
    def room(s, wet=.22):
        # a small room, a little different for each ear
        for ch, ds in ((s.l, (1423, 1777, 2089)), (s.r, (1511, 1693, 2179))):
            out = [0.0] * s.n
            for d in ds:
                b = [0.0] * d; k = 0; lp = 0.0
                for i in range(s.n): y = b[k]; out[i] += y; lp += .45 * (y - lp); b[k] = ch[i] + .72 * lp; k = k + 1 if k + 1 < d else 0
            for i in range(s.n): ch[i] += wet * out[i]
        return s
    def save(s, path, loud):
        # the same loudness for all: the loudest 100 ms decides, and no peak goes over the top
        w = SR // 10; best = max(sum(s.l[i] ** 2 + s.r[i] ** 2 for i in range(a, min(a + w, s.n))) / (2 * w) for a in range(0, s.n, w // 2)); g = min(loud / math.sqrt(best), .8 / max(max(map(abs, s.l)), max(map(abs, s.r)))); f = int(.08 * SR); z = int(.03 * SR); d = bytearray(z * 4)
        for i in range(s.n): e = g * min(1.0, (s.n - i) / f) * 32767; d += struct.pack('<hh', int(s.l[i] * e), int(s.r[i] * e))
        with open(path, 'wb') as o: o.write(b'RIFF' + struct.pack('<I', 36 + len(d)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 2, SR, SR * 4, 4, 16) + b'data' + struct.pack('<I', len(d)) + d)

def ektara(f, secs, to=None, slide=.25, bend=.035, ring=1.0, seed=1):
    """One string: plucked a little sharp, it settles, and slides to another note when asked"""
    rnd = random.Random(seed); n = int(secs * SR); y = [0.0] * n; p = int(SR / f) + 2; ex = [rnd.uniform(-1, 1) for _ in range(p)]
    for _ in range(3): ex = [(ex[i] + ex[i - 1]) / 2 for i in range(p)]
    m = sum(ex) / p; ex = [v - m for v in ex]; keep = .5 ** (1 / (ring * .33 * f)); st = .1
    for i in range(n):
        t = i / SR; q = f * (1 + bend * math.exp(-t * 22))
        if to and t > st: q *= (to / f) ** (.5 - .5 * math.cos(math.pi * min(1, (t - st) / slide)))
        d = SR / q - .5; j = int(d); fr = d - j; k = i - j; v = ex[i] if i < p else 0.0
        if k - 2 >= 0: v += keep * .5 * ((1 - fr) * (y[k] + y[k - 1]) + fr * (y[k - 1] + y[k - 2]))
        y[i] = v
    # the gourd under the string: a soft round tone at the same pitch
    ph = 0.0
    for i in range(n):
        t = i / SR; q = f if not to or t < st else f * (to / f) ** (.5 - .5 * math.cos(math.pi * min(1, (t - st) / slide))); ph += TAU * q / SR; y[i] = .8 * y[i] + .3 * min(1, t * 200) * math.exp(-t * 5 / ring) * (math.sin(ph) + .25 * math.sin(2 * ph))
    return y
def drop(f, secs=.22, up=True, depth=.45):
    """A drop of water: a tone that jumps to its note while the bubble closes"""
    ph = 0.0; o = []
    for i in range(int(secs * SR)): t = i / SR; x = math.exp(-t * 38); q = f * (1 - depth * x if up else 1 - depth * (1 - x)); ph += TAU * q / SR; o.append(math.sin(ph) * min(1, t * 700) * math.exp(-t * 5.5 / secs * .9))
    return o
def glass(f, secs):
    """A thin glass, struck softly"""
    return [sum(a * math.sin(TAU * f * m * i / SR) * math.exp(-i / SR * k) for m, a, k in ((1, .6, 4), (2.76, .22, 7), (5.4, .07, 13))) * min(1, i / 240) for i in range(int(secs * SR))]

def charge():  # a glass fills up, faster and faster, and the string rings when it is full
    s = Sound(1.5); t = 0.0
    for i, f in enumerate((D4, E4, FS4, A4, B4, D5, E5, FS5)): s.add(t, drop(f * 1.5, .16), .3 + .03 * i, (-1) ** i * .35); t += .085 * .86 ** i
    return s.add(t, ektara(D5, .95, bend=.05), .9).add(t + .07, ektara(A5, .85, ring=.8, seed=2), .45, .25).add(t + .07, glass(D6, .8), .14, -.3)
def unplug():  # the string lets go, and one drop falls
    return Sound(.95).add(0, ektara(A4, .8, to=D4, slide=.2), .9).add(.3, drop(D5, .25, up=False), .3, .3)
def full():  # the whole tune
    s = Sound(2.2)
    for i, f in enumerate((D5, FS5, A5, D6)): s.add(.13 * i, ektara(f, 1.6 - .13 * i, seed=i), .7, -.4 + .27 * i)
    return s.add(.52, glass(D6 * 1.5, 1.4), .16, .4).add(.62, drop(A5 * 1.5, .3), .16, -.4)
def low():  # tired: two long slides down
    return Sound(1.7).add(0, ektara(D5, .75, to=B4, slide=.35), .8, -.15).add(.6, ektara(B4, 1.05, to=FS4, slide=.5), .9, .15)
def usb_in():  # tok-tok, and it sits
    return Sound(.7).add(0, drop(A4 * 1.5, .1), .5, -.4).add(.085, drop(D5 * 1.5, .12), .55, .4).add(.17, ektara(A5, .5, ring=.55), .7)
def usb_out():  # the same, backwards
    return Sound(.7).add(0, ektara(A5, .3, ring=.35), .65).add(.13, drop(D5 * 1.5, .12, up=False), .5, .4).add(.23, drop(A4 * 1.5, .2, up=False), .5, -.4)
def eject():  # it floats up: safe to take out
    s = Sound(1.0)
    for i, f in enumerate((A4, D5, FS5)): s.add(.09 * i, drop(f * 1.5, .2), .4 - .06 * i, -.3 + .3 * i)
    return s.add(.27, glass(A5, .7), .3)
def net_on():  # ripples that spread
    s = Sound(.95)
    for i, f in enumerate((E5, A5, B5)): s.add(.1 * i, drop(f, .28), .45, (-.1, .5, -.8)[i])
    return s.add(.2, ektara(E5, .7, ring=.6), .4)
def net_off(): return Sound(.8).add(0, drop(B5, .25, up=False), .4, .5).add(.12, drop(E5, .3, up=False), .45, -.5).add(.1, ektara(E4, .65, ring=.6), .45)
def login():  # good morning
    s = Sound(2.6)
    for t, f, to in ((0, A4, None), (.2, B4, D5), (.62, FS5, None), (.8, A5, None)): s.add(t, ektara(f, 1.75, to=to, slide=.16, ring=1.2, seed=int(f)), .7, (t - .4) * .7)
    return s.add(.8, glass(D6, 1.6), .13, -.4).add(.98, drop(D6, .3), .13, .5).add(.0, ektara(D4, 2.2, ring=1.6, bend=.015), .55)
ALL = dict(charge=(charge, .15), unplug=(unplug, .13), full=(full, .15), low=(low, .16), usb_in=(usb_in, .13), usb_out=(usb_out, .13), eject=(eject, .12), net_on=(net_on, .10), net_off=(net_off, .10), login=(login, .13))
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for n, (f, loud) in ALL.items(): f().room().save(f'{o}/{n}.wav', loud)
