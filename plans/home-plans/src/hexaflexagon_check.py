#!/usr/bin/env python3
"""Checks every claim the hexaflexagon home plan (2026-12-19-hexaflexagons) and its strip
templates make about folding and faces.

    python3 plans/home-plans/src/hexaflexagon_check.py

Uses the flat-folding simulator in flexagon_sim.py. Triangles are numbered from 1 here, as
printed on the strips (the simulator counts from 0). The templates import the build recipes
from this file, so the printed fold lines are the ones checked here.

What is checked by simulation:
  three-face strip: the build, where the tab lands, three faces of six triangle sides,
  which corners can open, the cycle of faces, and that a picture drawn on a face comes back
  with every triangle turned.
  six-face strip: the build (step 1 pairs, then three folds between printed numbers that are
  face up at that moment), where the tab lands, the pats of 2 and 4 layers, 36 sides in six
  faces of six.
What is NOT checked here: the six-face flexagon's map of which faces show together. The
simulator's flex rule reproduces the three-face flexagon but over-counts the six-face one, so
the plan takes that map from Gardner (1956) and states it as his.
"""
import math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flexagon_sim import Strip, FlexError, state_key, corner_at_centre

# Build recipes, in printed numbering (1 = left end of the strip, printed side up).
# A fold "between a and b" means: lift the part of the strip holding the higher numbers and lay
# it over on top (a valley fold toward you).
TRI_N = 10
TRI_FOLDS = [(2, 3), (5, 6), (8, 9)]
HEXA_N = 19
HEXA_STEP1 = [(2 * k + 1, 2 * k + 2) for k in range(9)]      # 1|2, 3|4, ..., 17|18: blank sides touch
HEXA_STEP2 = [(4, 5), (10, 11), (16, 17)]


def fold_valley(s, a, b):
    """Fold between printed triangles a|b, laying the higher end over on top."""
    k = a - 1
    up = "front" if s.orient(k) == 1 else "back"
    kind = s.fold(k, up)
    assert kind == "valley"


def build_tri(stages=None):
    s = Strip(TRI_N)
    for a, b in TRI_FOLDS:
        if stages is not None:
            stages.append((s.snapshot(), (a, b)))
        fold_valley(s, a, b)
    if stages is not None:
        stages.append((s.snapshot(), None))
    s.close()
    return s


def build_hexa(stages=None):
    s = Strip(HEXA_N)
    for a, b in HEXA_STEP1:
        k = a - 1
        assert s.fold(k, "back") in ("valley", "mountain")   # blank (back) sides touch
    for a, b in HEXA_STEP2:
        if stages is not None:
            stages.append((s.snapshot(), (a, b)))
        fold_valley(s, a, b)
    if stages is not None:
        stages.append((s.snapshot(), None))
    s.close()
    return s


def flex_graph(s, allow_ambiguous=None):
    start = s.snapshot()
    labels, seen, moves = {}, {}, {}
    def lab(f):
        if f not in labels:
            labels[f] = len(labels) + 1
        return labels[f]
    q = [start]
    while q:
        sn = q.pop()
        s.restore(sn)
        k = state_key(s)
        if k in seen:
            continue
        t, b = s.faces()
        seen[k] = (lab(t), lab(b))
        moves[k] = []
        for op in (0, 1, "turn"):
            for choose in ((None,) if allow_ambiguous is None or op == "turn" else allow_ambiguous):
                s.restore(sn)
                try:
                    if op == "turn":
                        s.turn_over()
                    else:
                        s.flex(op, choose)
                except FlexError:
                    continue
                assert s.layers_ok()
                if op != "turn":
                    moves[k].append(op)
                q.append(s.snapshot())
    s.restore(start)
    return labels, seen, moves


