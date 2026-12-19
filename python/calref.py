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
