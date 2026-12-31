#!/usr/bin/env python3
"""forum_png.py - docs/cal47_forum.png: eight screens in one picture for the forum post, from the pictures
tests/test_cal47.py draws (python3 tests/test_cal47.py --png docs), with captions.
  python3 tools/forum_png.py docs"""
import sys
from PIL import Image, ImageDraw, ImageFont
d = sys.argv[1]
panels = [('cal47_moon.png', 'MOON on: the four moon phases'),
          ('cal47_moon_us.png', 'MOON and WEEK# on, US rule'),
          ('cal47_iso.png', 'MONTH: one month, ISO rule (Monday first)'),
          ('cal47_w_iso.png', 'WEEK# on: week numbers (cal -w)'),
          ('cal47_6mon_jan.png', '6 MON: January to June'),
          ('cal47_6mon.png', '6 MON: July to December'),
          ('cal47_menu_weeks.png', 'US rule with week numbers'),
          ('cal47_me.png', 'ME rule (Saturday first)')]
W, H, X0, Y0, GX, GY = 1672, 2264, 24, 70, 824, 548
bold = ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans-Bold.ttf', 34)
reg = ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSans.ttf', 22)
im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
t = 'CAL 47 v2.4: a calendar for the C47 / R47'
dr.text((W // 2, 38), t, font=bold, fill='black', anchor='mm')
for k, (f, cap) in enumerate(panels):
    x, y = X0 + GX * (k % 2), Y0 + GY * (k // 2)
    p = Image.open('%s/%s' % (d, f)).convert('RGB')
    im.paste(p, (x, y)); dr.rectangle((x - 1, y - 1, x + p.width, y + p.height), outline=(110, 110, 110))
    dr.text((x + p.width // 2, y + p.height + 25), cap, font=reg, fill=(40, 40, 40), anchor='mm')
im.save('%s/cal47_forum.png' % d, optimize=True)
