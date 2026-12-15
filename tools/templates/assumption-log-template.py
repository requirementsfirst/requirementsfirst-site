"""Free Excel assumption log: a sorting sheet that tells assumptions, risks, constraints and choices apart, and a ranked log for the assumptions. Built by .github/workflows/build-templates.yml into public/."""
import datetime as dt
import pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter

NS = 100   # statement rows prepared
NL = 60    # assumption rows prepared
F = "Arial"
hdr_font = Font(name=F, bold=True, color="FFFFFF")
hdr_fill = PatternFill("solid", fgColor="1F3A5F")
inp_fill = PatternFill("solid", fgColor="FFF8DC")
calc_fill = PatternFill("solid", fgColor="EEF2F7")
thin = Side(style="thin", color="D0D5DD")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
base = Font(name=F, size=10)
bold = Font(name=F, size=10, bold=True)
DATE = "dd mmm yyyy"

wb = Workbook()
guide = wb.active; guide.title = "How to use"
so = wb.create_sheet("Sort")
lg = wb.create_sheet("Assumption log")
lists = wb.create_sheet("Lists")


def header(ws, cols, widths, calc_cols, nrows):
    """calc_cols: set of 1-based column numbers that hold formulas."""
    for i, (c, w) in enumerate(zip(cols, widths), 1):
        cell = ws.cell(row=1, column=i, value=c)
        cell.font = hdr_font; cell.fill = hdr_fill; cell.border = border
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[1].height = 48
    ws.freeze_panes = "C2"
    for r in range(2, nrows + 2):
        for i in range(1, len(cols) + 1):
            cell = ws.cell(row=r, column=i)
            cell.font = base; cell.border = border
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.fill = calc_fill if i in calc_cols else inp_fill


# Lists: labels in A, C, E, G, H, I; scores for impact, confidence and reach sit beside their labels.
cols = {
    "A": ("Impact if wrong", ["Critical", "High", "Medium", "Low"]), "B": ("Score", [4, 3, 2, 1]),
    "C": ("Confidence", ["Guess", "Unsure", "Likely", "Verified", "Proved false"]), "D": ("Uncertainty", [3, 2, 1, 0, 0]),
    "E": ("Reach", ["Whole project", "Several features", "One feature"]), "F": ("Score", [3, 2, 1]),
    "G": ("Logged as", ["Assumption", "Risk", "Constraint"]),
    "H": ("Confirm today", ["Confirmed", "Yes, not checked", "No, only time will tell"]),
    "I": ("Can change", ["Yes", "No"]),
}
for col, (name, vals) in cols.items():
    lists[f"{col}1"] = name; lists[f"{col}1"].font = bold
    for j, v in enumerate(vals, 2):
        lists[f"{col}{j}"] = v; lists[f"{col}{j}"].font = base
lists.sheet_state = "hidden"

# Sort: A ID, B Statement, C Logged as, D Confirm today, E Can change, F Source | G Really a, H Next step, I Label check, J In log
header(so, ["ID", "Statement, as someone said it", "What the document calls it", "Can it be confirmed today?",
            "Could the project change it?", "Confirmed by (person or document)",
            "What it really is", "Next step", "Label check", "In the assumption log?"],
       [7, 50, 15, 22, 14, 30, 15, 24, 12, 14], {7, 8, 9, 10}, NS)
LA = f"'Assumption log'!$A$2:$A${NL+1}"
for r in range(2, NS + 2):
    so[f"G{r}"] = (f'=IF(A{r}="","",IF(D{r}="","Answer column D",IF(D{r}="No, only time will tell","Risk",'
                   f'IF(OR(D{r}="Yes, not checked",F{r}=""),"Assumption",'
                   f'IF(E{r}="No","Constraint",IF(E{r}="Yes","Choice","Answer column E"))))))')
    so[f"H{r}"] = (f'=IF(G{r}="Assumption","Ask whoever can confirm it",IF(G{r}="Risk","Plan a response",'
                   f'IF(G{r}="Constraint","Design around it",IF(G{r}="Choice","Ask what changing it costs",""))))')
    so[f"I{r}"] = f'=IF(OR(A{r}="",C{r}="",LEFT(G{r},6)="Answer"),"",IF(C{r}=G{r},"OK","Relabel"))'
    so[f"J{r}"] = f'=IF(G{r}<>"Assumption","",IF(COUNTIF({LA},A{r})>0,"Yes","Add it"))'

