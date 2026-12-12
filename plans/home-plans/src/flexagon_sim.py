#!/usr/bin/env python3
"""A flat-folding simulator for straight-strip hexaflexagons.

Used by hexaflexagon_check.py (the facts in the plan) and hexaflexagon_templates.py
(the step pictures on the strip pages are drawn from its folded states).

Known limit: the flex rule reproduces the three-face flexagon exactly (its face labels
match those in "Constructing and Counting Hexaflexagons", arXiv:1704.07775) but lets the six-face flexagon open in
more ways than real paper does, so its six-face face map is not used; the plan cites
Gardner for that map.

Model. Paper is a strip of equilateral triangles hinged edge to edge. Every triangle
keeps its own three named corners; the simulator moves corners by reflections, so a
triangle's position, which side is up (front or back) and which corner sits where
are all tracked. Layers that lie on the same triangle of the plane form a stack,
listed top to bottom.

- fold(k, touch): fold the strip at the hinge between units k and k+1, moving the
  tail (k+1 to the end) so that the sides named by `touch` ("front" or "back") meet.
  The tail is reflected across the hinge line and stacked on top (valley) or under
  (mountain), its layers in reverse order. The fold is refused if a tail layer is
  trapped under (or over) a layer that stays.
- close(): glue the tab (the last triangle) to the first triangle; they must lie on
  the same triangle of the plane with nothing between them.
- After closing, the state must be a hexagon: six stacks around one centre.
- flex(parity): the pinch flex. Pairs of neighbouring stacks are folded together
  (valley) along alternate radial lines into three fins; each fin is then opened at
  the other end: its layers split into two parts, one part swinging across the fin's
  outer edge. A split is legal only if every hinge between the two parts lies on that
  edge and each part's hinges to the other fins go to one side only. The three fins
  are reassembled around the new centre (alternate old corners) by matching hinge
  edges, and the result is checked: six stacks around one centre, every hinge's two
  triangles sharing that edge, hinges between stacks unfolded.
- turn_over(): reflect the whole flexagon (stacks reverse).

Faces are the sides showing on top or bottom; a face label is a set of six sides.
"""
import math

H = math.sqrt(3) / 2


def snap(p):
    """Every corner lies on the triangular lattice: x a multiple of 1/2, y of H."""
    return (round(2 * p[0]) / 2 + 0.0, round(p[1] / H) * H + 0.0)


def key(p):
    return snap(p)


def reflect(p, a, b):
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    t = ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)
    fx, fy = ax + t * dx, ay + t * dy
    return snap((2 * fx - p[0], 2 * fy - p[1]))


def area2(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])



def layers_ok(hinges, where, posof):
    """Flat-folding sanity check. where: unit -> (stack id, depth index).
    On each hinge line, folded hinges inside one stack must nest (no crossing), and no
    hinge leaving a stack may start from a layer enclosed by a fold on that same line."""
    by_line = {}
    for (u, v, shared) in hinges:
        if u not in where or v not in where:
            continue
        line = frozenset(key(posof(u)[cu]) for cu, _ in shared)
        by_line.setdefault(line, []).append((u, v))
    for line, hs in by_line.items():
        intervals, points = {}, {}
        for u, v in hs:
            (su, iu), (sv, iv) = where[u], where[v]
            if su == sv:
                intervals.setdefault(su, []).append(tuple(sorted((iu, iv))))
            else:
                points.setdefault(su, []).append(iu)
                points.setdefault(sv, []).append(iv)
        for st, ivs in intervals.items():
            for a in ivs:
                for b in ivs:
                    if a < b and a[0] < b[0] < a[1] < b[1]:
                        return False
                for p in points.get(st, []):
                    if a[0] < p < a[1]:
                        return False
    return True


class FlexError(Exception):
    pass


