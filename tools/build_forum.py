#!/usr/bin/env python3
"""build_forum.py - the commented rejig sources (.p47u) of CAL47, for the forum and the PROGRAMS folder of a C47 /
R47 (as Chess 47's and Almanac 47's tools/build_forum.py: '@' header lines, then the steps).

  build/forum/CAL47.p47u      from CAL47.txt (the steps), for the C47
  build/forum/CAL47_R47.p47u  the same with the R47's arrow key codes (61 / 71 for 51 / 61)

After the '@' metadata comes the narrative of tools/forum/CAL47.txt (what the program does and how to use it, in
plain words). The comments come from tools/forum/CAL47_notes.txt: a block of '@' lines before each label, the
label's name after ';' on its LBL and on every XEQ to it, a block of '@' lines before a step inside a routine
('## LBL 30 > RCL 13': before the first RCL 13 after LBL 30; '> RCL 13 #2' the second one), the register's meaning after ';' on each STO,
STO+ and STO-, and the key's name on the key codes of the key loop.

Every step that says something gets a comment after ';', the first of these that applies: a note of its own
('## INLINE'), the label's name on LBL and XEQ, the arrow codes, the key codes in LBL 04, the register's meaning
on STO / RCL / RCL+ / DSE ... (local registers R.00-R.03 too), what the command does ('## OPS'), and for the STRUCT
steps what they do (IF 02: test true -> on, false -> to its ELSE / ENDIF ...). rejig compiles neither '@' lines nor what
follows ';', so the comments take no memory: the .p47 is the same as the one of CAL47.txt. A line that starts with
';' or '#' would become a REM step on the calculator: there are none.

  python3 tools/build_forum.py && python3 tests/test_forum.py
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'build', 'forum')
AUTHOR = 'Victor Valdes'
VERSION = '2.1.0'
SOURCE = 'https://github.com/valdesvj/cal47'
COL = 32                                  # the column of the ';' comments
ARROWS_C47 = '51\nSTO 25\n61\nSTO 26\n'
ARROWS_R47 = '61\nSTO 25\n71\nSTO 26\n'

HEAD = """@ Index:   Calendar: one month or six, today in reverse video, week numbers, ISO / US / ME week rules
@ Author:  %(author)s
@ Version: %(version)s
@ Source:  %(source)s
@ Model:   %(model)s
@ Tested:  C47 simulators only: tests/test_cal47.py (Python simulator, 360 screens) and
@ Tested:  tests/test_cal47_fw.py (t47 from c43 master of 19 Dec 2026, 108 screens), pixel for pixel
@ Tested:  against python/calref.py, whose dates match Python's calendar 1583-2600; not yet run on a calculator
@ Input:   none: XEQ 'CAL47', then the softkeys and keys
@ Output:  the calendar; at the end your stack as before
@
"""


def lines(model):
    """The lines of CAL47.txt as written (indented by structure), with the R47's arrow codes for the R47."""
    src = open(os.path.join(ROOT, 'CAL47.txt'), encoding='utf-8').read()
    assert src.count(ARROWS_C47) == 1, 'the arrow codes at the start of CAL47 have moved'
    if model == 'R47':
        src = src.replace(ARROWS_C47, ARROWS_R47)
    return [s.rstrip() for s in src.split('\n') if s.strip()]


def steps(model):
    """The steps of CAL47.txt (without the indentation), with the R47's arrow codes for the R47."""
    return [s.strip() for s in lines(model)]


def narrative():
    lines = open(os.path.join(ROOT, 'tools', 'forum', 'CAL47.txt'), encoding='utf-8').read().rstrip('\n').split('\n')
    return ['@ ' + ln if ln.strip() else '@' for ln in lines] + ['@']


def where(at):
    """'LBL 30 > RCL 13 #2' -> ('LBL 30', 'RCL 13', 2)."""
    lab, _, at = at.partition(' > ')
    at, _, nth = at.partition(' #')
    return lab.strip(), at.strip(), int(nth or 1)


def locate(plain, key):
    """The index of step key[1] (its key[2]-th) in the routine of label key[0]; a STRUCT step without its number."""
    lab, at, nth = key
    k = plain.index(lab) if lab in plain else None
    while k is not None and nth:
        k += 1
        if k >= len(plain) or plain[k] == 'END' or (plain[k].startswith('LBL ') and plain[k - 1] == 'RTN'):
            k = None
        elif re.sub(r'^(IF|ELSE|ENDIF|DO|WHILE|ENDDO|REPEAT|UNTIL) \d+$', r'\1', plain[k]) == at:
            nth -= 1
    if k is None:
        raise SystemExit('CAL47_notes.txt: no step %r (#%d) in the routine of %s' % (at, key[2], lab))
    return k


# what the STRUCT steps do (structured.c)
STRUCT = {'IF': 'test above true: on; false: to ELSE / ENDIF %s', 'ELSE': 'IF %s false: from here',
          'ENDIF': 'end of IF %s', 'DO': 'loop %s', 'WHILE': 'test above false: out of loop %s',
          'ENDDO': 'back to DO %s', 'REPEAT': 'repeat %s', 'UNTIL': 'test above false: back to REPEAT %s'}