# Assumption log: A ID, B Assumption (lookup), C Impact, D Confidence, E Reach, F Score, G Band, H Owner, I Question, J Asked, K Days waiting, L Action
header(lg, ["ID", "Assumption (from the Sort sheet)", "Impact if wrong", "Confidence", "Reach",
            "Score (0 to 100)", "Band", "Who can confirm it", "Question to ask", "Date asked", "Days waiting", "Action"],
       [7, 46, 12, 13, 16, 10, 14, 24, 46, 13, 10, 26], {2, 6, 7, 11, 12}, NL)
SA = f"Sort!$A$2:$A${NS+1}"; SB = f"Sort!$B$2:$B${NS+1}"
for r in range(2, NL + 2):
    lg[f"B{r}"] = f'=IF(A{r}="","",IFERROR(INDEX({SB},MATCH(A{r},{SA},0)),"ID not on the Sort sheet"))'
    lg[f"F{r}"] = (f'=IF(OR(A{r}="",C{r}="",D{r}="",E{r}="",D{r}="Proved false"),"",'
                   f'ROUND(INDEX(Lists!$B$2:$B$5,MATCH(C{r},Lists!$A$2:$A$5,0))'
                   f'*INDEX(Lists!$D$2:$D$6,MATCH(D{r},Lists!$C$2:$C$6,0))'
                   f'*INDEX(Lists!$F$2:$F$4,MATCH(E{r},Lists!$E$2:$E$4,0))/36*100,0))')
    lg[f"G{r}"] = (f'=IF(A{r}="","",IF(D{r}="Proved false","Proved false",IF(F{r}="","Rate it",'
                   f'IF(D{r}="Verified","Verified",IF(F{r}>=60,"Load-bearing",IF(F{r}>=30,"Watch","Low"))))))')
    lg[f"K{r}"] = (f'=IF(OR(A{r}="",J{r}="",D{r}="Verified",D{r}="Proved false"),"",'
                   f'IF($O$2="",TODAY(),$O$2)-J{r})')
    lg[f"L{r}"] = (f'=IF(OR(A{r}="",G{r}="Rate it"),"",IF(G{r}="Proved false","Change the plan, log an issue",'
                   f'IF(G{r}="Verified","None: confirmed",IF(G{r}="Low","Leave it in the log",'
                   f'IF(H{r}="","Find who can confirm it",IF(J{r}="",IF(G{r}="Load-bearing","Ask this week","Ask before design starts"),'
                   f'IF(K{r}>7,"Chase: over a week","Waiting for the answer")))))))')
    lg[f"J{r}"].number_format = DATE
    lg[f"K{r}"].number_format = "0"

# Example: refund portal for an online retailer. Synthetic.
CT, YN, TT = "Confirmed", "Yes, not checked", "No, only time will tell"
rows = [
    ("S-1", "Finance will let refunds under Rs 5,000 go through without manual approval", "Assumption", YN, None, None),
    ("S-2", "The portal must use the existing payment gateway", "Constraint", CT, "No", None),
    ("S-3", "Refund records must be kept for 8 years", "Constraint", CT, "No", "Finance Director, records retention policy"),
    ("S-4", "Order data older than 18 months is still in the main database", "Risk", YN, None, None),
    ("S-5", "The bank may move its payout cutoff time during the project", "Risk", TT, None, None),
    ("S-6", "The portal must go live before the March sale", "Constraint", CT, "Yes", "Sponsor, kickoff notes"),
    ("S-7", "The payment gateway supports partial refunds through its API", "Assumption", YN, None, None),
    ("S-8", "Support agents may keep handling refunds by email after launch", "Risk", TT, None, None),
    ("S-9", "Most refund requests today are started by customers, not by support agents", "Assumption", YN, None, None),
    ("S-10", "Refund volume will stay near 3,000 a month after launch", "Assumption", TT, None, None),
    ("S-11", "Refunds can only go back to the original payment method", "Constraint", CT, "No", "Payment gateway contract, refunds section"),
]
for i, row in enumerate(rows, 2):
    for j, v in enumerate(row, 1):
        if v is not None:
            so.cell(row=i, column=j, value=v)
