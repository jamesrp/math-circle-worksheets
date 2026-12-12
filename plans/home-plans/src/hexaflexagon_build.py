#!/usr/bin/env python3
"""Rebuild plans/home-plans/2026-12-19-hexaflexagons.pdf: the plan's pages, then the two strip pages.

    python3 plans/home-plans/src/hexaflexagon_build.py

Runs the checker, draws the strip pages (reportlab, DejaVu Sans embedded), builds the plan with
the room plans' builder (pandoc and LibreOffice), and appends the strip pages with pdfunite.
"""
import pathlib, shutil, subprocess, sys, tempfile

SRC = pathlib.Path(__file__).resolve().parent
HOME = SRC.parent
ROOT = HOME.parent.parent
plan = HOME / "2026-12-19-hexaflexagons.md"
strips = HOME / "2026-12-19-hexaflexagons-strips.pdf"
subprocess.run([sys.executable, str(SRC / "hexaflexagon_check.py")], check=True, stdout=subprocess.DEVNULL)
subprocess.run([sys.executable, str(SRC / "hexaflexagon_templates.py")], check=True)
subprocess.run([sys.executable, str(ROOT / "plans/room-plans/build/build.py"), str(plan)], check=True)
with tempfile.TemporaryDirectory() as tmp:
    joined = pathlib.Path(tmp) / "joined.pdf"
    subprocess.run(["pdfunite", str(plan.with_suffix(".pdf")), str(strips), str(joined)], check=True)
    shutil.copy(joined, plan.with_suffix(".pdf"))
print("appended the strip pages to", plan.with_suffix(".pdf"))
