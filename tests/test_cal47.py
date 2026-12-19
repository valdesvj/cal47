"""Run CAL47.txt in Almanac 47's c47sim (python/c47sim.py) and compare every screen with python/calref.py.
Commands c47sim does not model are swapped before the run: →REAL (no-op: c47sim numbers are reals),
WOY# (the rule as a number), WSIZE# (64), WSIZE IND 28 (WSIZE 64). Usage: python3 tests/test_cal47.py [--png DIR]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ALM = os.environ.get('ALMANAC47', os.path.expanduser('~/opt/almanac47'))
if not os.path.isdir(ALM): ALM = '/tmp/src/almanac47'
sys.path.insert(0, os.path.join(ALM, 'python')); sys.path.insert(0, os.path.join(HERE, '..', 'python'))
from c47sim import Calc
from calref import jdn, ymd, month, dow

SRC = open(os.path.join(HERE, '..', 'CAL47.txt')).read()
UP, DN, K4, K6, K8, K2, K5, K1, K0 = 51, 61, 62, 64, 53, 73, 63, 72, 82

def program(rule):
    t = SRC.replace('\n→REAL\n', '\n').replace('\nWOY#\n', '\n%s\n' % rule)
    return t.replace('\nWSIZE#\n', '\n64\n').replace('\nWSIZE IND 28\n', '\nWSIZE 64\n')

def run(label, today, rule, keys):
    c = Calc(program(rule)); c.clock = today; c.keys = list(keys); c.ws = 64
    c.s = [1, 2, 3, 4]
    try:
        c.run(label, maxsteps=10**7)
    except StopIteration:
        pass
    return c

def pix_set(frame): return set(frame)

def glyphs(text, row, col, font=20):
    """The pixels ATEXT draws for text at (row, col): c47sim's own ATEXT on a blank screen."""
    g = Calc('LBL "X"\nRTN\n'); g.s = [col, row, 0, 0]; g.grfnt = font; g.grmod = 0; g.pix = []
    g.atext(text); return set(g.pix)

def check_frame(frame, y, m, today, rule, weeks):
    """The frame has a black box (XOR) exactly when today is in month y/m, and ink in every day cell."""
    fdow, fwyd = int(rule), round((rule - int(rule)) * 10)
    head, cells, wk = month(y, m, fdow, fwyd)
    ps = pix_set(frame); x0 = 60 + 20 * weeks
    ty, tm, td = ymd(today)
    for r, c, d in cells:
        row = 162 - 24 * r; x = x0 + 40 * c
        cell = {(yy, xx) for (yy, xx) in ps if row + 1 <= yy < row + 19 and x + 4 <= xx < x + 36}
        want = glyphs(' %d' % d, row, x + 12 - 8 * (d >= 10))
        if (y, m, d) == (ty, tm, td):         # today: the digits white in a black 24 x 18 box
            want = {(yy, xx) for yy in range(row + 1, row + 19) for xx in range(x + 8, x + 32)} - want
        assert cell == want, ('cell', y, m, d)
    rows_used = {r for r, _, _ in cells}
    for r in range(6):
        row = 162 - 24 * r
        wink = {(yy, xx) for (yy, xx) in ps if row + 1 <= yy < row + 19 and x0 - 40 <= xx < x0 - 8}
        wn = dict(wk).get(r)
        want = glyphs(' %d' % wn, row, x0 - 28 - 8 * (wn >= 10)) if weeks and wn else set()
        assert wink == want, ('week column', y, m, r)
    head_ok = {(yy, xx) for (yy, xx) in ps if 186 <= yy < 206 and x0 <= xx < x0 + 280}
    names = 'MoTuWeThFrSaSu'
    want = set()
    for c, k in enumerate(head):
        want |= glyphs(names[2 * k - 2:2 * k], 186, x0 + 40 * c + 9)
    assert head_ok == want, ('header', y, m)

def png(frame, path, scale=2):
    from PIL import Image
    im = Image.new('L', (400 * scale, 240 * scale), 235)
    for (yy, xx) in frame:
        for a in range(scale):
            for b in range(scale):
                im.putpixel((xx * scale + b, (239 - yy) * scale + a), 20)
    im.save(path)

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
    today = jdn(2026, 12, 8)
    n = 0
    for rule in (1.4, 7.6, 6.5):
        for label, weeks in (('CAL', 0), ('CALW', 1)):
            keys = [UP, UP, DN, DN, DN, K8, K2, K5, K4, K6, K1, K1, K0]
            c = run(label, today, rule, keys)
            seq = [(2026, 12)]
            ym = (2026, 12); w = weeks; ws = [w]
            for k in keys[:-1]:
                y, m = ym
                if k in (UP, K4): ym = (y - 1, 12) if m == 1 else (y, m - 1)
                elif k in (DN, K6): ym = (y + 1, 1) if m == 12 else (y, m + 1)
                elif k == K8: ym = (y - 1, m)
                elif k == K2: ym = (y + 1, m)
                elif k == K5: ym = (2026, 12)
                elif k == K1: w = 1 - w
                seq.append(ym); ws.append(w)
            assert len(c.frames) == len(seq), (len(c.frames), len(seq))
            for f, (y, m), w in zip(c.frames, seq, ws):
                check_frame(f, y, m, today, rule, w); n += 1
            assert c.s[:4] == [1, 2, 3, 4], ('stack not restored', c.s[:4])
            assert not any(k for k in c.reg if k.isdigit() and 10 <= int(k) <= 33), 'registers left'
            assert c.grmod == 0 and c.grfnt == 20
            if out and label == 'CALW' and rule == 1.4:
                os.makedirs(out, exist_ok=True)
                png(c.frames[0], os.path.join(out, 'cal47_w_iso.png'))
            if out and label == 'CAL' and rule in (1.4, 7.6):
                png(c.frames[0], os.path.join(out, 'cal47_%s.png' % ('iso' if rule == 1.4 else 'us')))
    # a run of months over several years, every rule
    for rule in (1.4, 7.6, 6.5):
        keys = [DN] * 30 + [K1] + [UP] * 40 + [K0]
        c = run('CAL', jdn(2023, 1, 15), rule, keys)
        ym = (2023, 1); w = 0
        check_frame(c.frames[0], 2023, 1, jdn(2023, 1, 15), rule, 0); n += 1
        for f, k in zip(c.frames[1:], keys[:-1]):
            y, m = ym
            if k == DN: ym = (y + 1, 1) if m == 12 else (y, m + 1)
            elif k == UP: ym = (y - 1, 12) if m == 1 else (y, m - 1)
            else: w = 1 - w
            check_frame(f, ym[0], ym[1], jdn(2023, 1, 15), rule, w); n += 1
    print('CAL47: %d screens checked against calref (ISO, US, ME rules), stack and registers restored' % n)
