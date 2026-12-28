"""Free Word prompt pack for business analysts: eight prompts that make ChatGPT, Claude or Copilot question your
requirements instead of inventing them, each with what to paste and what to check. Built by
.github/workflows/build-templates.yml into public/."""
import pathlib

from docx import Document
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

F = "Arial"
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
GREY = RGBColor(0x55, 0x5F, 0x6B)
OUT = pathlib.Path(__file__).resolve().parents[2] / "public" / "chatgpt-prompts-for-business-analysts.docx"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Cm(2))
USABLE = 17.0


def set_font(style, size, bold=False, color=None):
    style.font.name = F
    style.font.size = Pt(size)
    style.font.bold = bold
    if color is not None:
        style.font.color.rgb = color
    rpr = style.element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.append(fonts)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        fonts.set(qn(a), F)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if fonts.get(qn(a)) is not None:
            del fonts.attrib[qn(a)]


set_font(doc.styles["Normal"], 10)
set_font(doc.styles["Title"], 24, True, NAVY)
set_font(doc.styles["Heading 1"], 16, True, NAVY)
set_font(doc.styles["Heading 2"], 12, True, NAVY)
set_font(doc.styles["List Bullet"], 10)
set_font(doc.styles["List Number"], 10)


def shade(cell, hex_fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tc_pr.append(shd)


def para(text, italic=False, color=None, bold=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.italic = italic
    r.bold = bold
    if color is not None:
        r.font.color.rgb = color
    return p


def hint(text):
    return para(text, italic=True, color=GREY)


def bullets(items, style="List Bullet"):
    for i in items:
        doc.add_paragraph(i, style=style)


def set_widths(t, widths):
    for row in t.rows:
        for cell, w in zip(row.cells, widths):
            cell.width = Cm(w)


def card(rows):
    """Two-column prompt card: label column shaded, content column white."""
    t = doc.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    for label, text in rows:
        cells = t.add_row().cells
        cells[0].text = ""
        r = cells[0].paragraphs[0].add_run(label)
        r.bold = True
        r.font.color.rgb = NAVY
        shade(cells[0], "E8EEF5")
        cells[1].text = text
        if label == "Prompt":
            shade(cells[1], "FFF8E7")
    set_widths(t, [3.5, USABLE - 3.5])
    doc.add_paragraph()


def grid(cols, widths, rows, blank_rows=0):
    t = doc.add_table(rows=1, cols=len(cols))
    t.style = "Table Grid"
    for c, name in zip(t.rows[0].cells, cols):
        c.text = ""
        r = c.paragraphs[0].add_run(name)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, "1F3A5F")
    for row in rows:
        cells = t.add_row().cells
        for c, v in zip(cells, row):
            c.text = v
            shade(c, "FFF8E7")
    for _ in range(blank_rows):
        t.add_row()
    set_widths(t, widths)
    doc.add_paragraph()


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ---------------------------------------------------------------- How to use
doc.add_paragraph("ChatGPT prompts for business analysts", style="Title")
hint("Eight prompts that make an AI assistant question your requirements instead of inventing them. "
     "Works with ChatGPT, Claude, Gemini or Microsoft Copilot. From requirementsfirst.com.")

doc.add_heading("How to use this pack", level=1)
bullets([
    "Pick the card for the task in front of you. Each card says when to use it, what to paste, the prompt, and what to check before you use the answer.",
    "Replace everything in [square brackets]. Leave the rest of the prompt as it is: the closing lines (quote your source, ask before you assume) are what make the answers checkable.",
    "Paste your own text, never the stakeholder's raw data. Strip names, phone numbers, customer IDs, salaries and anything that identifies a person before it leaves your machine. Use the tool your employer has approved.",
    "Every answer is a draft for you to judge, not an output to forward. Card 8 is a check you can run on any answer before you use it.",
    "Log what you kept and how long checking took in the Prompt log at the end. After two weeks you will know which cards earn their time on your projects.",
], style="List Number")

doc.add_heading("Three rules that apply to every card", level=2)
bullets([
    "Ask for questions, gaps and quotes, not finished stories. A list of questions is quick to check; a polished user story hides its guesses.",
    "Make it quote your text. If an answer cannot point at the line it came from, treat it as invented.",
    "Tell it what not to do. 'Do not add requirements I did not state' removes most of the clean-up work.",
])

# ---------------------------------------------------------------- Cards
page_break()
doc.add_heading("The eight prompt cards", level=1)

CARDS = [
    ("1. Before a discovery meeting", [
        ("When", "The day before you meet a stakeholder about a problem you only half understand."),
        ("Paste", "Two or three sentences on the problem as you heard it, and the stakeholder's role (not their name)."),
        ("Prompt", "I am a business analyst meeting a [role] tomorrow about this problem: [problem]. List the 10 questions "
                   "most likely to show whether the problem is real, how often it happens, who pays for it today and what "
                   "a fix would be worth. Rank them by how much the answer could change the scope. Do not suggest "
                   "solutions. Mark any question that assumes something I did not tell you."),
        ("Check", "Strike out questions a stakeholder in your organisation would find naive or already answered. Keep the top 5 and put them in your own words."),
    ]),
    ("2. Turning raw interview notes into open questions", [
        ("When", "Straight after a meeting, while you still remember what the shorthand means."),
        ("Paste", "Your raw notes, anonymised."),
        ("Prompt", "Here are my raw notes from a requirements conversation: [notes]. Do not summarise them. Sort every "
                   "statement into one of four lists: decision made, assumption, open question, out of scope. Quote the "
                   "exact line from my notes for each item. If a line fits none, put it under 'unclear' and say why."),
        ("Check", "Every item must carry a quote you recognise. Anything under 'decision made' that nobody actually decided goes back to open question."),
    ]),
    ("3. Finding ambiguous words", [
        ("When", "Before a requirement or story goes to engineering or QA."),
        ("Paste", "The requirement or story, with its acceptance criteria."),
        ("Prompt", "Review this requirement for words two engineers could read differently: [text]. List each word or phrase "
                   "(for example 'fast', 'all users', 'as soon as possible', 'easy'), quote the sentence it is in, and "
                   "write the one question I should answer to make it testable. Do not rewrite the requirement."),
        ("Check", "Answer the questions yourself or with the stakeholder. Do not accept a number the AI suggests for 'fast': the number has to come from someone who owns it."),
    ]),
    ("4. Gaps in acceptance criteria", [
        ("When", "When a story has criteria but you suspect they only cover the happy path."),
        ("Paste", "The story and its acceptance criteria."),
        ("Prompt", "Here is a user story and its acceptance criteria: [text]. List the inputs, user roles, states and failure "
                   "cases the criteria do not cover. For each gap, ask me one question rather than writing a new "
                   "criterion. Group the gaps by how likely they are to produce a bug in testing."),
        ("Check", "Expect a few gaps that do not apply to your system. Delete them, answer the rest, then write the new criteria yourself."),
    ]),
    ("5. Impact of a change request", [
        ("When", "A stakeholder asks for a change after sign-off and you need to see what it touches."),
        ("Paste", "Your requirement list with IDs, and the change request."),
        ("Prompt", "Here is my current requirement list with IDs: [list]. Here is a change request: [change]. List every "
                   "requirement ID the change affects, quote the part of each requirement that would change, and say "
                   "whether it adds, removes or alters behaviour. Then list what you could not tell from the text and "
                   "what I should ask the requester."),
        ("Check", "Compare the list of affected IDs with your traceability matrix. The AI only sees the text you pasted, not the code, the reports or the downstream teams."),
    ]),
    ("6. Explaining a requirement to a senior stakeholder", [
        ("When", "You need a short version for a director, CFO or client sponsor."),
        ("Paste", "The requirement and the decision you need from them."),
        ("Prompt", "Rewrite this for a [role] in under 120 words: [text]. Keep only what affects cost, risk, dates or the "
                   "decision I need, which is [decision]. Do not add any claim, figure or benefit that is not in my text. "
                   "After the rewrite, list any sentence where you had to guess what I meant."),
        ("Check", "Read the 'had to guess' list first. A rewrite that sounds more confident than your original has usually added something."),
    ]),
    ("7. Test conditions that would catch a misreading", [
        ("When", "Before handing a requirement to QA, to see whether it can be read two ways."),
        ("Paste", "The requirement."),
        ("Prompt", "Act as a tester who has only this requirement and no one to ask: [text]. Write 6 test conditions, and "
                   "for each say which reading of the requirement it assumes. Flag any condition where a different "
                   "reasonable reading would give the opposite result."),
        ("Check", "Each flagged condition is an ambiguity in your requirement, not a test to keep. Fix the requirement, then let QA write the real tests."),
    ]),
    ("8. Checking any answer before you use it", [
        ("When", "After any of the cards above, or any AI answer you are about to put in a document."),
        ("Paste", "Nothing new: run it in the same chat."),
        ("Prompt", "List every factual claim, number, name, rule or requirement in your last answer that did not come from "
                   "text I gave you. For each, say where it came from: general knowledge, an assumption, or a guess. "
                   "Do not defend the answer."),
        ("Check", "Delete or verify everything on the list. If the list is long, the answer was mostly invented and you should go back to the prompt."),
    ]),
]

for title, rows in CARDS:
    doc.add_heading(title, level=2)
    card(rows)

# ---------------------------------------------------------------- Worked example
page_break()
doc.add_heading("Worked example: card 3 on a real-looking requirement", level=1)
hint("Synthetic project. A canteen pre-order app for a 2,000-person factory campus; the requirement below is invented for this example.")

para("Requirement as written", bold=True)
para("REQ-014: Employees should be able to pre-order lunch quickly from the app, and all orders must reach the "
     "kitchen as soon as possible so food is ready on time.")

para("What card 3 returned (shortened)", bold=True)
grid(["Word or phrase", "Question to answer", "Kept?"], [4.5, 9.5, 3.0], [
    ["quickly", "How many taps or seconds from opening the app to a placed order, and on which phone?", "Kept"],
    ["all orders", "Does 'all' include orders placed after the kitchen cut-off time, and guest orders?", "Kept"],
    ["as soon as possible", "What is the latest moment an order can reach the kitchen and still be cooked for the 12:30 shift break?", "Kept"],
    ["on time", "On time for whom: the employee's break slot, or the kitchen's batch schedule?", "Kept"],
    ["Employees", "Are contract staff and visitors employees for this app?", "Kept, asked HR"],
    ["app", "Is there a web version for staff without smartphones?", "Dropped: already decided in scope"],
])

para("Requirement after answering", bold=True)
para("REQ-014: Permanent and contract staff can place a lunch pre-order in no more than 4 taps from the home screen. "
     "Orders placed before 10:30 reach the kitchen display within 1 minute and are grouped by break slot. Orders "
     "after 10:30 are refused with the message 'Pre-orders for today have closed'. Visitors order at the counter.")
hint("Every number in the rewrite came from the canteen manager and HR, not from the AI. The AI found the words; people supplied the answers.")

# ---------------------------------------------------------------- Log
page_break()
doc.add_heading("Prompt log", level=1)
hint("One row per use. After two weeks, the minutes column tells you which cards save time and which only move work around.")
grid(["Date and card", "What you kept or dropped", "Minutes checking"], [4.0, 10.0, 3.0], [
    ["2 Jan, card 3", "Kept 5 of 6 questions; dropped 1 already in scope", "6"],
], blank_rows=14)

para("More free templates and the BA Template Kit: requirementsfirst.com", italic=True, color=GREY)

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(f"wrote {OUT}")
