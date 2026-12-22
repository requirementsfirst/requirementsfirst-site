"""Free Excel requirements breakdown: sorts each requirement into business, functional, technical or constraint with two questions, checks every line traces to the right parent, and says what to do next. Built by .github/workflows/build-templates.yml into public/."""
import pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter

N = 150   # requirement rows prepared
F = "Arial"
hdr_font = Font(name=F, bold=True, color="FFFFFF")
hdr_fill = PatternFill("solid", fgColor="1F3A5F")
inp_fill = PatternFill("solid", fgColor="FFF8DC")
calc_fill = PatternFill("solid", fgColor="EEF2F7")
thin = Side(style="thin", color="D0D5DD")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
base = Font(name=F, size=10)
bold = Font(name=F, size=10, bold=True)

wb = Workbook()
guide = wb.active; guide.title = "How to use"
bd = wb.create_sheet("Breakdown")
lists = wb.create_sheet("Lists")

SPONSOR, USERS, ENG = "Business sponsor", "Users or product owner", "Engineering team only"
cols = {
    "A": ("Document calls it", ["Business", "Functional", "Technical", "Constraint"]),
    "B": ("Who must agree to change it", [SPONSOR, USERS, ENG]),
    "C": ("Yes or no", ["Yes", "No"]),
}
for col, (name, vals) in cols.items():
    lists[f"{col}1"] = name; lists[f"{col}1"].font = bold
    for j, v in enumerate(vals, 2):
        lists[f"{col}{j}"] = v; lists[f"{col}{j}"].font = base
lists.sheet_state = "hidden"

# Breakdown: A ID, B Requirement, C Document calls it, D Parent ID, E Who must agree, F Names a technology
#            G What it really is, H Label check, I Parent check, J Children, K Next step
heads = ["ID", "Requirement, as written in the document", "What the document calls it", "Parent ID",
         "Who must agree before it changes?", "Names a technology, product, component or data structure?",
         "What it really is", "Label check", "Parent check", "Lines under it", "Next step"]
widths = [7, 52, 14, 9, 22, 18, 13, 11, 24, 9, 34]
calc_cols = {7, 8, 9, 10, 11}
for i, (c, w) in enumerate(zip(heads, widths), 1):
    cell = bd.cell(row=1, column=i, value=c)
    cell.font = hdr_font; cell.fill = hdr_fill; cell.border = border
    cell.alignment = Alignment(wrap_text=True, vertical="center")
    bd.column_dimensions[get_column_letter(i)].width = w
bd.row_dimensions[1].height = 60
bd.freeze_panes = "C2"
for r in range(2, N + 2):
    for i in range(1, len(heads) + 1):
        cell = bd.cell(row=r, column=i)
        cell.font = base; cell.border = border
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.fill = calc_fill if i in calc_cols else inp_fill

A = f"$A$2:$A${N+1}"; D = f"$D$2:$D${N+1}"; G = f"$G$2:$G${N+1}"
for r in range(2, N + 2):
    bd[f"G{r}"] = (f'=IF(A{r}="","",IF(OR(E{r}="",F{r}=""),"Answer E and F",'
                   f'IF(AND(F{r}="Yes",E{r}<>"{ENG}"),"Constraint",'
                   f'IF(E{r}="{ENG}","Technical",IF(E{r}="{USERS}","Functional","Business")))))')
    bd[f"H{r}"] = f'=IF(OR(A{r}="",C{r}="",LEFT(G{r},6)="Answer"),"",IF(C{r}=G{r},"OK","Relabel"))'
    PL = f'IFERROR(INDEX({G},MATCH(D{r},{A},0)),"")'
    bd[f"I{r}"] = (f'=IF(OR(A{r}="",LEFT(G{r},6)="Answer"),"",'
                   f'IF(OR(G{r}="Business",G{r}="Constraint"),IF(D{r}="","Top level",IF(COUNTIF({A},D{r})=0,"Parent ID not found","OK")),'
                   f'IF(D{r}="","Orphan: no parent",IF(COUNTIF({A},D{r})=0,"Parent ID not found",'
                   f'IF(G{r}="Functional",IF({PL}="Business","OK","Parent should be business"),'
                   f'IF({PL}="Business","Skips the functional level","OK"))))))')
    bd[f"J{r}"] = f'=IF(A{r}="","",COUNTIF({D},A{r}))'
    bd[f"K{r}"] = (f'=IF(OR(A{r}="",LEFT(G{r},6)="Answer"),"",'
                   f'IF(G{r}="Constraint","Name the source, or log it as an assumption",'
                   f'IF(I{r}="Orphan: no parent","Find the business requirement it serves",'
                   f'IF(I{r}="Parent ID not found","Fix the parent ID",'
                   f'IF(I{r}="Skips the functional level","Write what the user sees first",'
                   f'IF(I{r}="Parent should be business","Re-parent it under a business requirement",'
                   f'IF(H{r}="Relabel","Move it to the right section",'
                   f'IF(AND(G{r}="Business",J{r}=0),"Break it down into functional lines",'
                   f'IF(AND(G{r}="Functional",J{r}=0),"Ready for engineering to design","None")))))))))')

