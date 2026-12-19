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
