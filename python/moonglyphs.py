"""moonglyphs.py - the four moon phase glyphs of the C47 standardFont (c43 master since !2024, 22 Dec 2026), in the
form of Almanac 47's python/stdfont.py: (cols before, cols of the glyph, cols after, rows above, rows of the glyph,
rows below, [glyph rows top to bottom, bit (cols-1) = left column]). From src/generated/rasterFontsData.c of c43
master 21d1dc923 (27 Dec 2026, GPL v3). The firmware gives them loan code points U+045B, U+045D, U+045F, U+0461;
add() puts them into stdfont.STD, which is older than these glyphs."""

PHASES = '\u045b\u045d\u045f\u0461'      # new moon, first quarter, full moon, last quarter (the string of LBL 85)

GLYPHS = {
    0x845b: (0, 12, 0, 4, 12, 4, [240, 1020, 2046, 2046, 4095, 4095, 4095, 4095, 2046, 2046, 1020, 240]),  # Fully dark Moon
    0x845d: (0, 12, 0, 4, 12, 4, [240, 1020, 1998, 1990, 4035, 4035, 4035, 4035, 1990, 1998, 1020, 240]),  # Moon first week
    0x845f: (0, 12, 0, 4, 12, 4, [240, 1020, 1806, 1542, 3075, 3075, 3075, 3075, 1542, 1806, 1020, 240]),  # Fully illuminated Moon
    0x8461: (0, 12, 0, 4, 12, 4, [240, 1020, 1854, 1598, 3135, 3135, 3135, 3135, 1598, 1854, 1020, 240]),  # Moon last week
}


def add():
    import stdfont
    stdfont.STD.update(GLYPHS)