D = dt.date
log = [
    ("S-1", "Critical", "Guess", "Whole project", "Finance Director", "Up to what amount can a refund be paid without a person approving it?", D(2026, 12, 3)),
    ("S-2", "High", "Guess", "Whole project", "Head of Payments", "Is using the current gateway a contract term, a policy or a habit?", None),
    ("S-9", "Critical", "Unsure", "Whole project", "Head of Customer Service", "Of last month's refunds, how many began with a customer request?", D(2026, 12, 10)),
    ("S-4", "High", "Guess", "Several features", "Platform lead", "What is the oldest order in the main database today?", D(2026, 12, 11)),
    ("S-7", "High", "Unsure", "Several features", "Integration lead", "Can you run one partial refund in the gateway sandbox?", None),
]
for i, (id_, imp, conf, reach, owner, q, asked) in enumerate(log, 2):
    for col, v in zip("ACDEHIJ", (id_, imp, conf, reach, owner, q, asked)):
        if v is not None:
            lg[f"{col}{i}"] = v


# Validation
def dv(ws, formula, rng):
    d = DataValidation(type="list", formula1=formula, allow_blank=True)
    ws.add_data_validation(d); d.add(rng)
dv(so, "=Lists!$G$2:$G$4", f"C2:C{NS+1}")
dv(so, "=Lists!$H$2:$H$4", f"D2:D{NS+1}")
dv(so, "=Lists!$I$2:$I$3", f"E2:E{NS+1}")
dv(lg, "=Lists!$A$2:$A$5", f"C2:C{NL+1}")
dv(lg, "=Lists!$C$2:$C$6", f"D2:D{NL+1}")
dv(lg, "=Lists!$E$2:$E$4", f"E2:E{NL+1}")

# Colours
red = PatternFill("solid", fgColor="F8D7DA"); amber = PatternFill("solid", fgColor="FFF3CD")
green = PatternFill("solid", fgColor="D4EDDA"); grey = PatternFill("solid", fgColor="E2E3E5")
def cf(ws, rng, anchor, mapping):
    for text, fill in mapping:
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{anchor}="{text}"'], fill=fill, font=Font(name=F, bold=True)))
cf(so, f"I2:I{NS+1}", "$I2", [("Relabel", red), ("OK", green)])
cf(so, f"J2:J{NS+1}", "$J2", [("Add it", red), ("Yes", green)])
cf(lg, f"G2:G{NL+1}", "$G2", [("Load-bearing", red), ("Proved false", red), ("Watch", amber), ("Verified", green), ("Low", grey), ("Rate it", amber)])
cf(lg, f"L2:L{NL+1}", "$L2", [("Ask this week", red), ("Chase: over a week", red), ("Change the plan, log an issue", red), ("Find who can confirm it", amber)])

# Summary block on Sort
for k, h in enumerate(["Type", "As labelled", "After sorting"], 12):
    c = so.cell(row=1, column=k, value=h); c.font = hdr_font; c.fill = hdr_fill; c.border = border
    c.alignment = Alignment(wrap_text=True, vertical="center")
for n, t in enumerate(["Assumption", "Risk", "Constraint", "Choice"], 2):
    so[f"L{n}"] = t
    so[f"M{n}"] = f"=COUNTIF($C$2:$C${NS+1},L{n})"
    so[f"N{n}"] = f"=COUNTIF($G$2:$G${NS+1},L{n})"
so["L6"] = "Labels to fix"; so["N6"] = f'=COUNTIF($I$2:$I${NS+1},"Relabel")'
for r in range(2, 7):
    for c in "LMN":
        so[f"{c}{r}"].border = border; so[f"{c}{r}"].font = bold if r == 6 else base
        if c != "L":
            so[f"{c}{r}"].fill = calc_fill
