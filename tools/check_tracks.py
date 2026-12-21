#!/usr/bin/env python3
"""Check how regular the routing of a KiCad board is.

DRC tells whether the board is electrically correct. This script looks at tidiness, which DRC
does not cover:

  1. tracks that are not at 0 / 45 / 90 / 135 degrees
  2. tracks of the same net lying on top of each other
  3. dead-end branches (copper that leaves a net and ends nowhere)
  4. bends in open copper that are not 45 degrees (direction changes at a pad or a via are normal)
  5. via sizes in use
  6. pairs that should run side by side (how much of the length they do, and the gap)
  7. bundles (gap between neighbours)
  8. roundabout routes (routed length against the shortest 45-degree path between the two pads)

Items 1 to 5 are pass / fail and give the RESULT line. Items 6 to 8 are printed for review.

Usage (run in the repository root):

  python tools/check_tracks.py uaefi-adapter-NB2.kicad_pcb

The file is only read. Works on the KiCad 10 board format.
"""
import collections
import math
import re
import sys

# pairs that should run side by side, and bundles; edit when the design changes
PAIRS = [("/USB_D+", "/USB_D-"), ("/CANH", "/CANL"), ("/EGT+", "/EGT-"), ("/OUT_DC2+", "/OUT_DC2-")]
BUNDLES = [["/OUT_INJ1", "/OUT_INJ2", "/OUT_INJ3", "/OUT_INJ4"]]
MAX_VIA_KINDS = 3
DETOUR_LIMIT = 1.5


def parse(text):
    tok = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+')
    stack = [[]]
    for m in tok.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append([])
        elif t == ")":
            x = stack.pop()
            stack[-1].append(x)
        else:
            stack[-1].append(t[1:-1] if t.startswith('"') else t)
    return stack[0][0]


def child(n, k):
    for c in n:
        if isinstance(c, list) and c and c[0] == k:
            return c
    return None


def children(n, k):
    return [c for c in n if isinstance(c, list) and c and c[0] == k]


def load(path):
    root = parse(open(path, encoding="utf-8").read())
    segs = []
    for s in children(root, "segment"):
        a, e = child(s, "start"), child(s, "end")
        segs.append(dict(net=child(s, "net")[-1], layer=child(s, "layer")[1], w=float(child(s, "width")[1]),
                         a=(float(a[1]), float(a[2])), b=(float(e[1]), float(e[2]))))
    vias = [dict(net=child(v, "net")[-1], d=float(child(v, "size")[1]), h=float(child(v, "drill")[1]),
                 at=(float(child(v, "at")[1]), float(child(v, "at")[2]))) for v in children(root, "via")]
    pads = []
    for fp in children(root, "footprint"):
        ref = [p[2] for p in children(fp, "property") if p[1] == "Reference"][0]
        at = child(fp, "at")
        fx, fy, ang = float(at[1]), float(at[2]), math.radians(float(at[3]) if len(at) > 3 else 0.0)
        for p in children(fp, "pad"):
            net = child(p, "net")
            if not net:
                continue
            pa, sz = child(p, "at"), child(p, "size")
            px, py = float(pa[1]), float(pa[2])
            sx, sy = float(sz[1]), float(sz[2])
            if round(float(pa[3]) if len(pa) > 3 else 0.0) % 180 == 90:
                sx, sy = sy, sx
            layers = child(p, "layers")[1:]
            pads.append(dict(ref=ref, num=p[1], smd=p[2] == "smd", net=net[-1], sx=sx, sy=sy,
                             x=fx + px * math.cos(ang) + py * math.sin(ang), y=fy - px * math.sin(ang) + py * math.cos(ang),
                             layer="B.Cu" if "B.Cu" in layers and "F.Cu" not in layers else "F.Cu"))
    zone_nets = set()
    for z in children(root, "zone"):
        n = child(z, "net_name") or child(z, "net")
        if n:
            zone_nets.add(n[-1])
    return segs, vias, pads, zone_nets


def length(s):
    return math.hypot(s["b"][0] - s["a"][0], s["b"][1] - s["a"][1])


