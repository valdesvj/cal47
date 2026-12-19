"""Run CAL47 in the real C47 firmware simulator (t47) and compare each screen with the Python drawing of
tests/test_cal47.py. The key wait (DO PAUSE 50 KEY? 14 WHILE ENDDO) is replaced by SNAP and a key read from
R50.. (R98 points to the next one): t47 cannot press keys while a program runs.
Needs a t47 built from c43 (make simc47 t47; its res folder next to it), rejig 0.44 or later (it knows ATEXT,
GRFNT and KTYP) and Almanac 47's tools/c47struct.py. Today is the computer's date. Usage: python3 tests/test_cal47_fw.py PATH/TO/t47 OUTDIR [r47]
With r47, t47 is an R47 build (make simr47 t47): the arrows are sent as 61 (UP) and 71 (DOWN), the R47's codes,
and the program takes them from KTYP."""
import os, sys, glob, subprocess, datetime, shutil
CAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(CAL, 'tests'))
import test_cal47 as T
from calref import jdn

t47, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
R47 = sys.argv[3:] == ['r47']
os.makedirs(out, exist_ok=True)
sys.path[:0] = [os.path.join(T.ALM, 'tools')]
import c47struct
src = '\n'.join(c47struct.plain(open(os.path.join(CAL, 'CAL47.txt'), encoding='utf-8').read().split('\n'))) + '\n'
wait = 'DO\nPAUSE 50\nKEY? 14\nWHILE\nENDDO\n'
assert src.count(wait) == 1
src = src.replace(wait, 'SNAP\nRCL IND 98\nSTO 14\n1\nSTO+ 98\n')
assert src.endswith('\nEND\n')                                       # the last step (not ENDIF / ENDDO)
src = src[:-4] + 'LBL "RI"\nWOYISO\nRTN\nLBL "RU"\nWOYUS\nRTN\nLBL "RM"\nWOYME\nRTN\nEND\n'
src = '\n'.join(c47struct.number(src.split('\n'))) + '\n'          # the STRUCT numbers again, one DO less
lst = os.path.join(out, 'CALFW.txt')
open(lst, 'w', encoding='utf-8').write(src)
subprocess.run([os.environ.get('REJIG') or 'rejig', lst, '-o', lst[:-4] + '.p47'], check=True)

d = datetime.date.today(); today = jdn(d.year, d.month, d.day)


def goto(fr, to):
    """The keys from month fr to month to (y, m) in the month view: 8 / 2 for years, UP / DOWN for months."""
    n = (to[0] * 12 + to[1]) - (fr[0] * 12 + fr[1])
    yrs = int(round(n / 12)); mos = n - 12 * yrs                    # the fewest keys: R50-R97 hold them
    return [T.K2 if yrs > 0 else T.K8] * abs(yrs) + [T.DN if mos > 0 else T.UP] * abs(mos)


# the softkeys and views, then the week numbers in the years the firmware's WOY had wrong before c43 !2139:
# January 2023 (ISO: a year starting on a Sunday), January 2022 and December 2027 / January 2028 (ME: years
# starting on a Saturday), from today's month with WEEK# on
keys = [T.F2, T.DN, T.DN, T.UP, T.K8, T.K2, T.K2, T.K5, T.F3, T.F4, T.UP, T.F1, T.F4, T.F3, T.DN, T.F2,
        T.K6, T.F5, T.F4, T.F1]
keys += [T.F3] + goto((d.year, d.month), (2023, 1)) + goto((2023, 1), (2022, 1)) + goto((2022, 1), (2027, 12))
keys += goto((2027, 12), (2028, 1)) + [T.F6]
assert len(keys) <= 48, len(keys)
n = 0
for rule, lab in ((1.4, 'RI'), (7.6, 'RU'), (6.5, 'RM')):
    run = os.path.join(out, lab); shutil.rmtree(run, ignore_errors=True); os.makedirs(run)
    os.symlink(os.path.join(os.path.dirname(os.path.abspath(t47)), 'res'), os.path.join(run, 'res'))
    tcl = ['readp %s' % lst.replace('.txt', '.p47'), 'xeq %s' % lab, 'reg 98 50']
    code = {T.UP: 61, T.DN: 71} if R47 else {}                         # the R47's arrows
    tcl += ['reg %d %d' % (50 + i, code.get(k, k)) for i, k in enumerate(keys)]
    tcl += ['xeq CAL47', 'puts "DONE X=[reg X] Y=[reg Y] Z=[reg Z] T=[reg T] R13=[reg 13] R38=[reg 38]"']
    open(os.path.join(run, 't.t47'), 'w').write('\n'.join(tcl) + '\n')
    r = subprocess.run([t47, '--reset', '--script', 't.t47'], cwd=run, capture_output=True,
                       text=True, timeout=300)
    errs = [l for l in r.stdout.splitlines() if 'In function' in l or 'error' in l.lower()]
    done = [l for l in r.stdout.splitlines() if l.startswith('DONE')]
    shots = sorted(glob.glob(os.path.join(run, '2*.bmp')))
    print(lab, 'screens:', len(shots), done, errs[:3])
    # the expected states, as in test_cal47
    st = dict(view=0, w=0, rule=rule, ym=(d.year, d.month)); states = [dict(st)]
    for k in keys[:-1]:
        (y, m), six = st['ym'], st['view'] == 1
        step = lambda q: (lambda t: (t // 12, t % 12 + 1))(y * 12 + m - 1 + q)
        if k in (T.UP, T.K4): st['ym'] = step(-6 if six else -1)
        elif k in (T.DN, T.K6): st['ym'] = step(6 if six else 1)
        elif k == T.K8: st['ym'] = step(-12)
        elif k == T.K2: st['ym'] = step(12)
        elif k in (T.K5, T.F5): st['ym'] = (d.year, d.month)
        elif k in (T.K1, T.F3): st['w'] = 1 - st['w']
        elif k == T.F1: st['view'] = 0
        elif k == T.F2: st['view'] = 1
        elif k == T.F4: st['rule'] = T.RULE_NEXT[st['rule']]
        states.append(dict(st))
    assert len(shots) == len(states), (len(shots), len(states))
    from PIL import Image
    for i, (f, s) in enumerate(zip(shots, states)):
        im = Image.open(f).convert('L')
        frame = {(239 - yy, xx) for yy in range(240) for xx in range(400) if im.getpixel((xx, yy)) < 128}
        y, m = s['ym']
        if s['view']: T.check_six(frame, y, m, today, s['rule'])
        else: T.check_frame(frame, y, m, today, s['rule'], s['w'])
        T.check_menu(frame, s['view'], s['w'], s['rule'])
        # nothing else on the screen: the frame is exactly calendar + menu (month view: checked by regions)
        if s['view']:
            assert frame == T.mon_pixels(y, m - (m - 1) % 6, today, s['rule']) | T.menu_pixels(s['view'], s['w'], s['rule'])
        im.resize((800, 480), Image.NEAREST).save(os.path.join(out, '%s_%02d.png' % (lab, i)))
        n += 1
print('firmware: %d screens match the Python drawing' % n)
