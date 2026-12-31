# CAL 47: `cal` for the C47 / R47

A month calendar like Unix `cal` and `cal -w`, drawn with ATEXT on the C47 / R47 screen (DM42n), with a 6-month
view and a softkey menu. Today is shown in reverse video. The arrows change the month. The first day of the week
follows the firmware's week-of-year rule (WOY), so the calendar starts on Monday, Sunday or Saturday as the
calculator is set, and a softkey changes the rule from inside CAL 47. MOON shows the four phases of the moon (new,
first quarter, full, last quarter) next to their days.

| `XEQ "CAL47"` (ISO rule) | WEEK# on (`cal -w`) |
| --- | --- |
| ![CAL47](docs/cal47_iso.png) | ![WEEK#](docs/cal47_w_iso.png) |

| 6 MON (ISO rule) | 6 MON with the US rule |
| --- | --- |
| ![6 MON](docs/cal47_6mon.png) | ![6 MON US](docs/cal47_6mon_us.png) |

| US rule (Sunday first), week numbers on | ME rule (Saturday first) |
| --- | --- |
| ![US](docs/cal47_menu_weeks.png) | ![ME](docs/cal47_me.png) |

| MOON on (ISO rule) | MOON and WEEK# on (US rule) |
| --- | --- |
| ![MOON](docs/cal47_moon.png) | ![MOON US](docs/cal47_moon_us.png) |

## Needs

- C47 / R47 firmware **built from c43 master of 22 Dec 2026 or later**: it has the moon phase glyphs (merge request
  !2024), VERS in a program (!2144, for the model) and the WOY fix (!2139, 19 Dec 2026, see [Week numbers](#week-numbers-the-firmwares-woy)). Older firmware
  (00.109.05, with ATEXT and GRFNT) does not run CAL 47 2.4: VERS gives it no model there. Checked against the c43 source of master, 27 Dec 2026 (21d1dc923).
- Load: `CAL47.p47`, with READP. It is made from `CAL47.txt` by `python3 tools/rejig47.py CAL47.txt -o CAL47.p47`:
  rejig (0.44 or later: it knows ATEXT and GRFNT), then the moon glyphs put back into the one string that
  holds them, because rejig 0.46 does not know them yet (it writes `?`). One file for the C47 and the R47. One
  global label: `CAL47`. It starts in the month view with the week numbers and the moon phases off; WEEK# (or 1)
  and MOON turn them on.
- Or over the USB cable with `t47 --remote`: `readp CAL47.p47` in a t47 script loads it on the calculator (S.CON
  and the system flag T47 set on the calculator, and a t47 of the calculator's own build).
- Or the commented source for the forum and the calculator's PROGRAMS folder: `build/forum/CAL47.p47u`, for the
  C47 and the R47. See [Forum files](#forum-files-p47u).

## Softkeys

The menu on the bottom line is drawn by CAL 47 itself (the six keys under the screen send key codes 11–16, read by
the same `KEY?` loop as the other keys). MOON and WEEK#, when they are on, are shown in reverse video.

| F1 | F2 | F3 | F4 | F5 | F6 |
| --- | --- | --- | --- | --- | --- |
| 6 MON / MONTH | MOON | WEEK# | ISO / US / ME | TODAY | END |

- **6 MON / MONTH**: swaps the view. The label names the view the key goes to: 6 MON in the month view, MONTH in
  the 6-month view.
  - The month view: one month, large (as `cal`).
  - The 6-month view: six months, three across and two down, in the tiny font. The title gives the range, for
    example "Jul 2026 - Dec 2026". The six months are a half year: January to June or July to December, the half
    that holds the month you were on.
- **MOON**: the moon phases on / off (see [Moon phases](#moon-phases)). They show in the month view only.
- **WEEK#**: week numbers on / off. They show in the month view only: the 6-month view has no room for them.
- **ISO / US / ME**: the week rule, ISO → US → ME → ISO. The label shows the rule in use. This sets the
  calculator's own rule (`WOY_(ISO)`, `WOY_(US)`, `WOY_(ME)`), so it stays set after CAL 47 ends.
- **TODAY**: back to this month (in 6 MON, the half year that holds it).
- **END**: end.

## Keys

| Key | MONTH | 6 MON |
| --- | --- | --- |
| ▲ / 4 | previous month | previous half year |
| ▼ / 6 | next month | next half year |
| 8 / 2 | previous / next year | previous / next year |
| 5 | back to today | back to today |
| 1 | week numbers on / off (`cal` ↔ `cal -w`) | the same (shown in MONTH) |
| 0 or EXIT | end | end |

**C47 and R47:** the arrows sit one row lower on the R47 (▲ 61, ▼ 71; on the C47 ▲ 51, ▼ 61). `KEY?` returns the
key position, so after each key CAL 47 calls KEYC (LBL 90). The model comes once, at the start, from `VERS`: in a
program it leaves the model, release and commit in X as a string, "C47 …" or "R47 …" (c43 !2144, 21 Dec 2026).
Its first character (`1 αLEFT 29`) compared with `"R"` sets R25. On an R47, KEYC takes 10 off the codes 51, 61
and 71 (x = key − 61, x (x² − 100) = 0): ▲ and ▼ get the C47 codes and XEQ becomes 41, which CAL 47 does not use.
A C47 build offers only the C47 and DM42 layouts and an R47 build only the R47 ones, and none of them moves the
arrows, so the model is all it takes. (CAL 47 2.3.1 took the model from `KTYP` of key code 71, before VERS
could be read by a program.)

## Moon phases

With MOON on, the month view shows the glyph of each of the four main phases right of its day: ● new moon,
◐ first quarter, ○ full moon, ◑ last quarter (the firmware's glyphs U+045B, U+045D, U+045F and U+0461, 12 × 12
pixels in the font of ATEXT, added by c43 !2024 on 22 Dec 2026). A month has four or five of them.

The days are in **UT**: the C47 has no time zone. A phase late in the UT day can fall on the next day in the
Americas' evening calendar, or on the day before for the east of Asia.

The times come from Meeus, *Astronomical Algorithms*, chapter 49 (`LBL 85`): the mean phase (49.1) and the six
largest of its periodic terms (sin M′, sin M, sin 2M′, sin 2F, sin(M′ − M), sin(M′ + M)), with the coefficients of
the new and full moon or of the quarters, and W = ±0.003 day for the quarters. Over 1900–2100 that is at most
0.16 h from Meeus's full series, and 13 of the 9,945 phases fall on the day before or after. `tests/test_calref.py` checks every month 1900–2100 against the full
series, and Meeus's examples 49.a and 49.b.

The angles are in degrees whatever the calculator's angular mode: LBL 85 takes `1 ASIN 90 ÷` (the units of one
degree in the mode in use) and multiplies each angle by it before `SIN`, so the mode is never changed.

## First day of the week: the WOY rule

The firmware has no separate first-day-of-week flag. The first day comes with the week-numbering rule set in the
date settings: **WOY_(ISO)** (Monday; week 1 holds the first Thursday, the default), **WOY_(US)** (Sunday; week 1
holds 1 January) or **WOY_(ME)** (Saturday; week 1 holds 1 January). `WOY#` returns the rule as
`first day + decision day / 10` with 1 = Monday … 7 = Sunday: ISO 1.4, US 7.6, ME 6.5. CAL 47 reads it when it
starts and after the rule softkey (`LBL 26`): the column order comes from the integer part. The week numbers
come from the firmware's `WOY`, which follows the whole rule.

## Week numbers: the firmware's WOY

The week column shows `WOY` of each row's last day (`J→ⅅℸ DROP WOY`). Until 19 Dec 2026 CAL 47 computed the
weeks itself, because of this bug, now fixed in c43 master:

The firmware's `WOY` (getWeekOfYear in dateTime.c) gives wrong week numbers for whole years under the ISO and ME
rules. Under ISO it is wrong in years that start on a Sunday: in 2023 it gives week 2 for 2–7 January (ISO: week 1).
Under ME it is wrong in years that start on a Saturday: in 2022 it gives week 0 for 1–7 January (ME: week 1).
Over 1800–2200 it is wrong on 21,112 days for ISO and 20,384 for ME, and never for US. The cause is the test that
decides whether the week holding 1 January is week 1:

```c
int32_t dow = modulo((int32_t)julianDayToDayOfWeek(&j1), 7);
if(firstWeekOfYearDay < dow) {               // skip to the next week
```

It has two faults. `modulo(…, 7)` turns Sunday (7) into 0, and the test compares the weekday numbers directly
instead of counting from the first day of the week:

- ISO (Monday to Sunday, decision day Thursday 4): 1 January on a Sunday gives `dow` 0, `4 < 0` is false, and the
  week from 26 December counts as week 1 although its Thursday is in the old year.
- ME (Saturday to Friday, decision day Friday 5): 1 January on a Saturday gives `dow` 6, `5 < 6` is true, and the
  first week is skipped although its Friday is 7 January.
- US (Sunday to Saturday, decision day Saturday 6): `6 < dow` is never true, which happens to be right for US.

The fix, a two-line change to getWeekOfYear, compares both days as offsets from the first day of the week. It
agrees with `python/calref.py` for all three rules over those 400 years:

```diff
-  int32_t dow = modulo((int32_t)julianDayToDayOfWeek(&j1), 7);
-  if(firstWeekOfYearDay < dow) {
+  int32_t dow = (int32_t)julianDayToDayOfWeek(&j1);
+  if(modulo((int32_t)firstWeekOfYearDay - firstDayOfWeek, 7) < modulo(dow - firstDayOfWeek, 7)) {
```

The next line, `modulo((int32_t)(dow - firstDayOfWeek), 7)`, gives the same result with `dow` from 1 to 7, so it
stays as it is. Test cases: 2023-01-02 under ISO (week 1, master gives 2) and 2022-01-01 under ME (week 1, master
gives 0).

Reported as [c43 issue #678](https://gitlab.com/rpncalculators/c43/-/work_items/678); fixed by
[c43 merge request !2139](https://gitlab.com/rpncalculators/c43/-/merge_requests/2139), merged into master on
19 Dec 2026. `tests/test_cal47_fw.py` shows the weeks of January 2022, January 2023 and December 2027 /
January 2028 in t47 under each rule: they match with master, and the t47 from before the fix fails them.

## How it works

- **Structured, no GTO.** The program uses the C47's STRUCT commands (in the firmware since August 2026, so in
  00.109.05): IF / ELSE / ENDIF, DO / WHILE / ENDDO, REPEAT / UNTIL. The main loop is `DO … WHILE … ENDDO`
  (draw, then wait), the key wait is `REPEAT … UNTIL` around `DO PAUSE 50 KEY? 14 WHILE ENDDO`, and the drawing
  loops are `DO … DSE nn WHILE ENDDO`. `CAL47.txt` is indented by structure and carries the partner numbers
  (`IF 01`) that VALID would give; Almanac 47's `tools/c47struct.py` checks and numbers it.
- **The firmware's date functions.** Today: `Date→ⅅ ⅅ→J →REAL`. A month is kept as the JDN of its 1st (R11).
  From a JDN, `J→ⅅℸ` gives the date, then `DAY`, `MONTH`, `YEAR`, `WDAY` (1 = Monday) and `WOY` read it. Nothing is built
  from a year, month and day, so the calculator's date format (YMD, DMY, MDY) never matters.
  - The 1st of a JDN's month: JDN − DAY + 1 (`LBL 22`).
  - k months from the month shown: the 1st + 15 + IP(30.44 k) is in the middle of the month wanted, then its 1st
    (`LBL 23`). Checked for every month from 1583 to 2600, k from −12 to 12.
  - Days in the month: the 1st of (1st + 31) − the 1st. Column of the 1st: (WDAY − first day) mod 7 (`LBL 70`).
  - Week numbers: `WOY` of the date of each row's last day.
  - The calendar follows the calculator's Julian / Gregorian setting, as its date functions do (Gregorian from
    15 October 1582 unless you chose 1752). The tests cover 1583 onwards.
- Six rows (as `cal`), pitch 24 px, columns 40 px. GRFNT 20: digits and the space are 8 px wide, so a day is 5
  characters, right-aligned, and a whole week is one ATEXT: 35 characters cut with αMID from a text of 6 empty
  cells and the days 1–31 (cut after the last day). The weekday names stay one ATEXT each: GRFNT 20 letters are
  not all 8 px wide. Today: the digits in a 24 × 18 box, XOR'd with AGRAPH (GRMOD 3, R27 = 18 ones, WSIZE 64
  while CAL 47 runs).
- 6 MON (`LBL 50`): the half year of the month in R11 (R18 = −((month − 1) mod 6)), month k from `LBL 70`, title
  "Mmm YYYY" by `LBL 77`. GRFNT 10: 6 px a character (letters too), columns 18 px, rows 11 px, so the weekday
  header and each week are one ATEXT (3 characters a day); blocks 134 px apart, tops at rows 203 and 112. Month names are centred by a table of
  9-character entries. Today: an 11 × 14 box XOR'd with R38 (11 ones).
- Menu (`LBL 60`): labels in GRFNT 20 on row 1, a line on row 21 (AGRAPH of `1#2`, 400 columns, 8 a pass), separators, and
  the keys that are on XOR'd in reverse (`LBL 62`). AGRAPH takes a binary integer only: a plain `1` is refused.
- Moon phases (`LBL 85`, after the today box): from the quarter index q of the month's day 0 (+ 40000, so IP is a
  floor), six phases, each JDE = mean + corrections (`LBL 86`: angle mod 360 × the degree unit, `SIN`); the day
  is IP(JDE + 0.5) − day 0. The phase q mod 4 picks the glyph from a 4-character text (αMID); ATEXT puts it at
  x + 33 of its cell, right of the today box.
- Keys (`LBL 04`): one test per action; keys with the same action are tested together, (k − a)(k − b) = 0.
- Stack depth: 4 levels at most, so it works at SSIZE 4 too.

## Registers and settings

- R10–R38 are used, then cleared at the end. X, Y, Z, T are kept in local registers (LocR 4) and given back.
  No flags are used. R11 is the month shown (JDN of its 1st), R12 the view (0 MONTH, 1 6 MON), R13 the week
  numbers, R25 the model (1 R47, from VERS), R32 the moon phases, R35–R37 the 6-month block (in the month view: the degree unit, the phase's
  parity and phase for LBL 85), R38 its highlight pattern.
- The angular mode is not changed (see [Moon phases](#moon-phases)). Every register is named in
  `tools/forum/CAL47_notes.txt` and in the .p47u files.
- The week rule is the calculator's own setting: the rule softkey changes it on purpose, and CAL 47 leaves it as chosen.
- GRFNT 20 and GRMOD 0 are restored at the end, and so is WSIZE (`WSIZE#` at the start, `WSIZE IND 28` at the end).

## On the calculator

CAL 47 2.2 and 2.3 run on a C47 (DM42n), tested 19 Dec 2026 (2.3: the arrows from `KTYP` work there): the softkeys F1–F6 reach `KEY?` during `PAUSE` (key codes
11–16), and the keys, both views, the STRUCT commands, the date commands and `WSIZE IND 28` work. That firmware
was built before the WOY fix (!2139), so the week numbers of the years it got wrong were not checked there. CAL 47
2.3 runs on the R47 firmware simulator (`tests/test_cal47_fw.py PATH/t47 OUT r47`, t47 from `make simr47 t47`), not
yet on an R47.

CAL 47 2.4 (MOON) runs on a C47 (DM42n) with the firmware of c43 78c03cf5 (23 Dec 2026), tested 28 Dec 2026: the
moon glyphs show next to their days. It was loaded with `t47 --remote` over the USB cable. The model from VERS
runs in the C47 and R47 builds of t47 (78c03cf5 and master 21d1dc923); not yet on a calculator.

Everything else (ATEXT Z, GRFNT, GRMOD, AGRAPH, KEY?, PAUSE, αIP, αSL, αLEFT, Date→ⅅ, ⅅ→J, →REAL, LocR, R-CLR,
DSE) already runs in Almanac 47, Elements 47 or Chess 47.

## Tests

```
python3 tests/test_calref.py   # JDN, Y/M/D, weekday, ISO weeks against Python's datetime, 1583-2600; the moon
                               # phases against Meeus's full series, 1900-2100
python3 tests/test_cal47.py    # CAL47.txt in Almanac 47's c47sim (~/opt/almanac47): 801 screens, pixel for pixel
python3 tests/test_cal47.py --png docs
python3 tests/test_cal47_fw.py PATH/t47 /tmp/calfw   # the real firmware (t47 from c43 master, 22 Dec 2026 on): 123 screens
python3 tests/test_cal47_fw.py PATH/t47r47 /tmp/calfwr r47   # the same with an R47 build: the R47's arrow codes
                                                             # (the R47 build sent the C47's codes fails, as it should)
python3 tests/test_forum.py    # build/forum/*.p47u: the same steps, and with rejig the same .p47
```

`test_cal47.py` runs the program with ISO, US and ME rules through keys (months across years, year jumps, today,
weeks on/off, the softkeys, the 6-month view and its scrolling, the rule key, MOON over 1968–2029) and checks every
cell, the header, the week column, the moon glyph right of each day (or nothing there), the highlight, the 6-month
view and the menu pixel for pixel. The moon glyphs are newer than Almanac 47's font data, so they come from
`python/moonglyphs.py` (from the c43 font data), and their days from `python/calref.py` (`moon`). It also checks that the stack,
registers, GRFNT and GRMOD come back and that the rule is left as chosen. c47sim doesn't model `WOY#`, the
`WOY` rule commands, `WOY`, `WDAY`, `WSIZE#` or `WSIZE IND`, so the test swaps those: R99 stands for the
calculator's rule, `WDAY` becomes `ⅅ→J 7 MOD 1 +` (the firmware's own formula), and `WOY` a routine that counts
the weeks as the fixed firmware does. The firmware test runs the real ones.

`test_cal47_fw.py` compiles a copy with rejig (`tools/rejig47.py`) and runs it in t47, the c43 firmware simulator, under each rule, then
compares every screen (SNAP) with the same Python drawing. t47 can't press keys while a program runs, so in that
copy the key wait is replaced by SNAP and a key read from registers (and the STRUCT numbers given again);
everything else is the real firmware.

## Forum files (.p47u)

`python3 tools/build_forum.py` writes `build/forum/CAL47.p47u`: the program with
its comments, for the forum and the PROGRAMS folder of a C47 / R47 (as Chess 47 and Almanac 47). The header gives
the index, author, version, source and how it was tested, then what the program does and how to use it
(`tools/forum/CAL47.txt`). Among the steps, indented by structure, a comment block stands before each label
and before each part of the longer routines, and after `;` the label's
name, each register's meaning and each key code's key (`tools/forum/CAL47_notes.txt`). rejig compiles neither the
`@` lines nor what follows `;`, so the comments take no memory: the file gives the same .p47 as `CAL47.txt`
(checked by `tests/test_forum.py`).

## Not done (yet)

- `cal -y`: twelve months don't fit at a readable size (`python/year_mock.py`), so CAL 47 has the 6-month view
  instead. Master's GRFNT 30–41 (numeric fonts) could make a bigger single month.

## Author

By Victor Valdes (valdes.vj@gmail.com),

Thank you to the C43/C47 firmware developers and SwissMicros, and to @tangent for rejig. Written with the help of AI.
See `AI_ASSISTANCE.md` for the responsible-use statement.

## License

Published under the [GNU General Public License v3.0](LICENSE). Free to use, modify, and share for the calculator
community.