def main():
    ok = []

    # ---- three-face strip (trihexaflexagon) ----
    tri = build_tri()
    assert tri.layers_ok()
    assert tri.glued[0] is True and tri.glued[1] == (9, "front") and tri.glued[2] == (0, "front")
    ok.append("three-face strip: folding 2|3, 5|6, 8|9 (higher end laid on top each time) makes a hexagon "
              "with triangle 10 lying right on top of triangle 1, printed sides touching: glue them")
    assert sorted(len(v) for v in tri.stacks.values()) == [1, 1, 1, 2, 2, 2]
    ok.append("three-face strip: the hexagon has pats of 1 and 2 layers, alternating")
    labels, seen, moves = flex_graph(tri)
    faces = list(labels)
    assert len(faces) == 3 and all(len(f) == 6 for f in faces)
    allsides = set().union(*faces)
    assert len(allsides) == 18 and allsides == {(u, sd) for u in range(TRI_N - 1) for sd in ("front", "back")} - {(0, "front")} | {(9, "back")}
    ok.append("three-face strip: 3 faces of 6 triangle sides each; the 18 visible sides split exactly into them")
    assert len(seen) == 6 and sorted(set(tuple(sorted(v)) for v in seen.values())) == [(1, 2), (1, 3), (2, 3)]
    assert all(len(m) == 1 for m in moves.values())
    ok.append("three-face strip: every pair of faces shows together (top and bottom), and in every position exactly "
              "one of the two sets of alternate corners opens (if it won't open, turn it a sixth and try again)")
    # each flex hides one of the two visible faces and shows the third
    s = tri
    start = s.snapshot()
    q = [start]; checked = 0; done = set()
    while q:
        sn = q.pop(); s.restore(sn); k = state_key(s)
        if k in done:
            continue
        done.add(k)
        before = set(seen[k])
        for p in (0, 1):
            s.restore(sn)
            try:
                s.flex(p)
            except FlexError:
                continue
            after = set(seen[state_key(s)])
            assert len(before & after) == 1 and len(after - before) == 1
            checked += 1
            q.append(s.snapshot())
        s.restore(sn); s.turn_over(); q.append(s.snapshot())
    assert checked == 6
    ok.append("three-face strip: each flex keeps one of the two faces you could see and brings out the third")
    # pictures come back turned
    looks = {}
    s.restore(start)
    q = [start]; done = set()
    while q:
        sn = q.pop(); s.restore(sn); k = state_key(s)
        if k in done:
            continue
        done.add(k)
        topface = seen[k][0]
        look = {}
        for st in s.stacks.values():
            look[s.up_side(st[0])] = corner_at_centre(s, st[0])
        looks.setdefault(topface, []).append(look)
        for op in (0, 1, "turn"):
            s.restore(sn)
            try:
                s.turn_over() if op == "turn" else s.flex(op)
            except FlexError:
                continue
            q.append(s.snapshot())
    for f, ls in looks.items():
        assert len(ls) == 2 and set(ls[0]) == set(ls[1])
        assert all(ls[0][side] != ls[1][side] for side in ls[0])
    ok.append("three-face strip: each face shows on top in two looks, one with each of the other two faces underneath; "
              "between the looks every one of its six triangles has a different corner at the centre, so a picture drawn "
              "across the face is scrambled when the face is back with the other color underneath, and whole with the first")
    # a fold the wrong way: still closes, never flexes
    import itertools
    for kinds in itertools.product(("over", "under"), repeat=3):
        w = Strip(TRI_N)
        for (a, b), kd in zip(TRI_FOLDS, kinds):
            k = a - 1
            up = "front" if w.orient(k) == 1 else "back"
            w.fold(k, up if kd == "over" else ("back" if up == "front" else "front"))
        w.close()
        lw, sw, mw = flex_graph(w)
        if len(set(kinds)) == 1:
            assert len(lw) == 3 and len(sw) == 6
        else:
            assert len(lw) == 2 and len(sw) == 2 and all(not m for m in mw.values())
    ok.append("three-face strip: if the three folds don't all go the same way (one tucked under instead of over), "
              "the strip still closes into a hexagon but never opens; all over (or all under) works")

    # ---- six-face strip (hexahexaflexagon) ----
    s = Strip(HEXA_N)
    for a, b in HEXA_STEP1:
        s.fold(a - 1, "back")
    assert s.layers_ok()
    cells = list(s.stacks.values())
    assert len(cells) == 10 and sorted(len(c) for c in cells) == [1] + [2] * 9
    top_printed = sorted(st[0] + 1 for st in cells if s.orient(st[0]) == 1)
    assert top_printed == [1, 4, 5, 8, 9, 12, 13, 16, 17], top_printed
    ok.append("six-face strip, step 1: folding at 1|2, 3|4, ..., 17|18 with the blank sides touching gives a straight "
              "strip of 9 two-layer triangles plus the tab 19, printed both sides; numbers 1, 4, 5, 8, 9, 12, 13, 16, 17 face up")
    for a, b in HEXA_STEP2:
        for x in (a, b):
            st = [st for st in s.stacks.values() if (x - 1) in st][0]
            assert st[0] == x - 1 and s.orient(x - 1) == 1, (a, b)
        fold_valley(s, a, b)
    ok.append("six-face strip, step 2: at each of the folds 4|5, 10|11, 16|17 both numbers are printed side up on top, "
              "so a child can find each line by its two numbers")
    tab, first = 18, 0
    st = s.stacks[s.cell(tab)]
    assert st[:2] == [tab, first]
    s.close()
    assert s.glued[0] is True and s.glued[1] == (18, "back") and s.glued[2] == (0, "front")
    assert s.layers_ok()
    assert sorted(len(v) for v in s.stacks.values()) == [2, 2, 2, 4, 4, 4]
    ok.append("six-face strip: the three folds make a hexagon with tab 19 lying right on top of triangle 1 "
              "(blank side of 19 on printed side of 1): glue them; pats of 2 and 4 layers alternate")
    labels, seen, moves = flex_graph(s, allow_ambiguous=(min, max))
    faces = list(labels)
    assert len(faces) == 6 and all(len(f) == 6 for f in faces)
    allsides = set().union(*faces)
    assert len(allsides) == 36
    ok.append("six-face strip: its 36 visible triangle sides split into 6 faces of 6")

    # ---- the six-face map, read off Gardner's published Tuckerman traverse (cited, not simulated) ----
    seq = [1, 3, 6, 1, 3, 2, 4, 3, 2, 1, 5, 2]
    pairs = {frozenset((seq[i], seq[(i + 1) % len(seq)])) for i in range(len(seq))}
    assert len(pairs) == 9
    common, shy = {1, 2, 3}, {4, 5, 6}
    assert all(frozenset(p) in pairs for p in ((1, 2), (1, 3), (2, 3)))
    assert all(sum(1 for p in pairs if f in p) == 2 and all(p - {f} <= common for p in pairs if f in p) for f in shy)
    assert {frozenset(p) for p in ((2, 3), (1, 2), (1, 3))} == {frozenset(p - {f}) for f in shy for p in [frozenset().union(*[q for q in pairs if f in q])]}
    from collections import Counter
    cnt = Counter(seq)
    assert all(cnt[f] == 3 for f in common) and all(cnt[f] == 1 for f in shy)
    ok.append("six-face map from the published traverse 1,3,6,1,3,2,4,3,2,1,5,2: consecutive faces give 9 pairs, "
              "the triangle 1-2-3 plus each shy face with a different pair of common faces (4 with 2,3; 5 with 1,2; "
              "6 with 1,3); no two shy faces together; common faces 3 times each, shy once")

    # ---- template scale ----
    from hexaflexagon_templates import TRI_SIDE_MM, HEXA_SIDE_MM, PAGE_W_MM, MARGIN_MM
    for n, side in ((TRI_N, TRI_SIDE_MM), (HEXA_N, HEXA_SIDE_MM)):
        length = (n + 1) / 2 * side
        assert length <= PAGE_W_MM - 2 * MARGIN_MM, (n, length)
    ok.append(f"templates: three-face strip {TRI_N} triangles of {TRI_SIDE_MM} mm ({(TRI_N+1)/2*TRI_SIDE_MM:.0f} mm long), "
              f"six-face strip {HEXA_N} triangles of {HEXA_SIDE_MM} mm ({(HEXA_N+1)/2*HEXA_SIDE_MM:.0f} mm long), "
              f"both inside a landscape letter page with {MARGIN_MM} mm margins")
    hexa_width = 2 * HEXA_SIDE_MM
    ok.append(f"finished sizes: three-face hexagon {2*TRI_SIDE_MM} mm across, six-face {hexa_width} mm across")

    for line in ok:
        print("OK", line)


if __name__ == "__main__":
    main()
