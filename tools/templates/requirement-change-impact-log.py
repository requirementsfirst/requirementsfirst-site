"""Free Excel change impact log: requirements with stable IDs and parent IDs, a change log, and the artefacts each change touches. Built by .github/workflows/build-templates.yml into public/."""
import datetime
import pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter

NR = 100   # requirement rows prepared
NC = 100   # change rows prepared
NA = 300   # artefact rows prepared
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
cl = wb.create_sheet("Change Log")
ar = wb.create_sheet("Artefacts")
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


# Lists
list_data = [
    ("Decision", ["Pending", "Approved", "Rejected"]),
    ("Artefact type", ["Jira story", "Screen or text", "Email or letter", "Batch job or interface",
                       "Report", "Test case", "Document", "Other"]),
    ("Update", ["Not started", "Updated", "No change needed"]),
]
for i, (name, vals) in enumerate(list_data, 1):
    lists.cell(row=1, column=i, value=name).font = Font(name=F, bold=True)
    for j, v in enumerate(vals, 2):
        lists.cell(row=j, column=i, value=v).font = base
lists.sheet_state = "hidden"

# Requirements: A ID, B Parent, C Requirement, D Signed off by, E Sign-off date | F Level, G Approved changes, H Version, I Artefacts traced
header(rq, ["Req ID", "Parent ID (blank for a business requirement)", "Requirement", "Signed off by", "Sign-off date",
            "Level", "Approved changes", "Current version", "Artefacts traced to it directly"],
       [9, 14, 60, 22, 12, 13, 10, 10, 11], {6, 7, 8, 9}, NR)
# Change Log: A CR, B Date, C Req, D What changes, E Requested by, F Why, G Decision, H Decided by |
#             I Level, J Child reqs, K Artefacts affected, L Re-tests, M Not yet updated, N Status
header(cl, ["CR ID", "Date raised", "Req ID changed", "What changes (from, to)", "Requested by", "Why",
            "Decision", "Decided by", "Level of changed req", "Child requirements under it",
            "Artefacts affected", "Re-tests needed", "Artefacts not yet updated", "Status"],
       [8, 11, 10, 42, 18, 32, 11, 18, 12, 11, 10, 10, 11, 17], {9, 10, 11, 12, 13, 14}, NC)
# Artefacts: A ID, B Type, C Name, D Traces to, E Owner, F Update | G Parent, H Latest change, I Decision, J Action
header(ar, ["Artefact ID", "Type", "Artefact (story, screen, job, report, test...)", "Traces to Req ID", "Owner",
            "Update for latest change", "Parent of that req", "Latest change hitting it", "Decision on that change",
            "Action"],
       [10, 18, 46, 10, 16, 15, 10, 11, 11, 17], {7, 8, 9, 10}, NA)

R = f"Requirements!$A$2:$A${NR+1}"; RP = f"Requirements!$B$2:$B${NR+1}"
CA = f"'Change Log'!$A$2:$A${NC+1}"; CC = f"'Change Log'!$C$2:$C${NC+1}"; CG = f"'Change Log'!$G$2:$G${NC+1}"
AD = f"Artefacts!$D$2:$D${NA+1}"; AB = f"Artefacts!$B$2:$B${NA+1}"; AF = f"Artefacts!$F$2:$F${NA+1}"
AH = f"Artefacts!$H$2:$H${NA+1}"

for r in range(2, NR + 2):
    rq[f"F{r}"] = (f'=IF(A{r}="","",IF(B{r}="","Business",'
                   f'IF(ISNA(MATCH(B{r},$A$2:$A${NR+1},0)),"Parent missing","Functional")))')
    rq[f"G{r}"] = f'=IF(A{r}="","",COUNTIFS({CC},A{r},{CG},"Approved"))'
    rq[f"H{r}"] = f'=IF(A{r}="","","v"&(1+G{r}))'
    rq[f"I{r}"] = f'=IF(A{r}="","",COUNTIF({AD},A{r}))'

