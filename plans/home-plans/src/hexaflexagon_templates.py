#!/usr/bin/env python3
"""Draw the strip pages for the hexaflexagon home plan:
plans/home-plans/2026-12-19-hexaflexagons-strips.pdf (two landscape letter pages).

    python3 plans/home-plans/src/hexaflexagon_templates.py

Page 1: three strips for the three-face flexagon (trihexaflexagon), 40 mm triangles.
Page 2: three strips for the six-face flexagon (hexahexaflexagon), 25 mm triangles.
The step pictures are drawn from the folding simulator's own states (flexagon_sim.py), using
the recipes checked in hexaflexagon_check.py, so they show what the paper actually does.
Printed at actual size the 50 mm bar on each page measures 50 mm.
"""
import math, pathlib, sys
SRC = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))

TRI_SIDE_MM = 38
HEXA_SIDE_MM = 25
PAGE_W_MM, PAGE_H_MM = 279.4, 215.9
MARGIN_MM = 10

if __name__ == "__main__":
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from flexagon_sim import Strip, H
    import hexaflexagon_check as chk

    FONT_DIR = pathlib.Path("/usr/share/fonts/truetype/dejavu")
    pdfmetrics.registerFont(TTFont("DV", str(FONT_DIR / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DVB", str(FONT_DIR / "DejaVuSans-Bold.ttf")))
    OUT = SRC.parent / "2026-12-19-hexaflexagons-strips.pdf"
    RED = (0.85, 0.1, 0.1)
    GREY = (0.82, 0.82, 0.82)

    c = canvas.Canvas(str(OUT), pagesize=(PAGE_W_MM * mm, PAGE_H_MM * mm), initialFontName="DV", initialFontSize=10)
    c.setTitle("Hexaflexagon strips")

    def P(x, y):
        return (x * mm, y * mm)

    def poly(pts, fill=None, stroke=(0, 0, 0), width=0.6, dash=None):
        p = c.beginPath()
        p.moveTo(*P(*pts[0]))
        for q in pts[1:]:
            p.lineTo(*P(*q))
        p.close()
        c.setLineWidth(width)
        c.setStrokeColorRGB(*stroke)
        c.setDash(dash or [])
        if fill:
            c.setFillColorRGB(*fill)
        c.drawPath(p, stroke=1, fill=1 if fill else 0)
        c.setDash([])

    def line(a, b, color=(0, 0, 0), width=0.6, dash=None):
        c.setStrokeColorRGB(*color)
        c.setLineWidth(width)
        c.setDash(dash or [])
        c.line(*P(*a), *P(*b))
        c.setDash([])

    def text(x, y, s, size=10, font="DV", centre=False, color=(0, 0, 0)):
        c.setFillColorRGB(*color)
        c.setFont(font, size)
        if centre:
            c.drawCentredString(x * mm, y * mm, s)
        else:
            c.drawString(x * mm, y * mm, s)

    def header(title, sub):
        text(MARGIN_MM, PAGE_H_MM - MARGIN_MM - 5, title, 15, "DVB")
        text(MARGIN_MM + 90, PAGE_H_MM - MARGIN_MM - 5, sub, 9.5, color=(0.25, 0.25, 0.25))

    def steps(lines, top):
        y = top
        for ln in lines:
            text(MARGIN_MM, y, ln, 10)
            y -= 5.2
        return y

    def draw_strip(n, side, x0, y0, dashed=(), glue_note=True, numsize=9):
        s = Strip(n)
        def T(p):
            return (x0 + p[0] * side, y0 + p[1] / H * side * math.sqrt(3) / 2)
        for i in range(n):
            pts = [T(s.tmpl[i][k]) for k in "abc"]
            poly(pts, fill=GREY if i == n - 1 else None, width=0.7)
            cx = sum(p[0] for p in pts) / 3
            cy = sum(p[1] for p in pts) / 3
            text(cx, cy - numsize * 0.12, str(i + 1), numsize, "DVB", centre=True)
            if i == n - 1 and glue_note:
                text(cx, cy - numsize * 0.12 - 4.2, "glue", 7, centre=True, color=(0.3, 0.3, 0.3))
        for (u, v, shared) in s.hinges:
            a, b = [T(s.tmpl[u][cu]) for cu, _ in shared]
            if (u + 1, v + 1) in dashed:
                line(a, b, width=1.1, dash=[2.2, 1.6])
        return s

    def stage_picture(n, snap, nxt, box, label):
        """Draw the top layer of every stack, fitted into box = (x, y, w, h)."""
        s = Strip(n)
        s.restore(snap)
        pts_all = [p for u in s.units for p in s.pos[u].values()]
        bx, by, bw, bh = box
        options = []
        for r in range(6):  # turn the picture by a multiple of 60 degrees if that uses the box much better
            ang = r * math.pi / 3
            ca, sa = math.cos(ang), math.sin(ang)
            rot = lambda p, ca=ca, sa=sa: (ca * p[0] - sa * p[1], sa * p[0] + ca * p[1])
            q = [rot(p) for p in pts_all]
            xs = [p[0] for p in q]; ys = [p[1] for p in q]
            sc = min((bw - 2) / (max(xs) - min(xs)), (bh - 8) / (max(ys) - min(ys)))
            one = [rot(p)[0] for p in s.pos[0].values()]
            one_left = sum(one) / 3 < (max(xs) + min(xs)) / 2
            options.append((sc, rot, xs, ys, one_left))
        best = options[0]
        top = max(o[0] for o in options)
        if best[0] < 0.6 * top:  # keep the strip as laid down unless it would be tiny
            best = max((o for o in options if o[4]), key=lambda o: o[0])
        best = best[:4]
        sc, rot, xs, ys = best
        ox = bx + (bw - sc * (max(xs) - min(xs))) / 2 - sc * min(xs)
        oy = by + 7 + (bh - 8 - sc * (max(ys) - min(ys))) / 2 - sc * min(ys)
        def T(p):
            p = rot(p)
            return (ox + sc * p[0], oy + sc * p[1])
        for st in s.stacks.values():
            u = st[0]
            pts = [T(s.pos[u][k]) for k in "abc"]
            printed = s.orient(u) == 1
            is_tab = (u == n - 1)
            poly(pts, fill=(GREY if is_tab else (1, 1, 1)) if printed or is_tab else (0.93, 0.93, 0.93), width=0.5)
            if printed:
                cx = sum(p[0] for p in pts) / 3
                cy = sum(p[1] for p in pts) / 3
                text(cx, cy - 0.9, str(u + 1), max(5, min(8, sc * 0.28)), "DV", centre=True)
            if len(st) > 1:
                pass
        if nxt:
            a, b = nxt
            h = [x for x in s.hinges if x[0] == a - 1][0]
            p1, p2 = [T(s.pos[a - 1][cu]) for cu, _ in h[2]]
            line(p1, p2, color=RED, width=2.0)
        text(bx + bw / 2, by + 1.5, label, 8, centre=True)

    def stage_row(n, build, top, height, labels):
        stages = []
        build(stages)
        k = len(stages)
        w = (PAGE_W_MM - 2 * MARGIN_MM) / k
        for i, (snap, nxt) in enumerate(stages):
            stage_picture(n, snap, nxt, (MARGIN_MM + i * w, top - height, w, height), labels[i])

    # ---------------- page 1: three-face flexagon ----------------
    header("Three-face flexagon", "You need: scissors, a glue stick or tape, 3 crayons or colored pencils.")
    y = steps([
        "1.  Cut out one strip. Crease every line both ways (fold it forward, then back).",
        "2.  Lay it numbers up, 1 on the left. Fold on the red line: lift the long end and lay it over on top.",
        "3.  Do the same at the next red line, between 5 and 6 (its numbers face down now), then between 8 and 9.",
        "4.  Triangle 10 lands on triangle 1. Glue it down: that makes a hexagon.",
        "5.  Color the top, turn it over and color the bottom. Then pinch it into a star and open the middle. A white face!",
        "     If it won't open, turn it a sixth of a turn and pinch the next corner.",
    ], PAGE_H_MM - MARGIN_MM - 13)
    stage_row(chk.TRI_N, chk.build_tri, y - 1, 30,
              ["start: fold 2|3", "fold 5|6", "fold 8|9", "glue 10 onto 1"])
    side = TRI_SIDE_MM
    x0 = (PAGE_W_MM - (chk.TRI_N + 1) / 2 * side) / 2
    yy = y - 1 - 30 - 4
    h = side * math.sqrt(3) / 2
    for r in range(3):
        yb = yy - h - r * (h + 4)
        draw_strip(chk.TRI_N, side, x0, yb, numsize=11)
    bar_y = MARGIN_MM + 1
    x0b = PAGE_W_MM - MARGIN_MM - 50
    line((x0b, bar_y), (x0b + 50, bar_y), width=1)
    for t in range(0, 51, 10):
        line((x0b + t, bar_y - 1.2), (x0b + t, bar_y + 1.2), width=0.6)
    note = "This bar is 50 mm long. If it is shorter, print at actual size (100%)."
    c.setFont("DV", 7.5)
    c.setFillColorRGB(0.3, 0.3, 0.3)
    c.drawRightString((x0b - 3) * mm, (bar_y - 1) * mm, note)
    c.showPage()

    # ---------------- page 2: six-face flexagon ----------------
    header("Six-face flexagon", "You need: scissors, a glue stick or tape, 6 crayons or colored pencils.")
    y = steps([
        "1.  Cut out one strip. Crease every line both ways.",
        "2.  Fold every dashed line so the blank sides touch. The strip gets half as long, with numbers on both sides.",
        "3.  Now fold it like the small flexagon. At each red line lift the long end and lay it over on top:",
        "     between 4 and 5, then between 10 and 11, then between 16 and 17.",
        "4.  Tab 19 lands on triangle 1. Glue it down.",
        "5.  Color the top, turn over, color the bottom. Flex. Each time a white face appears, give it a new color.",
        "     How many colors can you find? Which colors can you see at the same time, top and bottom?",
    ], PAGE_H_MM - MARGIN_MM - 13)
    stage_row(chk.HEXA_N, chk.build_hexa, y - 1, 32,
              ["after step 2: fold 4|5", "fold 10|11", "fold 16|17", "glue 19 onto 1"])
    side = HEXA_SIDE_MM
    x0 = (PAGE_W_MM - (chk.HEXA_N + 1) / 2 * side) / 2
    yy = y - 1 - 32 - 6
    h = side * math.sqrt(3) / 2
    for r in range(3):
        yb = yy - h - r * (h + 6)
        draw_strip(chk.HEXA_N, side, x0, yb, dashed=chk.HEXA_STEP1, numsize=8)
    line((x0b, bar_y), (x0b + 50, bar_y), width=1)
    for t in range(0, 51, 10):
        line((x0b + t, bar_y - 1.2), (x0b + t, bar_y + 1.2), width=0.6)
    c.setFont("DV", 7.5)
    c.setFillColorRGB(0.3, 0.3, 0.3)
    c.drawRightString((x0b - 3) * mm, (bar_y - 1) * mm, note)
    c.showPage()
    c.save()
    print("wrote", OUT)
