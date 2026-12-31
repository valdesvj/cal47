import sys, os, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'python'))
from calref import jdn, ymd, dow, week, month, fw_week

bad = 0
d0 = datetime.date(1583, 1, 1)
for k in range(0, (datetime.date(2600, 12, 31) - d0).days):
    d = d0 + datetime.timedelta(k)
    j = jdn(d.year, d.month, d.day)
    assert j == d.toordinal() + 1721425, d
    assert ymd(j) == (d.year, d.month, d.day), d
    assert dow(j) == d.isoweekday(), d
    sow = j - (dow(j) - 1) % 7
    assert week(sow, 1, 4) == d.isocalendar()[1], d          # ISO
    us = int(d.strftime('%U'))                                 # check US: week 1 holds 1 Jan
    jan1 = datetime.date(d.year, 1, 1)
    if fw_week(j, 1, 4) != d.isocalendar()[1]: bad += 1
print('JDN, Y/M/D, weekday, ISO weeks: OK 1583-2600')
print('firmware getWeekOfYear wrong ISO weeks in that span:', bad)
# a few firmware misses
n = 0
for y in range(2020, 2031):
    for k in range(0, 10):
        d = datetime.date(y, 1, 1) + datetime.timedelta(k)
        j = jdn(d.year, d.month, d.day)
        if fw_week(j, 1, 4) != d.isocalendar()[1] and n < 6:
            print('  ', d, d.strftime('%a'), 'firmware', fw_week(j, 1, 4), 'ISO', d.isocalendar()[1]); n += 1
# US and ME: the week holding 1 Jan is week 1
for fd, fw in ((7, 6), (6, 5)):
    for y in range(1600, 2600):
        j1 = jdn(y, 1, 1)
        assert week(j1 - (dow(j1) - fd) % 7, fd, fw) == 1
print('US and ME: 1 Jan always in week 1: OK')
print(month(2026, 12, 1, 4))

# the moon phases (LBL 85): against Meeus's full series of ch. 49 (no planetary terms), every month 1900-2100
from math import sin, cos, radians as R, floor
from calref import moon


def meeus(k):
    """Meeus, Astronomical Algorithms, ch. 49: the JDE of phase k (k + 0, .25, .5, .75: new, first, full, last), all
    his periodic terms but the 14 planetary ones."""
    T = k / 1236.85
    J = 2451550.09766 + 29.530588861 * k + 0.00015437 * T * T
    E = 1 - 0.002516 * T
    M = R(2.5534 + 29.10535670 * k); Mp = R(201.5643 + 385.81693528 * k); F = R(160.7108 + 390.67050284 * k)
    O = R(124.7746 - 1.56375588 * k)
    q = round((k - floor(k)) * 4) % 4
    if q % 2 == 0:
        c = [-0.40720, 0.17241 * E, 0.01608, 0.01039, 0.00739 * E, -0.00514 * E, 0.00208 * E * E, -0.00111, -0.00057,
             0.00056 * E, -0.00042, 0.00042 * E, 0.00038 * E, -0.00024 * E, -0.00017]
        if q == 2:
            c = [-0.40614, 0.17302 * E, 0.01614, 0.01043, 0.00734 * E, -0.00515 * E, 0.00209 * E * E, -0.00111,
                 -0.00057, 0.00056 * E, -0.00042, 0.00042 * E, 0.00038 * E, -0.00024 * E, -0.00017]
        a = [Mp, M, 2 * Mp, 2 * F, Mp - M, Mp + M, 2 * M, Mp - 2 * F, Mp + 2 * F, 2 * Mp + M, 3 * Mp, M + 2 * F,
             M - 2 * F, 2 * Mp - M, O]
        J += sum(x * sin(y) for x, y in zip(c, a))
    else:
        c = [-0.62801, 0.17172 * E, -0.01183 * E, 0.00862, 0.00804, 0.00454 * E, 0.00204 * E * E, -0.00180, -0.00070,
             -0.00040, -0.00034 * E, 0.00032 * E, 0.00032 * E, -0.00028 * E * E]
        a = [Mp, M, Mp + M, 2 * Mp, 2 * F, Mp - M, 2 * M, Mp - 2 * F, Mp + 2 * F, 3 * Mp, 2 * Mp - M, M + 2 * F,
             M - 2 * F, Mp + 2 * M]
        J += sum(x * sin(y) for x, y in zip(c, a))
        W = 0.00306 - 0.00038 * E * cos(M) + 0.00026 * cos(Mp) - 0.00002 * cos(Mp - M) + 0.00002 * cos(Mp + M) \
            + 0.00002 * cos(2 * F)
        J += W if q == 1 else -W
    return J


# Meeus's examples 49.a (new moon, 1977 Feb 18 3:37 TD) and 49.b (last quarter, 2044 Jan 21 23:47 TD); meeus() leaves
# out his 14 planetary terms (A1-A14), under 0.001 day
assert abs(meeus(-283) - 2443192.65118) < 0.001 and (18, 0) in moon(1977, 2)
assert abs(meeus(544.75) - 2467636.49186) < 0.001 and (21, 3) in moon(2044, 1)
want = {}
for i in range(-4 * 1250, 4 * 1250):              # k from 1899 to 2101
    j = floor(meeus(i / 4) + 0.5)
    y, m, d = ymd(j)
    want.setdefault((y, m), []).append((d, i % 4))
miss = total = 0
for y in range(1900, 2101):
    for m in range(1, 13):
        got, w = moon(y, m), want[(y, m)]
        assert 3 <= len(got) <= 5 and [t for _, t in got] == [(got[0][1] + i) % 4 for i in range(len(got))], (y, m)
        total += len(w); miss += len(set(w) ^ set(got)) / 2
assert miss / total < 0.002, (miss, total)
print('moon phases 1900-2100: %d of %d on another day than Meeus\'s full series' % (miss, total))
