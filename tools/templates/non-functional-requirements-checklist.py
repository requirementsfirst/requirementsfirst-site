"""Free Excel checklist for functional and non-functional requirements: one register for both types, a testability check on every NFR, and a category sheet that shows which quality questions were never asked. Built by .github/workflows/build-templates.yml into public/."""
import pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter

NR = 150   # requirement rows prepared
F = "Arial"
hdr_font = Font(name=F, bold=True, color="FFFFFF")
hdr_fill = PatternFill("solid", fgColor="1F3A5F")
inp_fill = PatternFill("solid", fgColor="FFF8DC")
calc_fill = PatternFill("solid", fgColor="EEF2F7")
thin = Side(style="thin", color="D0D5DD")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
base = Font(name=F, size=10)

wb = Workbook()
guide = wb.active; guide.title = "How to use"
rq = wb.create_sheet("Requirements")
ct = wb.create_sheet("Categories")
lists = wb.create_sheet("Lists")


def header(ws, cols, widths, calc_cols, nrows):
    """calc_cols: set of 1-based column numbers that hold formulas."""
    for i, (c, w) in enumerate(zip(cols, widths), 1):
        cell = ws.cell(row=1, column=i, value=c)
        cell.font = hdr_font; cell.fill = hdr_fill; cell.border = border
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[1].height = 34
    ws.freeze_panes = "B2"
    for r in range(2, nrows + 2):
        for i in range(1, len(cols) + 1):
            cell = ws.cell(row=r, column=i)
            cell.font = base; cell.border = border
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.fill = calc_fill if i in calc_cols else inp_fill


# Categories of non-functional requirement, each with the question that surfaces it.
# (category, question, decision, decided by / note)
cats = [
    ("Performance", "How fast must it respond, and with how many people using it at once?", "Needed", "Head of Customer Service"),
    ("Capacity and volume", "What is the busiest hour, the busiest day and month-end, in numbers?", "Needed", "Finance Director"),
    ("Availability", "When must it be up, and what does one hour down cost?", "Needed", "Head of Customer Service"),
    ("Security and access", "Who can see or change what, and how do they prove who they are?", "Needed", "Security lead"),
    ("Privacy and data retention", "What personal data do we keep, for how long, and who deletes it?", "Needed", "Finance Director"),
    ("Audit and logging", "What will we have to prove later, and to whom?", "Not needed", "Finance Director: covered by FR-7, a functional requirement"),
    ("Accessibility", "Can someone using a screen reader or keyboard only complete every task?", "Needed", "Head of Customer Service"),
    ("Usability", "What should a first-time user manage without help, and how will we know?", "Needed", "Head of Customer Service"),
    ("Compatibility", "Which browsers, devices and app versions must it work on?", "Not needed", "Platform lead: inherits the main site's supported list"),
    ("Recoverability", "If data is lost, how much can we lose and how fast must we be back?", None, None),
    ("Compliance", "Which laws, regulators or audit rules apply to this data and these payments?", None, None),
    ("Supportability and monitoring", "How will support know it is broken before customers tell them?", "Needed", "Platform lead"),
]
NCAT = len(cats)

# Lists
list_data = [
    ("Type", ["Functional", "Non-functional"]),
    ("Decision", ["Needed", "Not needed"]),
]
for i, (name, vals) in enumerate(list_data, 1):
    lists.cell(row=1, column=i, value=name).font = Font(name=F, bold=True)
    for j, v in enumerate(vals, 2):
        lists.cell(row=j, column=i, value=v).font = base
lists.sheet_state = "hidden"

# Requirements: A ID, B Type, C Category, D Requirement, E Constrains, F Measure, G Target, H Test method, I Owner |
#               J Specific NFRs on it, K Check
header(rq, ["Req ID", "Type", "Category (non-functional only)", "Requirement",
            "Constrains which FRs (IDs separated by commas, or All)", "Measure", "Target (a number)",
            "How it will be tested", "Owner", "NFRs naming this FR", "Check"],
       [9, 15, 22, 46, 18, 26, 24, 24, 16, 11, 22], {10, 11}, NR)

# Categories: A Category, B Question, C Decision, D Decided by / note | E NFRs logged, F Testable, G Status
header(ct, ["Category", "Question to ask the stakeholder", "Decision", "Decided by / note",
            "NFRs logged", "Testable NFRs", "Status"],
       [26, 52, 12, 34, 10, 10, 22], {5, 6, 7}, NCAT)
ct.freeze_panes = "A2"