# Example: refund portal for an online retailer. Synthetic.
rows = [
    ("B-1", "Cut the cost of handling a refund from Rs 180 to under Rs 60 within six months of launch", "Business", None, SPONSOR, "No"),
    ("B-2", "Customers receive their money within 3 working days of a refund being approved", "Business", None, SPONSOR, "No"),
    ("B-3", "The portal must run on the existing Salesforce Service Cloud licence", "Business", None, SPONSOR, "Yes"),
    ("F-1", "Customer can request a refund for any order delivered in the last 30 days", "Functional", "B-1", USERS, "No"),
    ("F-2", "Refunds under Rs 5,000 are approved without a person reviewing them", "Functional", "B-1", USERS, "No"),
    ("F-3", "Customer sees the refund status on the order page", "Functional", "B-2", USERS, "No"),
    ("F-4", "The refund page loads in under 2 seconds on a 4G connection", "Technical", "B-1", USERS, "No"),
    ("F-5", "Customer can cancel a refund request before it is approved", "Functional", None, USERS, "No"),
    ("T-1", "Refund requests are stored in a new refunds table in the orders database", "Technical", "F-1", ENG, "Yes"),
    ("T-2", "Approval rules run as a separate service behind a REST API", "Technical", "F-2", ENG, "Yes"),
    ("T-3", "Build the refund form in React", "Functional", "F-1", ENG, "Yes"),
    ("T-4", "A nightly job matches approved refunds against the gateway settlement file", "Technical", "B-2", ENG, "Yes"),
]
for i, row in enumerate(rows, 2):
    for j, v in enumerate(row, 1):
        if v is not None:
            bd.cell(row=i, column=j, value=v)


def dv(formula, rng):
    d = DataValidation(type="list", formula1=formula, allow_blank=True)
    bd.add_data_validation(d); d.add(rng)
dv("=Lists!$A$2:$A$5", f"C2:C{N+1}")
dv("=Lists!$B$2:$B$4", f"E2:E{N+1}")
dv("=Lists!$C$2:$C$3", f"F2:F{N+1}")

red = PatternFill("solid", fgColor="F8D7DA"); amber = PatternFill("solid", fgColor="FFF3CD")
green = PatternFill("solid", fgColor="D4EDDA"); grey = PatternFill("solid", fgColor="E2E3E5")
def cf(rng, anchor, mapping):
    for text, fill in mapping:
        bd.conditional_formatting.add(rng, FormulaRule(formula=[f'{anchor}="{text}"'], fill=fill, font=Font(name=F, bold=True)))
cf(f"G2:G{N+1}", "$G2", [("Constraint", amber), ("Answer E and F", amber)])
cf(f"H2:H{N+1}", "$H2", [("Relabel", red), ("OK", green)])
cf(f"I2:I{N+1}", "$I2", [("Orphan: no parent", red), ("Parent ID not found", red), ("Skips the functional level", red),
                         ("Parent should be business", red), ("OK", green), ("Top level", grey)])