class Strip:
    """A straight strip of n triangles; triangle i has corners named (i, 'a'..'c')."""

    def __init__(self, n):
        self.n = n
        bot = lambda k: (k, 0.0)
        top = lambda k: (k + 0.5, H)
        self.tmpl = {}
        for i in range(n):
            k = i // 2
            if i % 2 == 0:
                pts = [bot(k), bot(k + 1), top(k)]
            else:
                pts = [bot(k + 1), top(k + 1), top(k)]
            self.tmpl[i] = dict(zip("abc", pts))
        # hinges: unit i to i+1 along two named corners of each
        self.hinges = []
        for i in range(n - 1):
            shared = [(ci, cj) for ci in "abc" for cj in "abc"
                      if key(self.tmpl[i][ci]) == key(self.tmpl[i + 1][cj])]
            assert len(shared) == 2
            self.hinges.append((i, i + 1, tuple(shared)))
        self.units = list(range(n))
        self.pos = {i: dict(self.tmpl[i]) for i in range(n)}
        # sides: each unit has an up side and a down side, named (triangle, 'front'/'back')
        self.sides = {i: {"front": (i, "front"), "back": (i, "back")} for i in range(n)}
        self.stacks = {self.cell(i): [i] for i in range(n)}
        self.closed = False

    # geometry helpers
    def cell(self, u):
        return frozenset(key(p) for p in self.pos[u].values())

    def orient(self, u):
        """+1 if the unit shows its front on top, -1 if its back."""
        t, p = self.tmpl[u], self.pos[u]
        s0 = area2(t["a"], t["b"], t["c"])
        s1 = area2(p["a"], p["b"], p["c"])
        return 1 if (s0 > 0) == (s1 > 0) else -1

    def up_side(self, u):
        return self.sides[u]["front" if self.orient(u) == 1 else "back"]

    def down_side(self, u):
        return self.sides[u]["back" if self.orient(u) == 1 else "front"]

    def edge(self, u, names):
        return [self.pos[u][c] for c in names]

    def where(self):
        return {u: (cl, i) for cl, st in self.stacks.items() for i, u in enumerate(st)}

    def layers_ok(self):
        return layers_ok(self.hinges, self.where(), lambda u: self.pos[u])

    def check_hinges(self, require_unfolded_between_cells=True):
        for (u, v, shared) in self.hinges:
            pu = {key(self.pos[u][cu]) for cu, cv in shared}
            pv = {key(self.pos[v][cv]) for cu, cv in shared}
            for cu, cv in shared:
                if key(self.pos[u][cu]) != key(self.pos[v][cv]):
                    raise FlexError(f"hinge {u}-{v} torn")
            assert pu == pv
            if require_unfolded_between_cells and self.cell(u) != self.cell(v):
                # the two triangles must lie on opposite sides of the hinge line
                a, b = [self.pos[u][cu] for cu, _ in shared]
                ou = [p for c, p in self.pos[u].items() if c not in [x for x, _ in shared]][0]
                ov = [p for c, p in self.pos[v].items() if c not in [y for _, y in shared]][0]
                if area2(a, b, ou) * area2(a, b, ov) >= 0:
                    raise FlexError(f"hinge {u}-{v} overlaps without folding")

    # building
    def fold(self, k, touch):
        tail = [u for u in self.units if u > k]
        stay = [u for u in self.units if u <= k]
        assert self.orient(k) == self.orient(k + 1)
        up = "front" if self.orient(k) == 1 else "back"
        valley = (up == touch)
        (ck, ck1) = [h for h in self.hinges if h[0] == k][0][2][0], None
        shared = [h for h in self.hinges if h[0] == k][0][2]
        a, b = [self.pos[k][cu] for cu, _ in shared]
        # separability: in every stack, tail layers must sit above (valley) / below (mountain)
        for cellk, st in self.stacks.items():
            flags = [u in tail for u in st]
            if True in flags and False in flags:
                if valley:
                    first_stay = flags.index(False)
                    if any(flags[first_stay:]):
                        raise FlexError(f"fold at {k}: tail trapped under paper")
                else:
                    last_stay = len(flags) - 1 - flags[::-1].index(False)
                    if any(flags[:last_stay]):
                        raise FlexError(f"fold at {k}: tail trapped over paper")
        moved = {}
        for cellk in list(self.stacks):
            st = self.stacks[cellk]
            t = [u for u in st if u in tail]
            if t:
                moved[cellk] = t
                self.stacks[cellk] = [u for u in st if u not in tail]
                if not self.stacks[cellk]:
                    del self.stacks[cellk]
        for u in tail:
            self.pos[u] = {c: reflect(p, a, b) for c, p in self.pos[u].items()}
        for oldcell, t in moved.items():
            newcell = self.cell(t[0])
            st = self.stacks.get(newcell, [])
            self.stacks[newcell] = (t[::-1] + st) if valley else (st + t[::-1])
        self.check_hinges()
        return "valley" if valley else "mountain"

    def close(self):
        tab, first = self.units[-1], self.units[0]
        if self.cell(tab) != self.cell(first):
            raise FlexError("tab does not land on the first triangle")
        st = self.stacks[self.cell(tab)]
        i, j = st.index(tab), st.index(first)
        if abs(i - j) != 1:
            raise FlexError("paper between the tab and the first triangle")
        # the glued unit keeps the first triangle's corners; its sides are the two outer ones
        tab_on_top = i < j
        f_up, f_down = self.up_side(first), self.down_side(first)
        t_up, t_down = self.up_side(tab), self.down_side(tab)
        if tab_on_top:
            new_up, new_down = t_up, f_down
        else:
            new_up, new_down = f_up, t_down
        # rename sides of `first` so that up/down give the outer sides
        if self.orient(first) == 1:
            self.sides[first] = {"front": new_up, "back": new_down}
        else:
            self.sides[first] = {"back": new_up, "front": new_down}
        self.glued = (tab_on_top, t_down if tab_on_top else t_up, f_up if tab_on_top else f_down)
        # rehinge: (prev, tab) becomes (prev, first) at the matching corners
        prev = self.units[-2]
        h = [x for x in self.hinges if x[1] == tab][0]
        newshared = []
        for cu, ct in h[2]:
            p = key(self.pos[tab][ct])
            cf = [c for c, q in self.pos[first].items() if key(q) == p][0]
            newshared.append((cu, cf))
        self.hinges = [x for x in self.hinges if x[1] != tab] + [(prev, first, tuple(newshared))]
        st.remove(tab)
        self.units.remove(tab)
        del self.pos[tab]
        self.closed = True
        self.check_hinges()
        self.hexagon()

    def hexagon(self):
        """Return (centre, perimeter corners in angle order); raise if not a hexagon."""
        cells = list(self.stacks)
        if len(cells) != 6:
            raise FlexError(f"{len(cells)} stacks, not 6")
        common = set.intersection(*[set(c) for c in cells])
        if len(common) != 1:
            raise FlexError("stacks do not share one centre")
        c = next(iter(common))
        outer = sorted({p for cl in cells for p in cl if p != c},
                       key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0]))
        if len(outer) != 6:
            raise FlexError("not a hexagon")
        return c, outer

    # state description
    def faces(self):
        """(top sides, bottom sides) as frozensets of side names."""
        top = frozenset(self.up_side(st[0]) for st in self.stacks.values())
        bot = frozenset(self.down_side(st[-1]) for st in self.stacks.values())
        return top, bot

    def snapshot(self):
        return ({u: dict(p) for u, p in self.pos.items()},
                {c: list(s) for c, s in self.stacks.items()})

    def restore(self, snap):
        self.pos = {u: dict(p) for u, p in snap[0].items()}
        self.stacks = {c: list(s) for c, s in snap[1].items()}

    def turn_over(self):
        for u in self.units:
            self.pos[u] = {c: snap((-p[0], p[1])) for c, p in self.pos[u].items()}
        self.stacks = {self.cell(st[0]): st[::-1] for st in self.stacks.values()}
        self.check_hinges()

    def flex(self, parity, choose=None):
        """Valley pinch flex; fins pair stacks (j, j+1) for j = parity, parity+2, parity+4."""
        c, V = self.hexagon()
        cellof = {}
        for cl in self.stacks:
            pts = [p for p in cl if p != c]
            i0, i1 = sorted(V.index(p) for p in pts)
            j = i0 if (i1 - i0) == 1 else i1  # sector j lies between V[j] and V[j+1]
            cellof[j] = cl
        layer_cells = {}  # unit -> fin index
        fins = []
        newpos = {}
        for f in range(3):
            j = parity + 2 * f
            S0, S1 = cellof[j % 6], cellof[(j + 1) % 6]
            fold_a, fold_b = c, V[(j + 1) % 6]
            fin = []
            for u in self.stacks[S1][::-1]:
                newpos[u] = {k: reflect(p, fold_a, fold_b) for k, p in self.pos[u].items()}
                fin.append(u)
            for u in self.stacks[S0]:
                newpos[u] = dict(self.pos[u])
                fin.append(u)
            for u in fin:
                layer_cells[u] = f
            fins.append(dict(fin=fin, centre=V[j % 6], outer=(V[j % 6], V[(j + 1) % 6]),
                             axis=(c, V[j % 6])))
        # hinge position in fin coordinates
        def on_line(p, a, b):
            return abs(area2(a, b, p)) < 1e-6

        def hinge_pts(u, v, shared):
            return [newpos[u][cu] for cu, _ in shared]

        finwhere = {u: (f, i) for f, F in enumerate(fins) for i, u in enumerate(F["fin"])}
        if not layers_ok(self.hinges, finwhere, lambda u: newpos[u]):
            raise FlexError("pinch would cross the paper")
        for f, F in enumerate(fins):
            fin = F["fin"]
            good = []
            for cut in range(1, len(fin)):
                upper, lower = set(fin[:cut]), set(fin[cut:])
                ok = True
                ext = {"upper": set(), "lower": set()}
                for (u, v, shared) in self.hinges:
                    if u in fin and v in fin:
                        if (u in upper) != (v in upper):
                            pts = hinge_pts(u, v, shared)
                            if not all(on_line(p, *F["outer"]) for p in pts):
                                ok = False
                    elif (u in fin) != (v in fin):
                        mine, other = (u, v) if u in fin else (v, u)
                        ext["upper" if mine in upper else "lower"].add(layer_cells[other])
                if ok and len(ext["upper"]) <= 1 and len(ext["lower"]) <= 1 and \
                        ext["upper"] != ext["lower"]:
                    good.append(cut)
            F["cuts"] = good
        if any(len(F["cuts"]) == 0 for F in fins):
            raise FlexError("no flex this way")
        if any(len(F["cuts"]) > 1 for F in fins):
            if choose is None:
                raise FlexError("ambiguous flex: " + str([F["cuts"] for F in fins]))
            for F in fins:
                F["cuts"] = [choose(F["cuts"])]
        # open each fin: lower part stays, upper part swings across the outer edge
        placed = {}  # unit -> corner positions in the new plane (fin 0's frame)
        order = {}   # unit -> list membership for new stacks
        part_of = {}
        parts = []
        for f, F in enumerate(fins):
            cut = F["cuts"][0]
            up, lo = F["fin"][:cut], F["fin"][cut:]
            a, b = F["outer"]
            P = {}
            for u in lo:
                P[u] = dict(newpos[u])
            for u in up:
                P[u] = {k: reflect(p, a, b) for k, p in newpos[u].items()}
            F["parts"] = {"lower": (lo, False), "upper": (up[::-1], True)}
            F["P"] = P
        # fin 0 sits in place; attach the others by matching hinges across fins
        frame = {0: lambda p: p}
        frame_det = {0: 1}

        def isometry(src, dst):
            # src, dst: three point pairs; return map p -> q (affine, exact on equilateral)
            (s0, s1, s2), (d0, d1, d2) = src, dst
            ux, uy = s1[0] - s0[0], s1[1] - s0[1]
            vx, vy = s2[0] - s0[0], s2[1] - s0[1]
            det = ux * vy - uy * vx
            Ux, Uy = d1[0] - d0[0], d1[1] - d0[1]
            Vx, Vy = d2[0] - d0[0], d2[1] - d0[1]

            def m(p):
                px, py = p[0] - s0[0], p[1] - s0[1]
                al = (px * vy - py * vx) / det
                be = (ux * py - uy * px) / det
                return snap((d0[0] + al * Ux + be * Vx, d0[1] + al * Uy + be * Vy))
            d = 1 if (det > 0) == ((Ux * Vy - Uy * Vx) > 0) else -1
            return m, d

        changed = True
        while changed and len(frame) < 3:
            changed = False
            for (u, v, shared) in self.hinges:
                fu, fv = layer_cells[u], layer_cells[v]
                if fu == fv:
                    continue
                for (x, y, sh) in ((u, v, shared), (v, u, [(b2, a2) for a2, b2 in shared])):
                    fx, fy = layer_cells[x], layer_cells[y]
                    if fx in frame and fy not in frame:
                        Mx = frame[fx]
                        e = [Mx(fins[fx]["P"][x][cx]) for cx, _ in sh]
                        ox = [Mx(fins[fx]["P"][x][k]) for k in "abc" if k not in [cx for cx, _ in sh]][0]
                        oy_target = reflect(ox, e[0], e[1])
                        src = [fins[fy]["P"][y][cy] for _, cy in sh] + \
                              [fins[fy]["P"][y][k] for k in "abc" if k not in [cy for _, cy in sh]]
                        m, d = isometry(src, e + [oy_target])
                        frame[fy], frame_det[fy] = m, d
                        changed = True
        if len(frame) != 3:
            raise FlexError("fins do not join")
        newstacks = {}
        for f, F in enumerate(fins):
            M = frame[f]
            for name, (lst, swung) in F["parts"].items():
                if not lst:
                    continue
                for u in lst:
                    self.pos[u] = {k: M(p) for k, p in F["P"][u].items()}
                # stack order: lower keeps top-to-bottom; upper was reversed when it swung;
                # a reflecting frame reverses again
                seq = list(lst) if frame_det[f] == 1 else list(lst)[::-1]
                newstacks[self.cell(lst[0])] = seq
        self.stacks = newstacks
        for st in self.stacks.values():
            if len({self.cell(u) for u in st}) != 1:
                raise FlexError("a part did not stay together")
        self.hexagon()
        self.check_hinges()
        return [F["cuts"][0] for F in fins], frame_det


def corner_at_centre(s, u):
    c, _ = s.hexagon()
    return [k for k, p in s.pos[u].items() if key(p) == c][0]


def state_key(s):
    """The state up to moving the flexagon around the table (not turning it over)."""
    c, V = s.hexagon()
    def ang(cl):
        pts = [p for p in cl if p != c]
        mx = sum(p[0] for p in pts) / 2 - c[0]
        my = sum(p[1] for p in pts) / 2 - c[1]
        return math.atan2(my, mx)
    cells = sorted(s.stacks, key=ang)
    start = [i for i, cl in enumerate(cells) if s.units[0] in s.stacks[cl]][0]
    cells = cells[start:] + cells[:start]
    return tuple(tuple((u, s.orient(u), corner_at_centre(s, u)) for u in s.stacks[cl]) for cl in cells)