RB = f"$B$2:$B${NR+1}"; RE = f"$E$2:$E${NR+1}"
DIGITS = '{"0","1","2","3","4","5","6","7","8","9"}'
for r in range(2, NR + 2):
    # Specific NFRs that list this FR in their Constrains column. Commas are added round both sides so FR-1 does not match FR-10.
    rq[f"J{r}"] = (f'=IF(OR(A{r}="",B{r}<>"Functional"),"",SUMPRODUCT(--({RB}="Non-functional"),'
                   f'--ISNUMBER(SEARCH(","&A{r}&",",","&SUBSTITUTE({RE}," ","")&","))))')
    rq[f"K{r}"] = (f'=IF(A{r}="","",IF(B{r}="Functional",IF(J{r}>0,"OK","No specific NFR"),'
                   f'IF(B{r}<>"Non-functional","Pick a type",'
                   f'IF(C{r}="","No category",'
                   f'IF(OR(F{r}="",G{r}=""),"Vague: no measure",'
                   f'IF(SUMPRODUCT(--ISNUMBER(SEARCH({DIGITS},G{r})))=0,"Vague: no number",'
                   f'IF(E{r}="","Orphan: constrains nothing",'
                   f'IF(H{r}="","No test method","Testable"))))))))')

QB = f"Requirements!$B$2:$B${NR+1}"; QC = f"Requirements!$C$2:$C${NR+1}"; QK = f"Requirements!$K$2:$K${NR+1}"
for i, row in enumerate(cats, 2):
    for j, v in enumerate(row, 1):
        ct.cell(row=i, column=j, value=v)
    ct[f"E{i}"] = f'=IF(A{i}="","",COUNTIFS({QB},"Non-functional",{QC},A{i}))'
    ct[f"F{i}"] = f'=IF(A{i}="","",COUNTIFS({QB},"Non-functional",{QC},A{i},{QK},"Testable"))'
    ct[f"G{i}"] = (f'=IF(A{i}="","",IF(E{i}>0,IF(F{i}=E{i},"Covered","Not testable yet"),'
                   f'IF(C{i}="Not needed","Not needed (decided)",IF(C{i}="Needed","Needed: none written","Not asked"))))')

# Example: refund portal for an online retailer. Synthetic.
reqs = [
    ("FR-1", "Functional", None, "Customer can start a refund from order history"),
    ("FR-4", "Functional", None, "Refunds up to Rs 5,000 with no fraud flag are approved automatically"),
    ("FR-5", "Functional", None, "Refunds above Rs 5,000 go to the finance approval queue, where an agent approves or rejects them"),
    ("FR-6", "Functional", None, "Refunds approved before the 15:00 daily cutoff are paid out the same business day"),
    ("FR-7", "Functional", None, "Every change to refund data writes an audit log entry with user and time"),
    ("FR-8", "Functional", None, "Customer sees the current refund status on the order page"),
    ("FR-9", "Functional", None, "Customer gets an email at each refund status change"),
    ("NFR-1", "Non-functional", "Performance", "The finance approval queue opens quickly for agents", "FR-5",
     "Page load time, 95th percentile", "Under 2 seconds with 150 agents logged in", "Load test in staging", "Dev lead"),
    ("NFR-2", "Non-functional", "Capacity and volume", "The payout batch copes with month-end volume", "FR-6",
     "Approved refunds processed per batch run", "5,000 in under 20 minutes", "Volume test with last March's data", "Integration lead"),
    ("NFR-3", "Non-functional", "Availability", "The portal is available when customers shop", "All",
     "Monthly uptime, 07:00 to 23:00 IST", "99.5%", "Monthly monitoring report", "Platform lead"),
    ("NFR-4", "Non-functional", "Security and access", "The portal must be secure", "All",
     None, None, None, "Security lead"),
    ("NFR-5", "Non-functional", "Privacy and data retention", "Refund and audit records are kept, then deleted", "FR-7, FR-9",
     "Retention period from refund date", "8 years, then deleted within 30 days", None, "Finance Director"),
    ("NFR-6", "Non-functional", "Accessibility", "Refund status can be read with a screen reader", "FR-8",
     "WCAG conformance level", "WCAG 2.1 AA", "Accessibility audit before UAT", "UX designer"),
    ("NFR-7", "Non-functional", "Usability", "Status emails are easy to understand", "FR-9",
     "Customer replies asking what the email means", "Low", "Review after launch", "CRM owner"),
    ("NFR-8", "Non-functional", "Performance", "Status emails go out promptly", "FR-9",
     "Time from status change to email sent", "Within 5 minutes for 99% of changes", "Integration test with timestamps", "CRM owner"),
]
for i, row in enumerate(reqs, 2):
    for j, v in enumerate(row, 1):
        rq.cell(row=i, column=j, value=v)

# Validation
def dv(ws, formula, rng):
    d = DataValidation(type="list", formula1=formula, allow_blank=True)
    ws.add_data_validation(d); d.add(rng)
dv(rq, "=Lists!$A$2:$A$3", f"B2:B{NR+1}")
dv(rq, f"=Categories!$A$2:$A${NCAT+1}", f"C2:C{NR+1}")
dv(ct, "=Lists!$B$2:$B$3", f"C2:C{NCAT+1}")

# Colours
red = PatternFill("solid", fgColor="F8D7DA"); amber = PatternFill("solid", fgColor="FFF3CD")
green = PatternFill("solid", fgColor="D4EDDA"); grey = PatternFill("solid", fgColor="E2E3E5")
def cf(ws, rng, anchor, mapping):
    for text, fill in mapping:
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{anchor}="{text}"'], fill=fill, font=Font(name=F, bold=True)))
cf(rq, f"K2:K{NR+1}", "$K2", [("Testable", green), ("OK", green), ("Vague: no measure", red), ("Vague: no number", red),
                               ("Orphan: constrains nothing", red), ("No test method", amber), ("No category", amber),
                               ("Pick a type", amber), ("No specific NFR", amber)])
