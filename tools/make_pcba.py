#!/usr/bin/env python3
"""Check the board, then make the files for a JLCPCB PCBA order or quote: Gerber/drill zip, BOM, CPL.

The project files are copied first and KiCad only sees the copy, so this is safe to run
while the project is open in KiCad. Save in KiCad before running it: unsaved edits are not seen.

Usage (run in the repository root):

  python tools/make_pcba.py [output folder, default build/fab]

Checks: DRC with schematic parity, ERC, netlist against docs/handover/netlist-baseline.txt, and the
part list against the schematic. Nothing is written for the order when one of them fails.

Part numbers and rotations are in tools/pcba-parts.csv. Assembly: smt = JLCPCB fits it,
hand = soldered by hand, dnp = not fitted, none = no part (pads or copper only).
Rotation is added to KiCad's angle; it is the difference between KiCad's footprint and the
0 degree drawing on the JLCPCB part page.
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_netlist import reduce_netlist

NAME = 'uaefi-adapter-NB2'
CLI = os.environ.get('KICAD_CLI') or shutil.which('kicad-cli') or 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
BASELINE = 'docs/handover/netlist-baseline.txt'
KNOWN_ERC = {'JP15', 'P3'}  # spare pads from the template, left unconnected on purpose
# JLCPCB Economic assembly fees in USD (price page of 2026-10-22): setup + stencil, per Extended part number
FEE_FIXED, FEE_EXTENDED = 8.18 + 1.53, 3.07
LAYERS = 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts'


def run(*args):
    r = subprocess.run([CLI, *args], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        sys.exit('kicad-cli %s failed:\n%s%s' % (' '.join(args[:3]), r.stdout, r.stderr))


def natural(ref):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', ref)]


def findings(drc, erc):
    """DRC, unconnected, parity and ERC items that are not on the known list, as text lines."""
    out = []
    d = json.load(open(drc, encoding='utf-8'))
    for key, label in (('violations', 'DRC'), ('unconnected_items', 'unconnected'), ('schematic_parity', 'parity')):
        out += ['%s %s: %s' % (label, v['type'], ' / '.join(i['description'] for i in v['items'])) for v in d[key]]
    for sheet in json.load(open(erc, encoding='utf-8'))['sheets']:
        for v in sheet['violations']:
            items = [i['description'] for i in v['items']]
            if v['type'] == 'pin_not_connected' and any(set(re.findall(r'\w+', i)) & KNOWN_ERC for i in items):
                continue
            out.append('ERC %s: %s' % (v['type'], ' / '.join(items)))
    return out


def estimate(rows, boards):
    """Assembly cost: fixed fees and parts. Solder joints (under 1 USD), PCB, shipping and tax are left out."""
    need = {}
    for r in rows:
        need.setdefault(r['LCSC'], [0, r])[0] += len(r['Refs'].split()) * boards
    parts = sum(max(n + int(r['Loss']), int(r['MinQty'])) * float(r['UnitUSD']) for n, r in need.values())
    return FEE_FIXED + FEE_EXTENDED * sum(r['Class'] == 'Extended' for _, r in need.values()) + parts


def write_csv(path, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        csv.writer(f).writerows(rows)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'build/fab'
    rev = re.search(r'BOARD_REVISION=(\S+)', open('revision.txt').read()).group(1)
    base = '%s-%s' % (NAME, rev)
    work = os.path.join(out, 'work')
    gerber = os.path.join(work, 'gerber')
    os.makedirs(gerber, exist_ok=True)
    zpath, bom_path, cpl_path = (os.path.join(out, base + s) for s in ('-gerber.zip', '-BOM.csv', '-CPL.csv'))
    for f in [os.path.join(gerber, f) for f in os.listdir(gerber)] + [zpath, bom_path, cpl_path]:
        if os.path.exists(f):
            os.remove(f)
    for ext in ('kicad_sch', 'kicad_pcb', 'kicad_pro', 'kicad_dru'):
        shutil.copyfile('%s.%s' % (NAME, ext), os.path.join(work, '%s.%s' % (NAME, ext)))
    for f in ('sym-lib-table', 'fp-lib-table'):
        text = open(f, encoding='utf-8').read().replace('${KIPRJMOD}', os.getcwd().replace('\\', '/'))
        open(os.path.join(work, f), 'w', encoding='utf-8').write(text)
    pcb, sch = os.path.join(work, NAME + '.kicad_pcb'), os.path.join(work, NAME + '.kicad_sch')
    net, pos, drc, erc = (os.path.join(work, f) for f in (NAME + '.net', 'pos.csv', 'drc.json', 'erc.json'))

    jobs = (
        ('pcb', 'export', 'gerbers', '--layers', LAYERS, '--subtract-soldermask', '--use-drill-file-origin',
         '--check-zones', '-o', gerber, pcb),
        ('pcb', 'export', 'drill', '--drill-origin', 'plot', '--excellon-units', 'mm', '--excellon-separate-th',
         '-o', gerber + '/', pcb),
        ('pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--use-drill-file-origin', '--side', 'both',
         '-o', pos, pcb),
        ('sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', net, sch),
        ('pcb', 'drc', '--refill-zones', '--schematic-parity', '--severity-all', '--format', 'json', '-o', drc, pcb),
        ('sch', 'erc', '--severity-all', '--format', 'json', '-o', erc, sch),
    )
    with ThreadPoolExecutor(len(jobs)) as pool:
        list(pool.map(lambda a: run(*a), jobs))

    errors = findings(drc, erc)
    netlist = reduce_netlist(net)
    baseline = {ln for ln in open(BASELINE, encoding='utf-8').read().splitlines() if ln.strip()}
    errors += ['netlist, only in the baseline: ' + ln for ln in baseline - set(netlist)]
    errors += ['netlist, only in the schematic: ' + ln for ln in set(netlist) - baseline]

    # the part list against the schematic
    parts, rows = {}, list(csv.DictReader(open('tools/pcba-parts.csv', encoding='utf-8')))
    for row in rows:
        for ref in row['Refs'].split():
            if ref in parts:
                errors.append('%s is listed twice' % ref)
            parts[ref] = row
    comps = {}
    for line in netlist:
        if line.startswith('C '):
            ref, value, fp, flags = line[2:].split(' | ')
            comps[ref] = (value, fp, flags.split())
    errors += ['%s is not in pcba-parts.csv' % r for r in sorted(set(comps) - set(parts))]
    errors += ['%s is not in the schematic' % r for r in sorted(set(parts) - set(comps))]
    for ref in set(comps) & set(parts):
        if parts[ref]['Value'] != comps[ref][0]:
            errors.append('%s: list says %s, schematic says %s' % (ref, parts[ref]['Value'], comps[ref][0]))
        if parts[ref]['Assembly'] == 'smt' and ('dnp' in comps[ref][2] or not parts[ref]['LCSC']):
            errors.append('%s: smt, but DNP in the schematic or without a part number' % ref)

    smt = sorted((r for r in parts if parts[r]['Assembly'] == 'smt'), key=natural)
    place = {row['Ref']: row for row in csv.DictReader(open(pos, encoding='utf-8'))}
    for ref in smt:
        if ref not in place:
            errors.append('%s has no position' % ref)
        elif place[ref]['Side'] != 'top':
            errors.append('%s is on the %s side' % (ref, place[ref]['Side']))
    if errors:
        sys.exit('NG\n  ' + '\n  '.join(sorted(errors)))

    groups = {}
    for ref in smt:
        groups.setdefault((parts[ref]['LCSC'], parts[ref]['Comment']), []).append(ref)
    bom = [['Comment', 'Designator', 'Footprint', 'LCSC Part #']]
    for (lcsc, comment), refs in sorted(groups.items(), key=lambda g: natural(g[1][0])):
        bom.append([comment, ','.join(refs), comps[refs[0]][1].split(':')[-1], lcsc])
    write_csv(bom_path, bom)
    cpl = [['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation']]
    for ref in smt:
        p = place[ref]
        cpl.append([ref, '%.4f' % float(p['PosX']), '%.4f' % float(p['PosY']), 'Top',
                    '%g' % ((float(p['Rot']) + float(parts[ref]['Rotation'])) % 360)])
    write_csv(cpl_path, cpl)

    files = sorted(f for f in os.listdir(gerber) if not f.endswith('.gbrjob'))
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(os.path.join(gerber, f), f)
    print('OK: %d SMT parts, %d BOM lines, %d part numbers (%d Extended), %d Gerber/drill files -> %s' % (
        len(smt), len(bom) - 1, len({parts[r]['LCSC'] for r in smt}),
        len({parts[r]['LCSC'] for r in smt if parts[r]['Class'] == 'Extended'}), len(files), out))
    fitted = [r for r in rows if r['Assembly'] == 'smt']
    print('Assembly estimate without PCB, shipping and tax: ' + ', '.join(
        '%d boards %.0f USD' % (n, estimate(fitted, n)) for n in (2, 5)))


if __name__ == '__main__':
    main()
