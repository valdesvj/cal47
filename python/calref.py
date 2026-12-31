"""calref.py - CAL47 reference: the same arithmetic as the RPN program, step for step.
Dates are Julian Day Numbers (JDN, integers), proleptic Gregorian. Day of week 1 = Monday .. 7 = Sunday
(the C47's julianDayToDayOfWeek: JDN mod 7 + 1). Rule from WOY#: fdow = first day of week, fwyd = the
day that decides week 1 (ISO 1.4, US 7.6, ME 6.5)."""


def ip(x):                      # the C47's IP: truncation toward zero (exact fractions here)
    from fractions import Fraction
    return int(Fraction(x)) if x >= 0 else -int(-Fraction(x))


def jdn(y, m, d):               # Fliegel and Van Flandern (LBL 21 in CAL47)
    from fractions import Fraction as F
    a = ip(F(m - 14, 12))
    return ip(F(1461 * (y + 4800 + a), 4)) + ip(F(367 * (m - 2 - 12 * a), 12)) \
        - ip(F(3 * ip(F(y + 4900 + a, 100)), 4)) + d - 32075


def ymd(j):                     # the inverse (LBL 20 in CAL47)
    from fractions import Fraction as F
    l = j + 68569
    n = ip(F(4 * l, 146097))
    l = l - ip(F(146097 * n + 3, 4))
    i = ip(F(4000 * (l + 1), 1461001))
    l = l - ip(F(1461 * i, 4)) + 31
    k = ip(F(80 * l, 2447))
    d = l - ip(F(2447 * k, 80))
    l = ip(F(k, 11))
    return 100 * (n - 49) + i + l, k + 2 - 12 * l, d


def dow(j): return j % 7 + 1


def week(sow, fdow, fwyd):      # LBL 25: the week number of the row that starts on sow
    rdow = sow + (fwyd - fdow) % 7
    y = ymd(rdow)[0]
    j1 = jdn(y, 1, 1)
    r1 = j1 + (fwyd - dow(j1)) % 7
    return (rdow - r1) // 7 + 1


def month(y, m, fdow, fwyd):
    """The grid: (title, header day numbers, [(row, col, day)], [(row, week)])."""
    j1 = jdn(y, m, 1)
    ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
    dim = jdn(ny, nm, 1) - j1
    s = (dow(j1) - fdow) % 7
    cells = [((s + i) // 7, (s + i) % 7, i + 1) for i in range(dim)]
    rows = (s + dim + 6) // 7
    weeks = [(r, week(j1 - s + 7 * r, fdow, fwyd)) for r in range(rows)]
    head = [(fdow - 1 + c) % 7 + 1 for c in range(7)]
    return head, cells, weeks


def fw_week(jd, fdow, fwyd):    # the firmware's getWeekOfYear (dateTime.c), as written
    md = lambda a, b: a % b
    sow = jd - md(dow(jd) - fdow, 7)
    rdow = sow + md(fwyd - fdow, 7)
    y = ymd(rdow)[0]
    j1 = jdn(y, 1, 1)
    d = md(dow(j1), 7)
    if fwyd < d:
        j1 += 7
    j1 -= md(d - fdow, 7)
    return (sow - j1) // 7 + 1


def moon(y, m):
    """The moon phases of month y/m as LBL 85 draws them: [(day, phase)], phase 0 new moon, 1 first quarter, 2 full
    moon, 3 last quarter. The days are in UT. Meeus, Astronomical Algorithms, ch. 49, the mean phase (49.1, without the
    T^2 terms) and the largest of its corrections: sin M', sin M, sin 2M', sin 2F, sin(M' - M), sin(M' + M) and, for the
    quarters, W = +-0.003. 1900-2100: at most 0.16 h from Meeus's full series; 13 of 10000 phases on another day.
    The same steps as LBL 85: six phases from the quarter index q of day 0 of the month (+ 40000, so IP is a floor)."""
    from math import sin, radians
    d0 = jdn(y, m, 1) - 1
    ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
    dim = jdn(ny, nm, 1) - d0 - 1
    q = ip((d0 - 2451550.09766) / 29.530588861 * 4 + 40000)
    out = []
    for q in range(q, q + 6):
        k = q / 4 - 10000
        t = q % 4; odd = t % 2
        s = lambda a: sin(radians(a % 360))
        M = k * 29.1053567 + 2.5534
        Mp = k * 385.81693528 + 201.5643
        F = k * 390.67050284 + 160.7108
        j = k * 29.530588861 + 2451550.09766
        j += s(Mp) * (odd * -0.2213 - 0.4067) + s(M) * 0.172 + s(2 * Mp) * (odd * -0.0075 + 0.0161)
        j += s(2 * F) * 0.0104 + s(Mp - M) * (odd * -0.0029 + 0.0074) + s(Mp + M) * (odd * -0.0067 - 0.0051)
        j += (2 - t) * odd * 0.003
        d = ip(j + 0.5) - d0
        if 0 < d <= dim:
            out.append((d, t))
    return out