for r in range(2, NC + 2):
    cl[f"I{r}"] = f'=IF(A{r}="","",IFERROR(INDEX(Requirements!$F$2:$F${NR+1},MATCH(C{r},{R},0)),"Unknown ID"))'
    cl[f"J{r}"] = f'=IF(A{r}="","",COUNTIF({RP},C{r}))'
    cl[f"K{r}"] = f'=IF(A{r}="","",COUNTIF({AH},A{r}))'
    cl[f"L{r}"] = f'=IF(A{r}="","",COUNTIFS({AH},A{r},{AB},"Test case"))'
    cl[f"M{r}"] = (f'=IF(A{r}="","",IF(G{r}="Rejected",0,K{r}-COUNTIFS({AH},A{r},{AF},"Updated")'
                   f'-COUNTIFS({AH},A{r},{AF},"No change needed")))')
    cl[f"N{r}"] = (f'=IF(A{r}="","",IF(G{r}="Rejected","Closed: rejected",IF(G{r}<>"Approved","Awaiting decision",'
                   f'IF(M{r}>0,"Impact open","Closed"))))')

# Latest change on a requirement: LOOKUP(2,1/(range=value),result) returns the last match, no array entry needed
def latest(ref):
    return f'LOOKUP(2,1/({CC}={ref}),{CA})'

for r in range(2, NA + 2):
    ar[f"G{r}"] = f'=IF(D{r}="","",IFERROR(INDEX({RP},MATCH(D{r},{R},0))&"",""))'
    ar[f"H{r}"] = (f'=IF(D{r}="","",IFERROR({latest(f"D{r}")},'
                   f'IF(G{r}="","",IFERROR({latest(f"G{r}")},""))))')
    ar[f"I{r}"] = f'=IF(H{r}="","",INDEX({CG},MATCH(H{r},{CA},0))&"")'
    ar[f"J{r}"] = (f'=IF(H{r}="","",IF(I{r}="Rejected","None",IF(I{r}<>"Approved","Wait for decision",'
                   f'IF(OR(F{r}="Updated",F{r}="No change needed"),"Done",IF(B{r}="Test case","Re-test","Update")))))')

# Example: refund portal, an online retailer. Amounts in rupees.
reqs = [
    ("BR-1", None, "Customers can get a refund without contacting support", "Head of Customer Service", "2026-08-28"),
    ("BR-2", None, "Approved refunds reach the customer within one business day", "Finance Director", "2026-08-28"),
    ("BR-3", None, "Finance can audit every refund", "Finance Director", "2026-08-28"),
    ("BR-4", None, "Customers know where their refund stands without asking", "Head of Customer Service", "2026-08-28"),
    ("FR-1", "BR-1", "Customer can start a refund from order history", "Head of Customer Service", "2026-09-04"),
    ("FR-2", "BR-1", "Refund option is hidden on orders older than 30 days", "Head of Customer Service", "2026-09-04"),
    ("FR-3", "BR-1", "Customer picks a refund reason from a fixed list", "Head of Customer Service", "2026-09-04"),
    ("FR-4", "BR-2", "Refunds up to Rs 5,000 with no fraud flag are approved automatically", "Finance Director", "2026-09-04"),
    ("FR-5", "BR-2", "Refunds above Rs 5,000 go to the finance approval queue", "Finance Director", "2026-09-04"),
    ("FR-6", "BR-2", "Refunds approved before the 17:00 daily cutoff are paid out the same business day", "Finance Director", "2026-09-04"),
    ("FR-7", "BR-3", "Every change to refund data writes an audit log entry", "Finance Director", "2026-09-04"),
    ("FR-8", "BR-4", "Customer sees the current refund status on the order page", "Head of Customer Service", "2026-09-04"),
    ("FR-9", "BR-4", "Customer gets an email at each refund status change", "Head of Customer Service", "2026-09-04"),
]
changes = [
    ("CR-1", "2026-09-14", "FR-3", "Reason list grows from seven to eight: add 'Arrived late'", "Customer service lead",
     "Late deliveries were being logged as 'Other'", "Approved", "Head of Customer Service"),
    ("CR-2", "2026-10-05", "FR-6", "Daily cutoff moves from 17:00 to 15:00", "Treasury",
     "The bank moved its payout file deadline to 15:30", "Approved", "Finance Director"),
    ("CR-3", "2026-10-12", "FR-4", "Auto-approval limit rises from Rs 5,000 to Rs 10,000", "Operations manager",
     "Finance queue backlog", "Rejected", "Finance Director"),
    ("CR-4", "2026-10-20", "BR-4", "Customers can also get refund status by SMS", "Head of Customer Service",
     "Customers who never open email still call support", "Pending", None),
]
arts = [
    ("A-1", "Jira story", "RP-101 Start refund from order history", "FR-1", "Dev lead", None),
    ("A-2", "Screen or text", "Refund reason dropdown", "FR-3", "UX designer", "Updated"),
    ("A-3", "Report", "Weekly refund reasons report", "FR-3", "Finance analyst", "Updated"),
    ("A-4", "Test case", "TC-3 Reason is mandatory and from the list", "FR-3", "QA lead", "Updated"),
    ("A-5", "Jira story", "RP-114 Same-day payout rule", "FR-6", "Dev lead", "Updated"),
    ("A-6", "Screen or text", "Order page line: 'Approved before 5 pm, paid today'", "FR-6", "UX designer", "Updated"),
    ("A-7", "Email or letter", "Refund approved email: payout timing sentence", "FR-6", "CRM owner", "Not started"),
    ("A-8", "Batch job or interface", "PAYOUT-BATCH, scheduled 17:30 daily, builds the bank file", "FR-6", "Integration lead", "Not started"),
    ("A-9", "Report", "Same-day payout rate on the finance dashboard", "FR-6", "Finance analyst", "Not started"),
    ("A-10", "Test case", "TC-9 Refund approved at 16:59 is paid the same day", "FR-6", "QA lead", "Not started"),
    ("A-11", "Test case", "TC-10 Two hundred payouts in one hour", "FR-6", "QA lead", "No change needed"),
    ("A-12", "Test case", "TC-5 Rs 5,000 auto-approved, Rs 5,001 queued", "FR-4", "QA lead", None),
    ("A-13", "Jira story", "RP-120 Refund status on the order page", "FR-8", "Dev lead", None),
    ("A-14", "Email or letter", "Refund status change emails", "FR-9", "CRM owner", None),
    ("A-15", "Test case", "TC-12 Email within five minutes of a status change", "FR-9", "QA lead", None),
    ("A-16", "Report", "Refund audit export for year end", "FR-7", "Finance analyst", None),
]
def val(v):
    if isinstance(v, str) and len(v) == 10 and v[4] == "-" and v[7] == "-":
        return datetime.date.fromisoformat(v)
    return v