# Summary block
for k, h in enumerate(["Type", "As labelled", "After the two questions"], 13):
    c = bd.cell(row=1, column=k, value=h); c.font = hdr_font; c.fill = hdr_fill; c.border = border
    c.alignment = Alignment(wrap_text=True, vertical="center")
for n, t in enumerate(["Business", "Functional", "Technical", "Constraint"], 2):
    bd[f"M{n}"] = t
    bd[f"N{n}"] = f"=COUNTIF($C$2:$C${N+1},M{n})"
    bd[f"O{n}"] = f"=COUNTIF($G$2:$G${N+1},M{n})"
extra = [("Labels to fix", f'=COUNTIF($H$2:$H${N+1},"Relabel")'),
         ("Orphans", f'=COUNTIF($I$2:$I${N+1},"Orphan: no parent")'),
         ("Skipped levels", f'=COUNTIF($I$2:$I${N+1},"Skips the functional level")'),
         ("Business lines not broken down", f'=COUNTIFS($G$2:$G${N+1},"Business",$J$2:$J${N+1},0)')]
for n, (label, f) in enumerate(extra, 6):
    bd[f"M{n}"] = label; bd[f"O{n}"] = f
for r in range(2, 10):
    for c in "MNO":
        cell = bd[f"{c}{r}"]
        cell.border = border; cell.font = bold if r >= 6 else base
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        if c != "M":
            cell.fill = calc_fill
bd.column_dimensions["L"].width = 3; bd.column_dimensions["M"].width = 20
bd.column_dimensions["N"].width = 11; bd.column_dimensions["O"].width = 13

bd.page_setup.orientation = "landscape"; bd.page_setup.fitToWidth = 1; bd.page_setup.fitToHeight = 0
bd.sheet_properties.pageSetUpPr.fitToPage = True
bd.print_title_rows = "1:1"

URL = "https://requirementsfirst.com/posts/business-requirements-vs-technical-requirements/"
lines = [("Requirements breakdown: business, functional and technical", "title"),
("A free template from requirementsfirst.com. It sorts every line of a requirements document into business, functional, technical or constraint, checks that each line hangs from the right parent, and tells you what to do with the ones that do not.", None),
("", None),
("The sheet", "h"),
("Breakdown: one row per requirement, in the words the document uses. Record what the document calls it and its parent ID, then answer two questions: who must agree before it changes, and does it name a technology, product, component or data structure? Columns G to K are formulas. The summary on the right counts the labels before and after.", None),
("", None),
("How the sorting works", "h"),
("If only the engineering team needs to agree to a change, it is technical. If users or the product owner would notice and need to agree, it is functional, and that includes performance targets users can feel. If the business sponsor must agree, it is business. If it names a technology and someone outside engineering insists on it, it is a constraint, and a constraint needs a named source.", None),
("", None),
("How the parent check works", "h"),
("Business lines and constraints sit at the top. A functional line must hang from a business line. A technical line must hang from a functional line (or another technical line). A technical line directly under a business line skips the level where someone writes down what the user will see, so it is flagged. A line with no parent is an orphan: either it serves a business requirement nobody wrote down, or it should not be built.", None),
("", None),
("The example", "h"),
("A refund portal for an online retailer. Twelve lines, three with the wrong label, one orphan and one technical line that skips the functional level. The page speed target was filed as technical; it is functional, because customers feel it. 'Build it in React' was filed as functional; nobody outside engineering needs to agree to it. 'Must run on Salesforce' was filed as business; it is a constraint until someone names the contract or policy behind it.", None),
("", None),
("Using it for your own project", "h"),
("Cream cells are inputs; blue-grey cells are formulas. Delete the example inputs in columns A to F and paste in your own lines. Works in Excel, Google Sheets and LibreOffice. No macros.", None),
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
OUT = pathlib.Path(__file__).resolve().parents[2] / "public" / "business-functional-technical-requirements-breakdown.xlsx"
wb.save(OUT)
print("wrote", OUT)
