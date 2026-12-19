"""year_mock.py - what cal -y would look like on the C47 screen (400 x 240): the 12 months in the tiny
font (GRFNT 10, 6 px a character, 8-row lines), drawn with c47sim's own ATEXT. A mockup, not RPN yet."""
import os, sys
sys.path.insert(0, os.environ.get('ALMANAC47_PY', '/tmp/src/almanac47/python'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c47sim import Calc
from calref import month, jdn, ymd

def text(pix, s, row, col, font):
    g = Calc('LBL "X"\nRTN\n'); g.s = [col, row, 0, 0]; g.grfnt = font; g.grmod = 0; g.pix = []
    g.atext(s); pix |= set(g.pix)

def year(y, today, fdow=1, fwyd=4):
    pix = set()
    text(pix, str(y), 220, 184, 20)
    names = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
             'October', 'November', 'December']
    letters = 'MTWTFSS'
    ty, tm, td = ymd(today)
    for m in range(1, 13):
        b, k = (m - 1) // 4, (m - 1) % 4
        y0 = 208 - 70 * b; mx = 100 * k + 1
        n = names[m - 1]
        text(pix, n, y0, mx + (98 - 6 * len(n)) // 2, 10)
        head, cells, _ = month(y, m, fdow, fwyd)
        for c, h in enumerate(head):
            text(pix, letters[h - 1], y0 - 9, mx + 14 * c + 4, 10)
        for r, c, d in cells:
            row = y0 - 18 - 9 * r; x = mx + 14 * c + (6 if d < 10 else 0)
            text(pix, '%d' % d, row, x, 10)
            if (y, m, d) == (ty, tm, td):          # today: XOR box, 14 x 9
                box = {(yy, xx) for yy in range(row - 1, row + 8) for xx in range(mx + 14 * c - 1, mx + 14 * c + 12)}
                pix ^= box
    return pix

def png(pix, path, scale=3):
    from PIL import Image
    im = Image.new('L', (400 * scale, 240 * scale), 235)
    for (yy, xx) in pix:
        if 0 <= yy < 240 and 0 <= xx < 400:
            for a in range(scale):
                for b in range(scale):
                    im.putpixel((xx * scale + b, (239 - yy) * scale + a), 20)
    im.save(path)

if __name__ == '__main__':
    png(year(2026, jdn(2026, 12, 8)), os.path.join(os.path.dirname(__file__), '..', 'docs', 'cal47_year_2026.png'))

def half(y, h, today, fdow=1, fwyd=4):
    """Half a year (h = 0: Jan-Jun, 1: Jul-Dec), 3 months across, tiny font with more room: columns 18 px, rows 11."""
    pix = set()
    text(pix, '%d  %s' % (y, 'January - June' if h == 0 else 'July - December'), 220, 8, 20)
    names = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
             'October', 'November', 'December']
    ty, tm, td = ymd(today)
    for i in range(6):
        m = 6 * h + i + 1; b, k = i // 3, i % 3
        y0 = 200 - 104 * b; mx = 134 * k + 4
        text(pix, names[m - 1], y0, mx + (126 - 6 * len(names[m - 1])) // 2, 10)
        head, cells, _ = month(y, m, fdow, fwyd)
        for c, hd in enumerate(head):
            text(pix, 'MoTuWeThFrSaSu'[2 * hd - 2:2 * hd], y0 - 12, mx + 18 * c + 2, 10)
        for r, c, d in cells:
            row = y0 - 24 - 11 * r; x = mx + 18 * c + 2 + (6 if d < 10 else 0)
            text(pix, '%d' % d, row, x, 10)
            if (y, m, d) == (ty, tm, td):
                pix ^= {(yy, xx) for yy in range(row - 2, row + 9) for xx in range(mx + 18 * c, mx + 18 * c + 16)}
    return pix

if __name__ == '__main__':
    png(half(2026, 1, jdn(2026, 12, 8)), os.path.join(os.path.dirname(__file__), '..', 'docs', 'cal47_half_2026b.png'))
