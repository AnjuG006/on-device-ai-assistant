"""Score private universities from data.csv and write university_scores.xlsx. Run: python score.py"""
import csv
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

W = {"univ": 30, "eng": 35, "placed": 20, "salary": 15}
rows = list(csv.DictReader(open("data.csv", encoding="utf-8")))
num = lambda v: float(v) if v else None

for r in rows:
    # Engineering-programme outcomes where the institute is in the engineering list, else university-wide.
    r["p"] = num(r["eng_placed_pct"] or r["univ_placed_pct"])
    r["s"] = num(r["eng_salary_lakh"] or r["univ_salary_lakh"])

def norm(key, value):
    vals = [num(r[key]) if isinstance(r[key], str) else r[key] for r in rows]
    vals = [v for v in vals if v is not None]
    return (value - min(vals)) / (max(vals) - min(vals))

for r in rows:
    r["pts"] = [W["univ"] * norm("univ_score", num(r["univ_score"])),
                W["eng"] * norm("eng_score", num(r["eng_score"])) if r["eng_score"] else 0,
                W["placed"] * norm("p", r["p"]), W["salary"] * norm("s", r["s"])]
    r["total"] = sum(r["pts"])
rows.sort(key=lambda r: -r["total"])

wb = Workbook()
ws = wb.active
ws.title = "Top 25"
head = ["Rank", "University", "State", "NIRF University score", "NIRF Engineering score", "Placed %",
        "Median salary (lakh)", "University pts /30", "Engineering pts /35", "Placement pts /20",
        "Salary pts /15", "Total /100"]
ws.append(head)
for i, r in enumerate(rows[:25], 1):
    n = i + 1
    ws.append([i, r["name"], r["state"], num(r["univ_score"]), num(r["eng_score"]), r["p"], r["s"],
               *[round(x, 1) for x in r["pts"]], f"=SUM(H{n}:K{n})"])
allws = wb.create_sheet("All candidates")
allws.append(["University", "Total /100"])
for r in rows:
    allws.append([r["name"], round(r["total"], 1)])
m = wb.create_sheet("Method")
for line in [["Feature", "Weight", "Why it matters for an AI enabled campus", "Calculation"],
    ["NIRF 2025 University score", 30, "Overall teaching, research and outcome strength: capacity to adopt something new", "Min-max scaled across candidates"],
    ["NIRF 2025 Engineering score", 35, "Depth of the engineering/CS base that would run and use AI tools", "Min-max scaled; 0 if not in the engineering top 100"],
    ["Placed %", 20, "Employability pressure: a reason to buy AI-skills and student-support tools", "Engineering figure if listed, else university figure"],
    ["Median salary", 15, "Proxy for graduate outcomes and ability to pay (weak proxy)", "Same source rule as Placed %"],
    ["Not scored", "", "AI initiatives: checked for the top five only, so scoring it would be unfair to the rest", "See NOTES.md"]]:
    m.append(line)
for sheet in wb:
    for c in sheet[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3864")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    sheet.freeze_panes = "A2"
    for col in "ABCDEFGHIJKL":
        sheet.column_dimensions[col].width = 14
ws.column_dimensions["A"].width = 6; ws.column_dimensions["B"].width = 55
allws.column_dimensions["A"].width = 55
m.column_dimensions["A"].width = 30; m.column_dimensions["C"].width = 75; m.column_dimensions["D"].width = 50
wb.save("university_scores.xlsx")
for i, r in enumerate(rows[:25], 1):
    print(i, r["name"], round(r["total"], 1), [round(x, 1) for x in r["pts"]])
print(len(rows), "candidates")
