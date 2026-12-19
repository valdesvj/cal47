# CAL 47: `cal` for the C47 / R47

A month calendar like Unix `cal` and `cal -w`, drawn with ATEXT on the C47 / R47 screen (DM42n), with a 6-month
view and a softkey menu. Today is shown in reverse video. The arrows change the month. The first day of the week
follows the firmware's week-of-year rule (WOY), so the calendar starts on Monday, Sunday or Saturday as the
calculator is set, and a softkey changes the rule from inside CAL.

| `XEQ "CAL"` (ISO rule) | `XEQ "CALW"` (`cal -w`) |
| --- | --- |
| ![CAL](docs/cal47_iso.png) | ![CALW](docs/cal47_w_iso.png) |

| 6 MON (ISO rule) | 6 MON with the US rule |
| --- | --- |
| ![6 MON](docs/cal47_6mon.png) | ![6 MON US](docs/cal47_6mon_us.png) |

| US rule (Sunday first), week numbers on | ME rule (Saturday first) |
| --- | --- |
| ![US](docs/cal47_menu_weeks.png) | ![ME](docs/cal47_me.png) |

## Needs

- C47 / R47 firmware **00.109.05.00a0.ALPHA (5 Oct 2026) or later** (ATEXT, GRFNT), as Almanac 47 v2.x.
  Checked against the c43 source of master, 7 Dec 2026 (after 00.109.05.00b2).