so.column_dimensions["K"].width = 3; so.column_dimensions["L"].width = 16
so.column_dimensions["M"].width = 12; so.column_dimensions["N"].width = 12

# Review date on the log: an input, so the example stays readable. Blank means today.
lg["N1"] = "Review date"; lg["N1"].font = hdr_font; lg["N1"].fill = hdr_fill
lg["O1"] = "Input"; lg["O1"].font = hdr_font; lg["O1"].fill = hdr_fill
lg["N2"] = "Clear this cell to use today's date"; lg["N2"].font = base; lg["N2"].alignment = Alignment(wrap_text=True, vertical="top")
lg["O2"] = D(2026, 12, 15); lg["O2"].number_format = DATE; lg["O2"].font = base; lg["O2"].fill = inp_fill
lg["O2"].alignment = Alignment(vertical="top")
for c in ("N1", "O1", "N2", "O2"):
    lg[c].border = border
lg.column_dimensions["M"].width = 3; lg.column_dimensions["N"].width = 22; lg.column_dimensions["O"].width = 14

for ws in (so, lg):
    ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "1:1"

# Guide
URL = "https://requirementsfirst.com/posts/assumption-vs-risk-vs-constraint/"
lines = [("Assumption log template, with a sorting sheet for risks and constraints", "title"),
("A free template from requirementsfirst.com. It sorts the statements in your project documents into assumptions, risks, constraints and choices, then ranks the assumptions so you know which one to check first.", None),
("", None),
("The sheets", "h"),
("1. Sort: one row per statement, in the words someone used. Record what the document calls it, then answer two questions: can it be confirmed today, and could the project change it? If it is confirmed, say by whom. Columns G to J are formulas.", None),
("2. Assumption log: enter the ID of every statement that sorts as an assumption. Rate the impact if wrong, your confidence and the reach. The score, band, days waiting and action are formulas.", None),
("", None),
("How the sorting works", "h"),
("Only time will tell: it is a risk. Could be confirmed today and nobody has checked: it is an assumption. Confirmed, with a named source, and the project cannot change it: it is a constraint. Confirmed, but the project could change it: it is a choice, and you should ask what changing it would cost.", None),
("A statement marked Confirmed with nobody named in column F sorts as an assumption. That is deliberate. A constraint nobody can source is an assumption.", None),
("", None),
("How the score works", "h"),
("Impact (1 to 4) x uncertainty (Guess 3, Unsure 2, Likely 1, Verified 0) x reach (1 to 3), divided by 36 and multiplied by 100. 60 and above is Load-bearing: check it this week. 30 to 59 is Watch. Below 30 is Low. Verified assumptions score zero. Proved false means the plan has to change: log an issue.", None),
("", None),
("The example", "h"),
("A refund portal for an online retailer. Eleven statements, four of them with the wrong label. The document lists four constraints and only two survive. The one nobody could source, the payment gateway, becomes the second highest assumption in the log.", None),
("", None),
("Using it for your own project", "h"),
("Cream cells are inputs; blue-grey cells are formulas. Delete the example inputs on both sheets and clear the review date in cell O2 of the Assumption log, so days waiting counts to today. Works in Excel, Google Sheets and LibreOffice. No macros.", None),
("", None),
("Read the walkthrough", "h"),
(URL, None)]
guide.column_dimensions["A"].width = 120
for i, (t, k) in enumerate(lines, 1):
    c = guide.cell(row=i, column=1, value=t); c.alignment = Alignment(wrap_text=True, vertical="top")
    c.font = Font(name=F, size=16, bold=True) if k == "title" else Font(name=F, size=12, bold=True, color="1F3A5F") if k == "h" else Font(name=F, size=10)
guide[f"A{len(lines)}"].hyperlink = URL
guide.page_setup.fitToWidth = 1; guide.page_setup.fitToHeight = 0; guide.sheet_properties.pageSetUpPr.fitToPage = True
guide.sheet_view.showGridLines = False

wb.calculation.fullCalcOnLoad = True
OUT = pathlib.Path(__file__).resolve().parents[2] / "public" / "assumption-log-template.xlsx"
wb.save(OUT)
print("wrote", OUT)