def off_angle(s):
    a = math.degrees(math.atan2(s["b"][1] - s["a"][1], s["b"][0] - s["a"][0])) % 180.0
    return min(abs(a - k) for k in (0, 45, 90, 135, 180))


def dist_to_seg(p, t):
    ax, ay = t["a"]
    bx, by = t["b"]
    l = length(t)
    if l < 1e-9:
        return math.hypot(p[0] - ax, p[1] - ay)
    u = max(0.0, min(l, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / l))
    return math.hypot(p[0] - (ax + (bx - ax) * u / l), p[1] - (ay + (by - ay) * u / l))


def in_pad(p, net, layer, pads, centre=False):
    for q in pads:
        if q["net"] != net or (q["smd"] and q["layer"] != layer):
            continue
        if centre:
            if abs(q["x"] - p[0]) < 0.06 and abs(q["y"] - p[1]) < 0.06:
                return True
        elif abs(q["x"] - p[0]) <= q["sx"] / 2 + 1e-6 and abs(q["y"] - p[1]) <= q["sy"] / 2 + 1e-6:
            return True
    return False


def overlaps(segs):
    out = []
    by = collections.defaultdict(list)
    for s in segs:
        by[(s["net"], s["layer"])].append(s)
    for group in by.values():
        for i, s in enumerate(group):
            ls = length(s)
            if ls < 1e-6:
                out.append((s, s, 0.0))
                continue
            ux, uy = (s["b"][0] - s["a"][0]) / ls, (s["b"][1] - s["a"][1]) / ls
            for t in group[i + 1:]:
                if length(t) < 1e-6:
                    continue
                d1 = abs((t["a"][0] - s["a"][0]) * -uy + (t["a"][1] - s["a"][1]) * ux)
                d2 = abs((t["b"][0] - s["a"][0]) * -uy + (t["b"][1] - s["a"][1]) * ux)
                if d1 > 0.02 or d2 > 0.02:
                    continue
                p1 = (t["a"][0] - s["a"][0]) * ux + (t["a"][1] - s["a"][1]) * uy
                p2 = (t["b"][0] - s["a"][0]) * ux + (t["b"][1] - s["a"][1]) * uy
                ov = min(ls, max(p1, p2)) - max(0.0, min(p1, p2))
                if ov > 0.05:
                    out.append((s, t, ov))
    return out


def dead_branches(segs, vias, pads, skip):
    """per net: segments (and vias) that can be peeled off from an end that reaches no pad"""
    out = {}
    for net in sorted(set(s["net"] for s in segs) - set(skip)):
        ss = [s for s in segs if s["net"] == net and length(s) > 1e-6]
        vs = [v for v in vias if v["net"] == net]
        alive, valive = set(range(len(ss))), set(range(len(vs)))

        def micro(j):   # a piece that lies completely inside a via land
            return any(all(math.hypot(ss[j][k][0] - v["at"][0], ss[j][k][1] - v["at"][1]) <= v["d"] / 2 + 1e-6 for k in "ab") for v in vs)

        def touched(i, p):
            return any(j != i and ss[j]["layer"] == ss[i]["layer"] and not micro(j) and
                       dist_to_seg(p, ss[j]) <= max(ss[j]["w"], ss[i]["w"]) / 2 for j in alive)

        def via_carries_on(vi, i):
            v = vs[vi]
            for j in alive:
                if j == i or micro(j):
                    continue
                if any(math.hypot(ss[j][k][0] - v["at"][0], ss[j][k][1] - v["at"][1]) <= v["d"] / 2 + 1e-6 for k in "ab"):
                    return True
            return in_pad(v["at"], net, "F.Cu", pads) or in_pad(v["at"], net, "B.Cu", pads)

        gone_s, gone_v = [], []
        changed = True
        while changed:
            changed = False
            for i in sorted(alive):
                s = ss[i]
                for k in "ab":
                    p = s[k]
                    if in_pad(p, net, s["layer"], pads) or touched(i, p):
                        continue
                    here = [vi for vi in valive if math.hypot(vs[vi]["at"][0] - p[0], vs[vi]["at"][1] - p[1]) <= vs[vi]["d"] / 2 + 1e-6]
                    if any(via_carries_on(vi, i) for vi in here):
                        continue
                    alive.discard(i)
                    gone_s.append(s)
                    for vi in here:
                        valive.discard(vi)
                        gone_v.append(vs[vi])
                        for j in sorted(alive):
                            if all(math.hypot(ss[j][q][0] - vs[vi]["at"][0], ss[j][q][1] - vs[vi]["at"][1]) <= vs[vi]["d"] / 2 + 1e-6 for q in "ab"):
                                alive.discard(j)
                                gone_s.append(ss[j])
                    changed = True
                    break
        if gone_s:
            out[net] = (gone_s, gone_v)
    return out


