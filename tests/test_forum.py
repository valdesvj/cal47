#!/usr/bin/env python3
"""tests/test_forum.py - build/forum/*.p47u (the files for the forum and the C47's PROGRAMS folder): their steps
(the '@' lines and the comments after ';' taken away) are exactly those of CAL47.txt (the R47 file: with the R47's
arrow codes); no line starts with ';' or '#' (rejig would make it a REM step); the header: Index, Author, Version,
Source, then the narrative of tools/forum/CAL47.txt before the first step; a comment block before every label.
With rejig (and Almanac 47's tools/rejig47_atext.py), each compiles to the same program as its plain listing.
  python3 tools/build_forum.py && python3 tests/test_forum.py"""
import os, re, sys, shutil, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_forum as B
ALM = os.environ.get('ALMANAC47', os.path.expanduser('~/opt/almanac47'))
FAIL = []


def check(ok, what):
    print('  %s  %s' % ('ok  ' if ok else 'FAIL', what))
    if not ok:
        FAIL.append(what)


def program(p47):
    L = open(p47, encoding='ascii').read().split('\n')
    return L[L.index('PROGRAM'):]


for name, model in (('CAL47', 'C47'), ('CAL47_R47', 'R47')):
    print('==', name)
    fn = os.path.join(ROOT, 'build', 'forum', name + '.p47u')
    lines = open(fn, encoding='utf-8').read().split('\n')
    plain = B.steps(model)
    body = [ln for ln in lines if ln.strip() and not ln.startswith('@')]
    first = lines.index(body[0])
    head = [ln for ln in lines[:first] if ln.startswith('@')]
    check(all(not ln.lstrip().startswith((';', '#')) for ln in body), 'no line starts with ; or # (no REM steps)')
    check(all(ln.startswith('@') or not ln.lstrip().startswith('@') for ln in lines), "the '@' lines start in column 1")
    steps = [ln.split(';', 1)[0].strip() for ln in body]
    check(steps == plain, 'the steps are those of CAL47.txt for the %s (%d)' % (model, len(plain)))
    for f in ('Index', 'Author', 'Version', 'Source'):
        check(any(re.match(r'@ %s: +\S' % f, h) for h in head), '@ %s:' % f)
    for part in ('What it is', 'How to use it', 'What it changes on your calculator', 'Programs and labels'):
        check(any(h.startswith('@ ---- %s ----' % part) for h in head), 'the narrative before the steps: %s' % part)
    labels = [k for k, ln in enumerate(lines) if ln.startswith('LBL ')]
    check(all(lines[k].split(';')[1:] for k in labels), 'every label has its name after ;')
    blocks = sum(1 for k in labels if lines[k - 1].startswith('@'))
    check(blocks == len(labels), '%d of the %d labels have a comment block before them' % (blocks, len(labels)))
    inside = sum(1 for ln in lines[first:] if ln.startswith('@ ') or ' ; ' in ln)
    check(inside > len(body) // 5, '%d comment lines among the %d steps' % (inside, len(body)))
    if (os.environ.get('REJIG') or shutil.which('rejig')) and os.path.isdir(os.path.join(ALM, 'tools')):
        sys.path.insert(0, os.path.join(ALM, 'tools'))
        import rejig47_atext as R
        t = tempfile.mkdtemp()
        open(os.path.join(t, 'forum.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
        open(os.path.join(t, 'plain.txt'), 'w', encoding='utf-8').write('\n'.join(plain) + '\n')
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            a, b = R.convert(os.path.join(t, 'forum.txt'))[0], R.convert(os.path.join(t, 'plain.txt'))[0]
        pa, pb = program(a), program(b)
        check(pa == pb, 'rejig: the same program as the plain listing (%s bytes)' % pa[1])
    else:
        print('  skip  rejig not found: the .p47 comparison is not run')
print('ALL OK' if not FAIL else '%d FAILED' % len(FAIL))
sys.exit(1 if FAIL else 0)
