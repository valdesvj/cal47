# AI Assistance Policy

## How this project uses AI

This project was **developed with the help of AI** as a cooperation: Claude (by Anthropic) helped write the RPN
listing, the Python reference and the tests, the 6-month view and the softkey menu, and the documentation. It
also helped find and report the firmware's week-number bug (c43 issue #678, merge request !2139). I guided the
design, reviewed all output, validate the results against independent references and the C47 simulators, and
take full responsibility for the work and any mistakes.

## Responsible use

- ✅ **I check the results**: every screen is compared pixel for pixel with an independent Python drawing, and
  the dates with Python's own calendar
- ✅ **I maintain domain expertise**: I decide what the program does: the views, the keys, the menu, the week
  rules and how they are shown
- ✅ **I take full responsibility**: the work is mine; any errors are mine to fix
- ✅ **I'm transparent**: this file documents how AI was used

## Testing & Validation

- `tests/test_calref.py`: the date arithmetic of `python/calref.py` (JDN, year / month / day, weekday, ISO week)
  against Python's `datetime`, every day from 1583 to 2600
- `tests/test_cal47.py`: the C47 program in the Python C47 simulator (from Almanac 47): 357 screens under the
  ISO, US and ME rules, pixel for pixel, and the stack, registers and settings given back
- `tests/test_cal47_fw.py`: the same program in t47, the real C47 firmware simulator built from the c43 source:
  63 screens, pixel for pixel
- `tests/test_forum.py`: the forum files (`build/forum/*.p47u`) hold exactly the program's steps
- Tested on a C47 (DM42n) for 2.2; to be tested on real hardware before each release

## License

This does not affect the GNU GPL-3.0 license. All code remains open-source and fully accessible.

---

*For more details, see the README.*
