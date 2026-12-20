#!/usr/bin/env python3
"""Check that the schematic's netlist has not changed.

The schematic may be rearranged for readability, but its connections must stay the same.
This script reduces a KiCad netlist (kicadsexpr format) to sorted text lines and compares
them with a baseline:

  component lines:  C <ref> | <value> | <footprint> | <flags: dnp, exclude_from_bom, ...>
  pin lines:        P <ref>.<pin> | <net name>

Power symbols (#PWR...) are not components, so adding or removing them is fine as long as
the nets stay the same.

Usage (run in the repository root):

  kicad-cli sch export netlist --format kicadsexpr -o build/sch.net uaefi-adapter-NB2.kicad_sch
  python tools/check_netlist.py compare docs/handover/netlist-baseline.txt build/sch.net

To write a new baseline after an intended circuit change:

  python tools/check_netlist.py dump build/sch.net > docs/handover/netlist-baseline.txt
"""
import re
import sys


def _block_end(t, s):
    depth, i, n = 0, s, len(t)
    while i < n:
        c = t[i]
        if c == '"':
            i += 1
            while t[i] != '"':
                if t[i] == '\\':
                    i += 1
                i += 1
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ValueError('unbalanced parentheses')


def _blocks(t, name, s, e):
    out, pat, i = [], re.compile(r'\(' + name + r'[\s)]'), s
    while True:
        m = pat.search(t, i, e)
        if not m:
            return out
        j = _block_end(t, m.start())
        out.append(t[m.start():j])
        i = j


def reduce_netlist(path):
    t = open(path, encoding='utf-8').read()
    lines = []
    cs = t.index('(components')
    for b in _blocks(t, 'comp', cs, _block_end(t, cs)):
        ref = re.search(r'\(ref "([^"]+)"\)', b).group(1)
        value = re.search(r'\(value "([^"]*)"\)', b).group(1)
        fp = re.search(r'\(footprint "([^"]*)"\)', b)
        flags = sorted(f for f in ('dnp', 'exclude_from_bom', 'exclude_from_board', 'exclude_from_pos_files')
                       if re.search(r'\(property\s*\(name "%s"\)' % f, b))
        lines.append('C %s | %s | %s | %s' % (ref, value, fp.group(1) if fp else '', ' '.join(flags)))
    ns = t.index('(nets')
    for b in _blocks(t, 'net', ns + 1, _block_end(t, ns)):
        name = re.search(r'\(name "([^"]*)"\)', b).group(1)
        for nb in _blocks(b, 'node', 0, len(b)):
            lines.append('P %s.%s | %s' % (re.search(r'\(ref "([^"]+)"\)', nb).group(1),
                                           re.search(r'\(pin "([^"]+)"\)', nb).group(1), name))
    return sorted(lines)


def main(argv):
    if len(argv) == 3 and argv[1] == 'dump':
        sys.stdout.reconfigure(encoding='utf-8', newline='\n')
        print('\n'.join(reduce_netlist(argv[2])))
        return 0
    if len(argv) == 4 and argv[1] == 'compare':
        base = [ln for ln in open(argv[2], encoding='utf-8').read().splitlines() if ln.strip()]
        new = reduce_netlist(argv[3])
        gone = sorted(set(base) - set(new))
        added = sorted(set(new) - set(base))
        if not gone and not added:
            print('OK: netlist matches the baseline (%d components, %d pins)' % (
                sum(1 for ln in new if ln.startswith('C ')), sum(1 for ln in new if ln.startswith('P '))))
            return 0
        print('DIFFERENT: %d line(s) only in the baseline, %d line(s) only in the new netlist' % (len(gone), len(added)))
        for ln in gone:
            print('  - ' + ln)
        for ln in added:
            print('  + ' + ln)
        return 1
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
