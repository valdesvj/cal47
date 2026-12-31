"""Run CAL47.txt in Almanac 47's c47sim (python/c47sim.py) and compare every screen with python/calref.py.
Commands c47sim does not model are swapped before the run: →REAL (no-op: c47sim numbers are reals),
WSIZE# (64), WSIZE IND 28 (WSIZE 64), WDAY (ⅅ→J 7 MOD 1 +: the firmware's julianDayToDayOfWeek), and the week
rule: the calculator's setting is modelled by R99, so WOY# becomes RCL 99 and WOYISO / WOYUS / WOYME store
1.4 / 7.6 / 6.5 in it. VERS (the model, release and commit as a string, "C47 ..." or "R47 ...") becomes the
string "C47 00.109.05", or "R47 00.109.05" for the R47 run. WOY (the week number of the date in X, by the calculator's rule) becomes XEQ "WY", a
routine appended here that counts the weeks from R99 as the fixed firmware does (c43 !2139); the firmware test
runs the real WOY. The listing's indentation is taken away first. The four moon phase glyphs (c43 !2024, newer than
Almanac 47's stdfont.py) come from python/moonglyphs.py; their days from calref.moon.
Usage: python3 tests/test_cal47.py [--png DIR]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ALM = os.environ.get('ALMANAC47', os.path.expanduser('~/opt/almanac47'))
if not os.path.isdir(ALM): ALM = '/tmp/src/almanac47'
sys.path.insert(0, os.path.join(ALM, 'python')); sys.path.insert(0, os.path.join(HERE, '..', 'python'))
from c47sim import Calc
from calref import jdn, ymd, month, dow, moon
import moonglyphs
moonglyphs.add()

SRC = open(os.path.join(HERE, '..', 'CAL47.txt')).read()
UP, DN, K4, K6, K8, K2, K5, K1, K0 = 51, 61, 62, 64, 53, 73, 63, 72, 82
F1, F2, F3, F4, F5, F6 = 11, 12, 13, 14, 15, 16          # the softkeys: view, MOON, WEEK#, rule, TODAY, END
RULE_NEXT = {1.4: 7.6, 7.6: 6.5, 6.5: 1.4}               # the rule key: ISO -> US -> ME -> ISO

# WOY for c47sim: the week's decision day (R99: first day + decision day / 10), then weeks from its January 1st
WOY_SIM = """LBL "WY"
ⅅ→J
STO 92
7
MOD
1
+
RCL 99
IP
-
7
MOD
RCL 92
X<>Y
-
RCL 99
FP
10
×
RCL 99
IP
-
7
MOD
+
STO 93
J→ⅅℸ
DROP
STO 94
MONTH
1
-
30.44
×
IP
RCL 93
X<>Y
-
RCL 94
DAY
-
15
+
ENTER
J→ⅅℸ
DROP
DAY
-
1
+
RCL 93
X<>Y
-
7
÷
IP
1
+
RTN
"""

def program(model='C47'):
    t = '\n'.join(l.strip() for l in SRC.split('\n'))
    assert t.count('\nVERS\n') == 1
    t = t.replace('\nVERS\n', '\n"%s 00.109.05"\n' % model)
    t = t.replace('\n→REAL\n', '\n').replace('\nWDAY\n', '\nⅅ→J\n7\nMOD\n1\n+\n').replace('\nWOY#\n', '\nRCL 99\n')
    for name, v in (('WOYISO', '1.4'), ('WOYUS', '7.6'), ('WOYME', '6.5')):
        assert t.count('\n%s\n' % name) == 1, name
        t = t.replace('\n%s\n' % name, '\n%s\nSTO 99\nDROP\n' % v)
    assert t.count('\nWOY\n') == 1 and t.endswith('\nEND\n')
    t = t.replace('\nWOY\n', '\nXEQ "WY"\n')[:-4] + WOY_SIM + 'END\n'
    return t.replace('\nWSIZE#\n', '\n64\n').replace('\nWSIZE IND 28\n', '\nWSIZE 64\n')

def run(label, today, rule, keys, model='C47'):
    from decimal import Decimal
    c = Calc(program(model)); c.clock = today; c.keys = list(keys); c.ws = 64
    c.reg['99'] = Decimal(str(rule))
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

def check_frame(frame, y, m, today, rule, weeks, moons=0):
    """The frame has a black box (XOR) exactly when today is in month y/m, and ink in every day cell; with moons,
    the phase glyph of calref.moon right of its day (12 columns from x + 33), and nothing there on the other days."""
    fdow, fwyd = int(rule), round((rule - int(rule)) * 10)
    head, cells, wk = month(y, m, fdow, fwyd)
    ps = pix_set(frame); x0 = 60 + 20 * weeks
    ty, tm, td = ymd(today)
    ph = dict(moon(y, m)) if moons else {}
    for r, c, d in cells:
        row = 162 - 24 * r; x = x0 + 40 * c
        cell = {(yy, xx) for (yy, xx) in ps if row + 1 <= yy < row + 19 and x + 8 <= xx < x + 33}
        want = glyphs(' %d' % d, row, x + 12 - 8 * (d >= 10))
        if (y, m, d) == (ty, tm, td):         # today: the digits white in a black 24 x 18 box
            want = {(yy, xx) for yy in range(row + 1, row + 19) for xx in range(x + 8, x + 32)} - want
        assert cell == want, ('cell', y, m, d)
        mink = {(yy, xx) for (yy, xx) in ps if row <= yy < row + 20 and x + 33 <= xx < x + 45}
        want = glyphs(moonglyphs.PHASES[ph[d]], row, x + 33) if d in ph else set()
        assert mink == want, ('moon', y, m, d, ph.get(d))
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

def box(y0, h, x0, w): return {(yy, xx) for yy in range(y0, y0 + h) for xx in range(x0, x0 + w)}

def menu_pixels(view, weeks, rule, moons=0):
    """The softkey row (rows 0-21): six labels, a line on row 21, five separators, and the keys that are
    on (MOON, WEEK#) in reverse video. F1 shows the view it goes to: 6 MON in the month view, MONTH in the other."""
    fdow = int(rule)
    want = set()
    for s, x in (('MONTH' if view else '6 MON', 8), ('MOON', 79), ('WEEK#', 140),
                 ({1: 'ISO', 6: 'ME ', 7: 'US '}[fdow], 222), ('TODAY', 276), ('END', 352)):
        want |= glyphs(s, 1, x)
    want |= box(21, 1, 0, 400)
    for x in (66, 133, 199, 266, 332): want |= box(2, 18, x, 1)
    if moons: want ^= box(2, 18, 69, 62)
    if weeks: want ^= box(2, 18, 136, 62)
    return want

def mon_pixels(y, m, today, rule):
    """The 6-month view above the menu: title, then six months 3 across in the tiny font."""
    fdow, fwyd = int(rule), round((rule - int(rule)) * 10)
    ab = 'JanFebMarAprMayJunJulAugSepOctNovDec'
    full = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
            'October', 'November', 'December']
    add = lambda k: ((y * 12 + m - 1 + k) // 12, (y * 12 + m - 1 + k) % 12 + 1)
    want = set()
    (y0, m0), (y5, m5) = add(0), add(5)
    title = '%s %d - %s %d' % (ab[3 * m0 - 3:3 * m0], y0, ab[3 * m5 - 3:3 * m5], y5)
    want |= glyphs(title, 220, 116)
    ty, tm, td = ymd(today)
    for i in range(6):
        yy, mm = add(i)
        mx = 134 * (i % 3) + 4; top = 203 - 91 * (i // 3)
        want |= glyphs(full[mm - 1].center(9), top, mx + 36, 10)
        head, cells, _ = month(yy, mm, fdow, fwyd)
        for c, h in enumerate(head):
            want |= glyphs('MoTuWeThFrSaSu'[2 * h - 2:2 * h], top - 11, mx + 18 * c + 2, 10)
        for r, c, d in cells:
            row = top - 22 - 11 * r
            want |= glyphs('%d' % d, row, mx + 18 * c + 2 + (6 if d < 10 else 0), 10)
            if (yy, mm, d) == (ty, tm, td):
                want ^= box(row - 2, 11, mx + 18 * c + 1, 14)
    return want

def check_six(frame, y, m, today, rule):
    """The 6-month view of month y/m: the half year that holds it, January-June or July-December."""
    m -= (m - 1) % 6
    ps = set(frame)
    got = {p for p in ps if p[0] >= 22}
    assert got == mon_pixels(y, m, today, rule), ('6-month view', y, m, rule)

def check_menu(frame, view, weeks, rule, moons=0):
    got = {p for p in set(frame) if p[0] < 22}
    assert got == menu_pixels(view, weeks, rule, moons), ('menu', view, weeks, rule, moons)


def states(keys, start, ym, today_ym):
    """The state after each key but the last (END): the view, WEEK#, MOON, the rule, the month shown."""
    st = dict(start, ym=ym); out = [dict(st)]
    for k in keys[:-1]:
        (y, m), six = st['ym'], st['view'] == 1
        step = lambda n: (lambda t: (t // 12, t % 12 + 1))(y * 12 + m - 1 + n)
        if k in (UP, K4): st['ym'] = step(-6 if six else -1)
        elif k in (DN, K6): st['ym'] = step(6 if six else 1)
        elif k == K8: st['ym'] = step(-12)
        elif k == K2: st['ym'] = step(12)
        elif k in (K5, F5): st['ym'] = today_ym
        elif k in (K1, F3): st['w'] = 1 - st['w']
        elif k == F1: st['view'] = 1 - st['view']
        elif k == F2: st['moon'] = 1 - st['moon']
        elif k == F4: st['rule'] = RULE_NEXT[st['rule']]
        out.append(dict(st))
    return out


def check(f, s, today):
    """One screen against its state: the view, then the menu."""
    y, m = s['ym']
    if s['view']: check_six(f, y, m, today, s['rule'])
    else: check_frame(f, y, m, today, s['rule'], s['w'], s['moon'])
    check_menu(f, s['view'], s['w'], s['rule'], s['moon'])

def png(frame, path, scale=2):
    from PIL import Image
    im = Image.new('L', (400 * scale, 240 * scale), 235)
    for (yy, xx) in frame:
        for a in range(scale):
            for b in range(scale):
                im.putpixel((xx * scale + b, (239 - yy) * scale + a), 20)
    im.save(path)

# the softkey run, also in tests/test_cal47_fw.py
SOFTKEYS = [F1, DN, DN, UP, K8, K2, K2, K5, F3, F4, UP, F1, F2, F4, F3, DN, F1, K6, F2, F5, F1, F4, F2, DN, F6]

if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
    if out: os.makedirs(out, exist_ok=True)
    today = jdn(2026, 12, 8)
    n = 0
    for rule in (1.4, 7.6, 6.5):
        for weeks in (0, 1):                  # 1: the WEEK# key (key 1) first, as cal -w
            keys = [K1] * weeks + [UP, UP, DN, DN, DN, K8, K2, K5, K4, K6, K1, K1, K0]
            c = run('CAL47', today, rule, keys)
            seq = [(2026, 12)]
            ym = (2026, 12); w = 0; ws = [w]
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
            assert not any(k for k in c.reg if k.isdigit() and 10 <= int(k) <= 38), 'registers left'
            assert c.grmod == 0 and c.grfnt == 20
            if out and weeks and rule == 1.4:
                os.makedirs(out, exist_ok=True)
                png(c.frames[1], os.path.join(out, 'cal47_w_iso.png'))
            if out and not weeks:
                png(c.frames[0], os.path.join(out, 'cal47_%s.png' % {1.4: 'iso', 7.6: 'us', 6.5: 'me'}[rule]))
    # a run of months over several years, every rule
    for rule in (1.4, 7.6, 6.5):
        keys = [DN] * 30 + [K1] + [UP] * 40 + [K0]
        c = run('CAL47', jdn(2023, 1, 15), rule, keys)
        ym = (2023, 1); w = 0
        check_frame(c.frames[0], 2023, 1, jdn(2023, 1, 15), rule, 0); n += 1
        for f, k in zip(c.frames[1:], keys[:-1]):
            y, m = ym
            if k == DN: ym = (y + 1, 1) if m == 12 else (y, m + 1)
            elif k == UP: ym = (y - 1, 12) if m == 1 else (y, m - 1)
            else: w = 1 - w
            check_frame(f, ym[0], ym[1], jdn(2023, 1, 15), rule, w); n += 1
    # the softkeys: the 6-month view (F1), its scrolling, WEEK#, the rule key, back to the month (F1), MOON (F2)
    # in the month view and in the 6-month view, today, end
    for rule in (1.4, 7.6, 6.5):
        today = jdn(2026, 12, 18)
        keys = SOFTKEYS
        c = run('CAL47', today, rule, keys)
        sts = states(keys, dict(view=0, w=0, moon=0, rule=rule), (2026, 12), (2026, 12))
        assert len(c.frames) == len(sts), (len(c.frames), len(sts))
        for f, s in zip(c.frames, sts):
            check(f, s, today); n += 1
        assert float(c.reg['99']) == sts[-1]['rule'], ('rule setting', c.reg['99'], sts[-1]['rule'])
        assert c.s[:4] == [1, 2, 3, 4], ('stack not restored', c.s[:4])
        assert not any(k for k in c.reg if k.isdigit() and 10 <= int(k) <= 38), 'registers left'
        assert c.grmod == 0 and c.grfnt == 20
        if out and rule == 1.4:
            png(c.frames[1], os.path.join(out, 'cal47_6mon.png'))        # 6 MON, Jul 2026 - Dec 2026
            png(c.frames[10], os.path.join(out, 'cal47_6mon_us.png'))    # after the rule key: US
            png(c.frames[12], os.path.join(out, 'cal47_menu_weeks.png')) # MONTH with WEEK# on (US)
            png(c.frames[13], os.path.join(out, 'cal47_moon_us.png'))    # and MOON on (US)
    if out:                                   # 6 MON, Jan 2026 - Jun 2026: the half year before (UP)
        c = run('CAL47', jdn(2026, 12, 18), 1.4, [F1, UP, K0])
        check_six(c.frames[2], 2026, 1, jdn(2026, 12, 18), 1.4)
        png(c.frames[2], os.path.join(out, 'cal47_6mon_jan.png'))
    # the R47: the arrows at 61 (UP) and 71 (DOWN); 51 is XEQ there and does nothing
    for rule in (1.4, 7.6, 6.5):
        today = jdn(2026, 12, 18)
        keys = [71, 71, 51, 61, F1, 71, 61, 61, F1, K0]
        c = run('CAL47', today, rule, keys, 'R47')
        want = [(0, (2026, 12)), (0, (2027, 1)), (0, (2027, 2)), (0, (2027, 2)), (0, (2027, 1)), (1, (2027, 1)), (1, (2027, 7)),
                (1, (2027, 1)), (1, (2026, 7)), (0, (2026, 7))]
        assert len(c.frames) == len(want), (len(c.frames), len(want))
        for f, (view, (y, m)) in zip(c.frames, want):
            if view: check_six(f, y, m, today, rule)
            else: check_frame(f, y, m, today, rule, 0)
            check_menu(f, view, 0, rule); n += 1
        assert c.s[:4] == [1, 2, 3, 4], ('stack not restored', c.s[:4])
    # the moon phases: MOON on, 40 months on from January 2026 (WEEK# on after 20), 58 years back, 30 months back,
    # every rule; then WEEK# and MOON off

    for rule in (1.4, 7.6, 6.5):
        today = jdn(2026, 12, 28)
        keys = [F2] + [DN] * 20 + [F3] + [DN] * 20 + [K8] * 58 + [UP] * 30 + [F3, F2, K0]
        c = run('CAL47', jdn(2026, 1, 15), rule, keys)
        sts = states(keys, dict(view=0, w=0, moon=0, rule=rule), (2026, 1), (2026, 1))
        assert len(c.frames) == len(sts), (len(c.frames), len(sts))
        for f, s in zip(c.frames, sts):
            check(f, s, jdn(2026, 1, 15)); n += 1
        assert c.s[:4] == [1, 2, 3, 4], ('stack not restored', c.s[:4])
        assert not any(k for k in c.reg if k.isdigit() and 10 <= int(k) <= 38), 'registers left'
    if out:                                   # MOON on, December 2026, today the 28th (ISO)
        c = run('CAL47', jdn(2026, 12, 28), 1.4, [F2, K0])
        check(c.frames[1], dict(view=0, w=0, moon=1, rule=1.4, ym=(2026, 12)), jdn(2026, 12, 28))
        png(c.frames[1], os.path.join(out, 'cal47_moon.png'))
    print('CAL47: %d screens checked against calref (ISO, US, ME rules), stack and registers restored' % n)
