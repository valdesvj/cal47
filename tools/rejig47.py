#!/usr/bin/env python3
"""rejig47.py - rejig, and then the characters rejig does not know yet put back into the .p47.

rejig 0.46 has no code for the glyphs c43 master added on 22 Dec 2026 (!2024: the moon phases U+045B-U+0464, on
loan code points): it writes them as '?' and warns. Here each string step that holds one is first written with a
placeholder of plain letters ('QJ' and a number), and after rejig the placeholder's bytes in the .p47 are replaced
with the string in the C47's own encoding (a character u: one byte below 0x80, else two bytes, 0x8000 + u below
0x2000, 0xA000 + u - 0x2000 above, as in the firmware's fonts.h), with the string's new length and the program's
new byte count. When rejig knows the characters, the result is the same as rejig's own.

  python3 tools/rejig47.py LISTING.txt -o OUT.p47"""
import os, re, subprocess, sys, tempfile

LOAN = re.compile('[\u0450-\u0464]')      # the C47's loan code points that rejig 0.46 does not know


def c47bytes(text):
    out = []
    for ch in text:
        u = ord(ch)
        if u < 0x80:
            out.append(u)
        else:
            c = 0x8000 + u if u < 0x2000 else 0xA000 + u - 0x2000
            out += [c >> 8, c & 0xFF]
    return out


def compile(src_text, out_p47, rejig=None):
    rejig = rejig or os.environ.get('REJIG') or 'rejig'
    fixes, lines = [], []
    for ln in src_text.split('\n'):
        m = re.fullmatch(r'(\s*)"(.*)"(\s*(;.*)?)', ln)
        if m and LOAN.search(m.group(2)):
            ph = 'QJ%d' % len(fixes)
            assert ph not in src_text
            fixes.append((ph, m.group(2)))
            ln = '%s"%s"%s' % (m.group(1), ph, m.group(3))
        lines.append(ln)
    with tempfile.TemporaryDirectory() as t:
        tmp = os.path.join(t, 'in.txt')
        open(tmp, 'w', encoding='utf-8').write('\n'.join(lines))
        subprocess.run([rejig, tmp, '-o', out_p47], check=True)
    L = open(out_p47, encoding='ascii').read().split('\n')
    i = L.index('PROGRAM')
    b = [int(x) for x in L[i + 2:] if x.strip()]
    assert int(L[i + 1]) == len(b)
    for ph, text in fixes:
        old = [253, len(ph)] + c47bytes(ph)
        at = [k for k in range(len(b)) if b[k:k + len(old)] == old]
        assert len(at) == 1, (ph, len(at))
        new = c47bytes(text)
        b[at[0]:at[0] + len(old)] = [253, len(new)] + new
    open(out_p47, 'w', encoding='ascii').write('\n'.join(L[:i + 1] + [str(len(b))] + [str(x) for x in b]) + '\n')
    return len(fixes)


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) != 3 or a[1] != '-o':
        sys.exit(__doc__)
    n = compile(open(a[0], encoding='utf-8').read(), a[2])
    print('%s: %d string(s) with characters rejig does not know, put back' % (a[2], n))