cf(ct, f"G2:G{NCAT+1}", "$G2", [("Covered", green), ("Not testable yet", amber), ("Needed: none written", red),
                                 ("Not asked", red), ("Not needed (decided)", grey)])

# Summary block on Categories, to the right
ct["I1"] = "Summary"; ct["I1"].font = Font(name=F, size=12, bold=True, color="1F3A5F")
for k, h in enumerate(["Category status", "Count"], 9):
    c = ct.cell(row=2, column=k, value=h); c.font = hdr_font; c.fill = hdr_fill; c.border = border
for n, v in enumerate(["Covered", "Not testable yet", "Needed: none written", "Not asked", "Not needed (decided)"]):
    r = 3 + n
    a = ct.cell(row=r, column=9, value=v); a.font = base; a.border = border
    b = ct.cell(row=r, column=10, value=f'=COUNTIF($G$2:$G${NCAT+1},I{r})'); b.font = base; b.border = border; b.fill = calc_fill
summary2 = [("Non-functional requirements", f'=COUNTIF({QB},"Non-functional")'),
            ("Of which testable", f'=COUNTIF({QK},"Testable")'),
            ("Functional requirements with no specific NFR", f'=COUNTIF({QK},"No specific NFR")')]
for n, (label, f) in enumerate(summary2):
    r = 9 + n
    a = ct.cell(row=r, column=9, value=label); a.font = Font(name=F, size=10, bold=True); a.border = border
    a.alignment = Alignment(wrap_text=True)
    b = ct.cell(row=r, column=10, value=f); b.font = Font(name=F, size=10, bold=True); b.border = border; b.fill = calc_fill
ct.column_dimensions["H"].width = 3; ct.column_dimensions["I"].width = 30; ct.column_dimensions["J"].width = 9

# Guide
URL = "https://requirementsfirst.com/posts/functional-vs-non-functional-requirements/"
lines = [("Functional and non-functional requirements checklist", "title"),
("A free checklist from requirementsfirst.com. It keeps functional and non-functional requirements in one register, checks that every non-functional requirement has a measure, a number, the functional requirements it constrains and a test, and shows which quality questions nobody has asked yet.", None),
("", None),
("The sheets", "h"),
("1. Requirements: one row per requirement. Functional requirements say what the system does. Non-functional requirements say how well, how much, for how long or for whom, and name the functional requirements they constrain (IDs separated by commas, or All for a system-wide rule). Columns J and K are formulas.", None),
("2. Categories: twelve kinds of non-functional requirement, each with the question that surfaces it. Record a decision for each one: Needed, or Not needed and who decided. Columns E to G are formulas.", None),
("", None),
("What the checks mean", "h"),
("Testable: the NFR has a category, a measure, a target containing a number, at least one functional requirement it constrains, and a test method. Vague: no measure, or a target with no number in it, such as 'fast' or 'low'. Orphan: it constrains nothing. No test method: someone has to say how it will be proved. On a functional requirement, No specific NFR is a prompt, not an error: ask whether this function needs its own speed, volume or access rule beyond the system-wide ones.", None),
("Category status: Covered means every NFR in the category is testable. Not testable yet means at least one is vague. Needed: none written means someone said it matters and nobody wrote it down. Not asked means nobody has made a decision either way. Not asked is the most expensive status in the file: it is where production incidents come from.", None),
("", None),
("The example", "h"),
("A refund portal for an online retailer. Seven functional requirements and eight non-functional ones. Five NFRs are testable. 'The portal must be secure' has no measure, the retention rule has no test, and 'easy to understand' has no number. Recoverability and compliance were never asked about, and supportability was agreed and never written.", None),
("", None),
("Using it for your own project", "h"),
("Cream cells are inputs; blue-grey cells are formulas. Delete the example rows and enter your functional requirements first, then walk the Categories sheet with your stakeholders and write one NFR per answer. Works in Excel, Google Sheets and LibreOffice. No macros.", None),
("", None),
("Read the walkthrough", "h"),
(URL, None)]
guide.column_dimensions["A"].width = 120
for i, (t, k) in enumerate(lines, 1):
    c = guide.cell(row=i, column=1, value=t); c.alignment = Alignment(wrap_text=True, vertical="top")
    c.font = Font(name=F, size=16, bold=True) if k == "title" else Font(name=F, size=12, bold=True, color="1F3A5F") if k == "h" else Font(name=F, size=10)
guide[f"A{len(lines)}"].hyperlink = URL
guide.sheet_view.showGridLines = False

wb.calculation.fullCalcOnLoad = True
OUT = pathlib.Path(__file__).resolve().parents[2] / "public" / "non-functional-requirements-checklist.xlsx"
wb.save(OUT)
print("wrote", OUT)