def odd_bends(segs, vias, pads):
    ends = collections.defaultdict(list)
    for s in segs:
        if length(s) < 1e-6:
            continue
        for k in "ab":
            ends[(s["net"], s["layer"], round(s[k][0], 3), round(s[k][1], 3))].append((s, k))
    out = []
    for (net, layer, x, y), lst in ends.items():
        if len(lst) != 2:
            continue
        (s, ks), (t, kt) = lst
        p = (x, y)
        if in_pad(p, net, layer, pads, centre=True) or any(v["net"] == net and math.hypot(v["at"][0] - x, v["at"][1] - y) < 0.02 for v in vias):
            continue
        o1, o2 = s["b" if ks == "a" else "a"], t["b" if kt == "a" else "a"]
        u, v = (o1[0] - x, o1[1] - y), (o2[0] - x, o2[1] - y)
        lu, lv = math.hypot(*u), math.hypot(*v)
        turn = 180 - math.degrees(math.acos(max(-1.0, min(1.0, (u[0] * v[0] + u[1] * v[1]) / (lu * lv)))))
        if turn < 0.5 or abs(turn - 45) < 1.0:
            continue
        out.append((turn, net, layer, p, in_pad(p, net, layer, pads)))
    return out


def side_by_side(segs, a, b, max_gap=3.0):
    """gap -> length for the parts of net a that run parallel to net b on the same layer"""
    g = collections.defaultdict(float)
    for s in segs:
        ls = length(s)
        if s["net"] != a or ls < 1.0:
            continue
        ux, uy = (s["b"][0] - s["a"][0]) / ls, (s["b"][1] - s["a"][1]) / ls
        for t in segs:
            lt = length(t)
            if t["net"] != b or t["layer"] != s["layer"] or lt < 1.0:
                continue
            if abs(ux * (t["b"][0] - t["a"][0]) / lt + uy * (t["b"][1] - t["a"][1]) / lt) < 0.999:
                continue
            p1 = (t["a"][0] - s["a"][0]) * ux + (t["a"][1] - s["a"][1]) * uy
            p2 = (t["b"][0] - s["a"][0]) * ux + (t["b"][1] - s["a"][1]) * uy
            lo, hi = max(0.0, min(p1, p2)), min(ls, max(p1, p2))
            if hi - lo < 1.0:
                continue
            d = abs((t["a"][0] - s["a"][0]) * -uy + (t["a"][1] - s["a"][1]) * ux) - s["w"] / 2 - t["w"] / 2
            if d < max_gap:
                g[round(d, 2)] += hi - lo
    return g


