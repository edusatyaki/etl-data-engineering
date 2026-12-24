"""python3 outline_xlsx.py out.xlsx : the course plan as a sheet (same layout as the content-plan sheet) plus a Projects tab."""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from plan_data import ROWS, COLS
from outline import PROJECTS
F = "Carlito"; fill = lambda c: PatternFill("solid", fgColor=c); thin = Side(style="thin", color="D0D7DE")
wb = Workbook(); ws = wb.active; ws.title = "ETL & Data Engineering"
def top(ws, title, sub, cols, widths):
    n = L(len(cols))
    ws.merge_cells(f"A1:{n}1"); ws.merge_cells(f"A2:{n}2")
    ws["A1"] = title; ws["A1"].font = Font(name=F, size=16, bold=True, color="FFFFFF"); ws["A1"].fill = fill("1B365D"); ws["A1"].alignment = Alignment(vertical="center")
    ws["A2"] = sub; ws["A2"].font = Font(name=F, size=10, italic=True, color="1B365D"); ws["A2"].alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 30; ws.row_dimensions[2].height = 27; ws.row_dimensions[4].height = 30
    for c, (h, w) in enumerate(zip(cols, widths), 1):
        x = ws.cell(4, c, h); x.font = Font(name=F, size=14, bold=True, color="FFFFFF"); x.fill = fill("24466F"); x.alignment = Alignment(vertical="center", wrap_text=True); x.border = Border(*[Side(style="thin")] * 4)
        ws.column_dimensions[L(c)].width = w
    ws.freeze_panes = "A5"; ws.page_setup.orientation = "landscape"; ws.page_setup.paperSize = 9; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.print_title_rows = "4:4"
def lines(t, w): return sum(max(1, -(-len(p) // int(w * .72))) for p in str(t).split("\n"))
def row(ws, r, vals, widths, band, bold):
    for c, v in enumerate(vals, 1):
        x = ws.cell(r, c, v); x.font = Font(name=F, size=14, bold=c in bold); x.alignment = Alignment(vertical="top", wrap_text=True, horizontal="center" if c == 1 else None); x.border = Border(thin, thin, thin, thin)
        if band: x.fill = fill("C0E4F7")
    ws.row_dimensions[r].height = 19 * max(lines(v, w) for v, w in zip(vals, widths)) + 6
W = [11, 32, 38, 64, 48, 48]
top(ws, "ETL & DATA ENGINEERING — 30-LECTURE PLAN", "Scoped for 50-minute lectures: core concepts are taught in class; detailed implementation, tuning and integration are carried into practical work and the two projects. Each lecture has 10 MCQs in class and 10 after class.", COLS, W)
for i, _, mod, topic, subs, imp, know in ROWS:
    row(ws, i + 4, [i, mod, topic, "\n".join("• " + s for s in subs), imp, know], W, i % 2, (2, 3))
ws.auto_filter.ref = f"A4:F{len(ROWS) + 4}"
wp = wb.create_sheet("Projects"); PW = [16, 46, 90]
top(wp, "THE TWO PROJECTS", "The three graded assignments are parts of the projects.", ["Lectures", "Project", "What students build"], PW)
r = 5
for k, p in enumerate(PROJECTS):
    for a, t in p["steps"]: row(wp, r, [int(a) if a.isdigit() else a, p["name"], t.replace("**", "").replace("`", "")], PW, k == 0, (2,)); r += 1
    row(wp, r, ["Submit", p["name"], "\n".join("• " + s.replace("`", "") for s in p["submit"])], PW, k == 0, (1, 2)); r += 1
    row(wp, r, ["Marks", p["name"], p["marks"]], PW, k == 0, (1, 2)); r += 1
wb.save(sys.argv[1])