def notes():
    """CAL47_notes.txt: {step: (name, [comment lines])}, {register: meaning}, {key code: key}, {step: what it
    does}, {(label, step, n): comment}."""
    blocks, regs, keys, ops, inline, cur = {}, {}, {}, {}, {}, None   # blocks: 'LBL 30' or ('LBL 30', 'RCL 13', 2)
    for ln in open(os.path.join(ROOT, 'tools', 'forum', 'CAL47_notes.txt'), encoding='utf-8'):
        ln = ln.rstrip('\n')
        if ln.startswith('## '):
            head = ln[3:].strip()
            if head in ('REGISTERS', 'KEYS', 'OPS', 'INLINE'):
                cur = head
            else:
                step, _, name = head.partition('|')
                cur = step.strip()
                if ' > ' in cur:                                    # a block inside the routine of a label
                    cur = where(cur)
                blocks[cur] = (name.strip(), [])
        elif ln.startswith('#') or cur is None:
            continue
        elif cur in ('REGISTERS', 'KEYS'):
            if ln.strip():
                k, _, v = ln.partition(' ')
                (regs if cur == 'REGISTERS' else keys)[k] = v.strip()
        elif cur in ('OPS', 'INLINE'):
            if ln.strip():
                k, _, v = ln.partition(' | ')
                if cur == 'OPS':
                    ops[k.strip()] = v.strip()
                else:
                    inline[where(k)] = v.strip()
        else:
            blocks[cur][1].append(ln)
    for k in blocks:                                           # no blank lines at the end of a block
        while blocks[k][1] and not blocks[k][1][-1].strip():
            blocks[k][1].pop()
    return blocks, regs, keys, ops, inline


def build(model):
    plain, shown = steps(model), lines(model)
    blocks, regs, keys, ops, inline = notes()
    labels = [s for s in plain if s.startswith('LBL ')]
    inside = {locate(plain, b): b for b in blocks if isinstance(b, tuple)}     # step index -> block key
    own = {locate(plain, b): c for b, c in inline.items()}                    # step index -> its own comment
    unused_ops = set(ops) - set(plain)
    if unused_ops:
        raise SystemExit('CAL47_notes.txt: OPS for no step: %s' % sorted(unused_ops))
    missing = [s for s in labels if s not in blocks]
    unused = [s for s in blocks if not isinstance(s, tuple) and s not in labels]
    if missing or unused:
        raise SystemExit('CAL47_notes.txt: no block for %s; no such label: %s' % (missing, unused))
    names = {s[4:]: blocks[s][0] for s in labels}                  # '01' -> ':START:'
    out = [(HEAD % dict(author=AUTHOR, version=VERSION, source=SOURCE,
                        model='C47 (for the R47: CAL47_R47.p47u)' if model == 'C47' else
                        'R47 (the arrows at 61 / 71; for the C47: CAL47.p47u)')).rstrip('\n')]
    out += narrative()
    out += ['@ ---- Technical notes ----',
            '@ After ";": the label\'s name on each LBL and XEQ, the register\'s meaning on each STO, RCL, RCL+',
            '@ and DSE, what each command and each structure step does. The listing is indented by structure.',
            '@', '']
    for k, step in enumerate(plain):
        if ';' in step or step.lstrip().startswith(('#', '@')):
            raise SystemExit('step %d: %r would not survive rejig' % (k + 1, step))
        for key in ([step] if step in blocks else []) + ([inside[k]] if k in inside else []):
            if blocks[key][1]:
                if out[-1] != '':
                    out.append('@')
                out += ['@ ' + c if c.strip() else '@' for c in blocks[key][1]]
        note = ''
        m = re.fullmatch(r'(IF|ELSE|ENDIF|DO|WHILE|ENDDO|REPEAT|UNTIL) (\d+)', step)
        if m:                                                    # what the structure step does
            note = STRUCT[m.group(1)] % m.group(2)
        if step in ops:                                          # what the command does
            note = ops[step]
        m = re.fullmatch(r'(STO[+-]?|RCL[+×÷-]?|DSE|ISG) (\d\d|R\.\d\d)', step)
        if m and m.group(2).lstrip('R') in regs:                 # the register's meaning
            r = m.group(2)
            note = '%s %s' % (r if r.startswith('R.') else 'R' + r, regs[r.lstrip('R')])
            if m.group(1) == 'DSE':
                note = '%s - 1; true while > 0 (%s)' % (r if r.startswith('R.') else 'R' + r, regs[r.lstrip('R')])
        m = re.fullmatch(r'(LBL|XEQ) (\d\d|"[^"]+")', step)
        if m and m.group(2).strip('"') in names or (m and m.group(2) in names):
            nm = names.get(m.group(2), names.get(m.group(2).strip('"')))
            note = nm if m.group(1) == 'LBL' else '-> ' + nm
        if k and plain[k - 1] == 'RCL 14' and step in keys:
            note = 'key code: ' + keys[step]
        if step in ('51', '61', '71') and k + 1 < len(plain) and plain[k + 1] in ('STO 25', 'STO 26'):
            note = '%s key code (%s)' % ('UP' if plain[k + 1] == 'STO 25' else 'DOWN', model)
        if k in own:                                             # its own comment comes first
            note = own[k]
        line = shown[k]                                          # the step with its indentation
        out.append((line.ljust(COL) + '; ' + note if len(line) < COL else line + '  ; ' + note) if note else line)
    os.makedirs(OUT, exist_ok=True)
    name = 'CAL47' if model == 'C47' else 'CAL47_R47'
    with open(os.path.join(OUT, name + '.p47u'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(out).rstrip('\n') + '\n')
    ncom = sum(1 for ln in out if ln.startswith('@ ') or re.search(r'\s; ', ln))
    print('build/forum/%s.p47u  %d steps, %d comment lines, version %s' % (name, len(plain), ncom, VERSION))


if __name__ == '__main__':
    build('C47')
    build('R47')