- Load: `CAL47.txt` → `.p47` with rejig (`--ops=r47`), then READP. Two global labels: `CAL` and `CALW`.
- Or the commented sources for the forum and the calculator's PROGRAMS folder: `build/forum/CAL47.p47u` (C47)
  and `build/forum/CAL47_R47.p47u` (R47). See [Forum files](#forum-files-p47u).

## Softkeys

The menu on the bottom line is drawn by CAL itself (the six keys under the screen send key codes 11–16, read by
the same `KEY?` loop as the other keys). The view in use and WEEK#, when it is on, are shown in reverse video.

| F1 | F2 | F3 | F4 | F5 | F6 |
| --- | --- | --- | --- | --- | --- |
| MONTH | 6 MON | WEEK# | ISO / US / ME | TODAY | END |

- **MONTH**: one month, large (as `cal`).
- **6 MON**: six months, three across and two down, in the tiny font. The title gives the range, for example
  "Dec 2026 - May 2027".
- **WEEK#**: week numbers on / off. They show in the month view only: the 6-month view has no room for them.
- **ISO / US / ME**: the week rule, ISO → US → ME → ISO. The label shows the rule in use. This sets the
  calculator's own rule (`WOY_(ISO)`, `WOY_(US)`, `WOY_(ME)`), so it stays set after CAL ends.
- **TODAY**: back to this month (in 6 MON, the window starts with this month).
- **END**: end.

## Keys

| Key | MONTH | 6 MON |
| --- | --- | --- |
| ▲ / 4 | previous month | window one month back |
| ▼ / 6 | next month | window one month forward |
| 8 / 2 | previous / next year | window six months back / forward |
| 5 | back to today | back to today |
| 1 | week numbers on / off (`cal` ↔ `cal -w`) | the same (shown in MONTH) |
| 0 or EXIT | end | end |

**R47:** the arrows sit one row lower on the R47 (▲ 61, ▼ 71; on the C47 ▲ 51, ▼ 61), and a running program can't
tell the two apart. The codes are set at the start of `LBL 01` (`51 STO 25`, `61 STO 26`): change them to 61 and
71 for an R47. 4 / 6 work on both.

## First day of the week: the WOY rule

The firmware has no separate first-day-of-week flag. The first day comes with the week-numbering rule set in the
date settings: **WOY_(ISO)** (Monday; week 1 holds the first Thursday, the default), **WOY_(US)** (Sunday; week 1
holds 1 January) or **WOY_(ME)** (Saturday; week 1 holds 1 January). `WOY#` returns the rule as
`first day + decision day / 10` with 1 = Monday … 7 = Sunday: ISO 1.4, US 7.6, ME 6.5. CAL reads it when it
starts and after the rule softkey (`LBL 26`): the column order comes from the integer part, and the week numbers
follow the whole rule.

## Week numbers: CAL computes them itself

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

So CAL computes the weeks from the rule (`LBL 25`). This two-line change to getWeekOfYear compares both days as
offsets from the first day of the week. It agrees with CAL for all three rules over those 400 years
(`python/calref.py`):

```diff
-  int32_t dow = modulo((int32_t)julianDayToDayOfWeek(&j1), 7);
-  if(firstWeekOfYearDay < dow) {
+  int32_t dow = (int32_t)julianDayToDayOfWeek(&j1);
+  if(modulo((int32_t)firstWeekOfYearDay - firstDayOfWeek, 7) < modulo(dow - firstDayOfWeek, 7)) {
```

The next line, `modulo((int32_t)(dow - firstDayOfWeek), 7)`, gives the same result with `dow` from 1 to 7, so it
stays as it is. Test cases: 2023-01-02 under ISO (week 1, master gives 2) and 2022-01-01 under ME (week 1, master
gives 0).

Reported as [c43 issue #678](https://gitlab.com/rpncalculators/c43/-/work_items/678); the fix is in
[c43 merge request !2139](https://gitlab.com/rpncalculators/c43/-/merge_requests/2139) (open, 19 Dec 2026).

## How it works

- Today: `Date→ⅅ ⅅ→J →REAL` (the JDN, as MOON47 and NAV read it). The year and month to show: `LBL 20`
  (JDN → Y M D, Fliegel–Van Flandern). The 1st of a month: `LBL 21` (Y M 1 → JDN). Day of week = JDN mod 7 + 1,
  as the firmware's own. The calendar is Gregorian for every year, without the firmware's J/G switch.
- Days in the month = JDN(1st of next month) − JDN(1st). Column of the 1st = (day of week − first day) mod 7.
  Six rows (as `cal`), pitch 24 px, columns 40 px. GRFNT 20: digits and the space are 8 px wide, so `" 7"` and
  `"17"` right-align.
- Today: the digits in a 24 × 18 box, XOR'd with AGRAPH (GRMOD 3, R27 = 18 ones, WSIZE 64 while CAL runs).
- 6 MON (`LBL 50`): month k of the window from `LBL 75` (R11 / R12 + k, then `LBL 21`), title "Mmm YYYY" by
  `LBL 77`. GRFNT 10: 6 px a character, columns 18 px, rows 11 px; blocks 134 px apart, tops at rows 203 and 112.
  Month names are centred by a table of 9-character entries. Today: an 11 × 14 box XOR'd with R38 (11 ones).
- Menu (`LBL 60`): labels in GRFNT 20 on row 1, a line on row 21 (AGRAPH of `1#2`, 400 columns), separators, and
  the keys that are on XOR'd in reverse (`LBL 62`). AGRAPH takes a binary integer only: a plain `1` is refused.
- Keys: `PAUSE 50 / KEY? 19 / GTO 03`, the wait of Almanac 47 and Elements 47.
- Stack depth: 4 levels at most, so it works at SSIZE 4 too.

## Registers and settings

- R10–R38 are used, then cleared at the end. X, Y, Z, T are kept in local registers (LocR 4) and given back.
  No flags are used. R34 is the view (0 MONTH, 1 6 MON), R35–R37 the 6-month block, R38 its highlight pattern.
- The week rule is the calculator's own setting: the rule softkey changes it on purpose, and CAL leaves it as chosen.
- GRFNT 20 and GRMOD 0 are restored at the end, and so is WSIZE (`WSIZE#` at the start, `WSIZE IND 28` at the end).

## Commands to try on the calculator first

- **The softkeys inside a running program**: F1–F6 should reach `KEY?` as key codes 11–16 (input.c lists them as
  the softkeys), but only the calculator can show that a press during `PAUSE` comes through.
- **`WOY#`**, **`WOYISO` / `WOYUS` / `WOYME`**, **`WSIZE#`**, **`WSIZE IND 28`**: they run in the firmware
  simulator (`tests/test_cal47_fw.py`), but no Victor program has run them yet on a C47. If `WSIZE IND` is
  refused, replace it with `WSIZE 64`, as Almanac 47 does.

Everything else (ATEXT Z, GRFNT, GRMOD, AGRAPH, KEY?, PAUSE, αIP, αSL, αLEFT, Date→ⅅ, ⅅ→J, →REAL, LocR, R-CLR,
DSE) already runs in Almanac 47, Elements 47 or Chess 47.

## Tests

```
python3 tests/test_calref.py   # JDN, Y/M/D, weekday, ISO weeks against Python's datetime, 1583-2600
python3 tests/test_cal47.py    # CAL47.txt in Almanac 47's c47sim (~/opt/almanac47): 357 screens, pixel for pixel
python3 tests/test_cal47.py --png docs
python3 tests/test_cal47_fw.py ~/opt/c43/t47 /tmp/calfw   # the real firmware (t47 from c43): 63 screens
python3 tests/test_forum.py    # build/forum/*.p47u: the same steps, and with rejig the same .p47
```

`test_cal47.py` runs the program with ISO, US and ME rules through keys (months across years, year jumps, today,
weeks on/off, the softkeys, the 6-month view and its scrolling, the rule key) and checks every cell, the header,
the week column, the highlight, the 6-month view and the menu pixel for pixel. It also checks that the stack,
registers, GRFNT and GRMOD come back and that the rule is left as chosen. c47sim doesn't model `WOY#`, the
`WOY` rule commands, `WSIZE#` or `WSIZE IND`, so the test swaps those: R99 stands for the calculator's rule.

`test_cal47_fw.py` compiles a copy with rejig and runs it in t47, the c43 firmware simulator, under each rule, then
compares every screen (SNAP) with the same Python drawing. t47 can't press keys while a program runs, so in that
copy the key wait is replaced by SNAP and a key read from registers; everything else is the real firmware.

## Forum files (.p47u)

`python3 tools/build_forum.py` writes `build/forum/CAL47.p47u` and `build/forum/CAL47_R47.p47u`: the program with
its comments, for the forum and the PROGRAMS folder of a C47 / R47 (as Chess 47 and Almanac 47). The header gives
the index, author, version, source and how it was tested, then what the program does and how to use it
(`tools/forum/CAL47.txt`). Among the steps, a comment block stands before each label, and after `;` the label's
name, each register's meaning and each key code's key (`tools/forum/CAL47_notes.txt`). rejig compiles neither the
`@` lines nor what follows `;`, so the comments take no memory: both files give the same .p47 as `CAL47.txt`
(checked by `tests/test_forum.py`). The R47 file differs only in the arrow key codes (61 / 71).

## Not done (yet)

- `cal -y`: twelve months don't fit at a readable size (`python/year_mock.py`), so CAL has the 6-month view
  instead. Master's GRFNT 30–41 (numeric fonts) could make a bigger single month.

## Author

By Victor Valdes (valdes.vj@gmail.com),

Thank you to the C43/C47 firmware developers and SwissMicros, and to @tangent for rejig. Written with the help of AI.
See `AI_ASSISTANCE.md` for the responsible-use statement.

## License

Published under the [GNU General Public License v3.0](LICENSE). Free to use, modify, and share for the calculator
community.