for i, row in enumerate(reqs, 2):
    for j, v in enumerate(row, 1):
        rq.cell(row=i, column=j, value=val(v))
for i, row in enumerate(changes, 2):
    for j, v in enumerate(row, 1):
        cl.cell(row=i, column=j, value=val(v))
for i, row in enumerate(arts, 2):
    for j, v in enumerate(row, 1):
        ar.cell(row=i, column=j, value=v)

# Validation
def dv(ws, formula, rng):
    d = DataValidation(type="list", formula1=formula, allow_blank=True)
    ws.add_data_validation(d); d.add(rng)
dv(cl, "=Lists!$A$2:$A$4", f"G2:G{NC+1}")
dv(cl, f"=Requirements!$A$2:$A${NR+1}", f"C2:C{NC+1}")
dv(ar, "=Lists!$B$2:$B$9", f"B2:B{NA+1}")
dv(ar, f"=Requirements!$A$2:$A${NR+1}", f"D2:D{NA+1}")
dv(ar, "=Lists!$C$2:$C$4", f"F2:F{NA+1}")
dv(rq, f"=Requirements!$A$2:$A${NR+1}", f"B2:B{NR+1}")

# Colours
red = PatternFill("solid", fgColor="F8D7DA"); amber = PatternFill("solid", fgColor="FFF3CD")
green = PatternFill("solid", fgColor="D4EDDA"); grey = PatternFill("solid", fgColor="E2E3E5")
def cf(ws, rng, anchor, mapping):
    for text, fill in mapping:
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{anchor}="{text}"'], fill=fill, font=Font(name=F, bold=True)))
cf(cl, f"N2:N{NC+1}", "$N2", [("Impact open", red), ("Awaiting decision", amber), ("Closed", green), ("Closed: rejected", grey)])
cf(ar, f"J2:J{NA+1}", "$J2", [("Update", red), ("Re-test", red), ("Wait for decision", amber), ("Done", green), ("None", grey)])
cf(rq, f"F2:F{NR+1}", "$F2", [("Parent missing", red)])
for c in ("E",):
    for r in range(2, NR + 2):
        rq[f"{c}{r}"].number_format = "yyyy-mm-dd"