def main():
    path = sys.argv[1]
    sys.stdout.reconfigure(encoding="utf-8")
    segs, vias, pads, zone_nets = load(path)
    total = sum(length(s) for s in segs)
    print("%s: %d segments, %d vias, %.0f mm of track" % (path, len(segs), len(vias), total))

    off = [s for s in segs if length(s) > 0.2 and off_angle(s) > 0.05]
    print("\n1. tracks not at 0/45/90/135 degrees: %d" % len(off))
    for s in off:
        print("     %-14s %s  %.2f deg off, %.2f mm  (%.3f, %.3f)-(%.3f, %.3f)" % (s["net"], s["layer"], off_angle(s), length(s), *s["a"], *s["b"]))

    ov = overlaps(segs)
    print("\n2. overlapping tracks of the same net: %d" % len(ov))
    for s, t, o in ov:
        print("     %-14s %s  %.2f mm  (%.3f, %.3f)-(%.3f, %.3f) / (%.3f, %.3f)-(%.3f, %.3f)" % (s["net"], s["layer"], o, *s["a"], *s["b"], *t["a"], *t["b"]))

    dead = dead_branches(segs, vias, pads, zone_nets)
    print("\n3. nets with dead-end branches: %d   (zone nets are not checked: %s)" % (len(dead), ", ".join(sorted(zone_nets))))
    for net, (ss, vs) in dead.items():
        print("     %-14s %d segments (%.1f mm), %d vias" % (net, len(ss), sum(length(s) for s in ss), len(vs)))
        for s in ss:
            print("        %s (%.3f, %.3f)-(%.3f, %.3f)" % (s["layer"], *s["a"], *s["b"]))

    bends = odd_bends(segs, vias, pads)
    hard = [x for x in bends if not x[4]]
    print("\n4. bends in open copper that are not 45 degrees: %d   (inside a pad, not counted: %d)" % (len(hard), len(bends) - len(hard)))
    for turn, net, layer, p, inside in sorted(bends, key=lambda x: -x[0]):
        print("     %5.1f deg  %-14s %s (%.3f, %.3f)%s" % (turn, net, layer, p[0], p[1], "  inside a pad" if inside else ""))

    kinds = collections.Counter((v["d"], v["h"]) for v in vias)
    print("\n5. via sizes: %d kinds (limit %d)" % (len(kinds), MAX_VIA_KINDS))
    for (d, h), c in sorted(kinds.items()):
        print("     %.2f / %.2f mm: %d" % (d, h, c))

    print("\n6. pairs")
    for a, b in PAIRS:
        la = sum(length(s) for s in segs if s["net"] == a)
        lb = sum(length(s) for s in segs if s["net"] == b)
        g = side_by_side(segs, a, b)
        par = sum(g.values())
        print("     %-10s %6.1f mm / %-10s %6.1f mm   side by side %5.1f mm (%.0f%% of the shorter)   gaps: %s" % (
            a, la, b, lb, par, 100 * par / max(min(la, lb), 1e-9), "  ".join("%.2f mm x %.1f" % (k, v) for k, v in sorted(g.items())) or "-"))

    print("\n7. bundles (gap between neighbours: length)")
    for bundle in BUNDLES:
        for a, b in zip(bundle, bundle[1:]):
            g = side_by_side(segs, a, b)
            print("     %-10s / %-10s %s" % (a, b, "  ".join("%.2f mm x %.1f" % (k, v) for k, v in sorted(g.items())) or "-"))

    print("\n8. roundabout routes (two-part nets, routed length over %.1f times the shortest 45-degree path)" % DETOUR_LIMIT)
    bynet = collections.defaultdict(list)
    for q in pads:
        bynet[q["net"]].append(q)
    rows = []
    for net, ps in bynet.items():
        refs = sorted(set(q["ref"] for q in ps))
        if len(refs) != 2 or net in zone_nets:
            continue
        best = min(max(abs(p["x"] - q["x"]), abs(p["y"] - q["y"])) + (math.sqrt(2) - 1) * min(abs(p["x"] - q["x"]), abs(p["y"] - q["y"]))
                   for p in ps if p["ref"] == refs[0] for q in ps if q["ref"] == refs[1])
        routed = sum(length(s) for s in segs if s["net"] == net)
        if best > 5 and routed > 0:
            rows.append((routed / best, net, routed, best, refs))
    for r in sorted(rows, reverse=True):
        if r[0] >= DETOUR_LIMIT:
            print("     x%.2f  %-14s %.0f mm routed / %.0f mm shortest  (%s - %s)" % (r[0], r[1], r[2], r[3], r[4][0], r[4][1]))
    if rows:
        print("     median x%.2f over %d nets" % (sorted(r[0] for r in rows)[len(rows) // 2], len(rows)))

    ok = not off and not ov and not dead and not hard and len(kinds) <= MAX_VIA_KINDS
    print("\nRESULT: %s  (items 1 to 5: %d / %d / %d / %d / %d kinds)" % ("OK" if ok else "NG", len(off), len(ov), len(dead), len(hard), len(kinds)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