for r in range(2, NC + 2):
    cl[f"B{r}"].number_format = "yyyy-mm-dd"

# Summary block on Change Log, to the right
cl["P1"] = "Summary"; cl["P1"].font = Font(name=F, size=12, bold=True, color="1F3A5F")
for k, h in enumerate(["Status", "Changes"], 16):
    c = cl.cell(row=2, column=k, value=h); c.font = hdr_font; c.fill = hdr_fill; c.border = border
for n, v in enumerate(["Impact open", "Awaiting decision", "Closed", "Closed: rejected"]):
    r = 3 + n
    a = cl.cell(row=r, column=16, value=v); a.font = base; a.border = border
    b = cl.cell(row=r, column=17, value=f'=COUNTIF($N$2:$N${NC+1},P{r})'); b.font = base; b.border = border; b.fill = calc_fill
a = cl.cell(row=7, column=16, value="Artefacts still to update"); a.font = Font(name=F, size=10, bold=True); a.border = border
b = cl.cell(row=7, column=17, value=f'=COUNTIF({f"Artefacts!$J$2:$J${NA+1}"},"Update")+COUNTIF({f"Artefacts!$J$2:$J${NA+1}"},"Re-test")')
b.font = Font(name=F, size=10, bold=True); b.border = border; b.fill = calc_fill
cl.column_dimensions["O"].width = 3; cl.column_dimensions["P"].width = 24; cl.column_dimensions["Q"].width = 10

# Guide
URL = "https://requirementsfirst.com/posts/requirements-change-after-sign-off/"
lines = [("Requirement change impact log", "title"),
("A free tracker from requirementsfirst.com. When a signed-off requirement changes, this file lists everything the change touches: child requirements, stories, screens, emails, batch jobs, reports and tests. It works because every requirement keeps a stable ID and every artefact names the requirement it traces to.", None),
("", None),
("The sheets", "h"),
("1. Requirements: one row per requirement. A business requirement has no parent ID. A functional requirement names its business requirement as its parent. Never renumber an ID, even when the wording changes. Columns F to I are formulas: level, approved changes, current version and artefacts traced.", None),
("2. Change Log: one row per change request, naming the requirement it changes. Record the decision and who made it. Columns I to N are formulas: how many child requirements sit under it, how many artefacts it touches, how many tests need re-running, how many artefacts are not yet updated, and the status.", None),
("3. Artefacts: everything built or written from the requirements, one row each, with the requirement it traces to. Columns G to J are formulas: the latest change that hits the artefact (a change to its own requirement or to that requirement's parent), the decision on it, and what to do.", None),
("", None),
("How the status works", "h"),
("Awaiting decision: nobody has approved or rejected the change yet. Its artefacts show 'Wait for decision'. Impact open: approved, and at least one affected artefact is not yet updated or re-tested. Closed: approved and every affected artefact is Updated or marked No change needed. Closed: rejected: nothing to do.", None),
("An artefact shows the most recent change that hits it. If a requirement changes twice, finish the first change before you log the second, or the first one will show zero artefacts.", None),
("", None),
("The example", "h"),
("A refund portal for an online retailer. CR-2 moves the daily payout cutoff from 17:00 to 15:00 after sign-off. Seven artefacts trace to FR-6; three are handled and four are open, including the PAYOUT-BATCH job still scheduled for 17:30. That is the job that breaks in UAT when nobody looks. CR-1 is closed, CR-3 was rejected, and CR-4 is a business-level change waiting for a decision, so the artefacts under both of its functional requirements are on hold.", None),
("", None),
("Using it for your own project", "h"),
("Cream cells are inputs; blue-grey cells are formulas. Delete the example rows in the cream columns and enter your own requirements first, then artefacts, then changes. Works in Excel, Google Sheets and LibreOffice. No macros.", None),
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
OUT = pathlib.Path(__file__).resolve().parents[2] / "public" / "requirement-change-impact-log.xlsx"
wb.save(OUT)
print("wrote", OUT)
