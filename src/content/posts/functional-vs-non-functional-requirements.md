---
author: Arun Mehta
pubDatetime: 2026-12-08T04:25:00.000+05:30
title: "Functional vs non-functional requirements: the one-line test, and why NFRs fail (free Excel checklist)"
slug: functional-vs-non-functional-requirements
featured: false
draft: false
tags:
  - requirements
  - business-analysis
  - documentation
  - craft
description: "Functional vs non-functional requirements: the one-line test that separates them, the three ways NFRs fail, a worked example and a free Excel checklist."
---

Functional requirements say what a system does. Non-functional requirements say how well, how much, for how long and for whom it must do it. "Customer gets an email at each refund status change" is functional. "Status emails go out within five minutes for 99% of changes" is non-functional: same feature, a different question about it. That is the textbook answer, and it is correct.

It is also the least useful part of the subject. In real requirement documents, the functional requirements are rarely the problem. Non-functional ones fail in three predictable ways: they have no number, they constrain nothing in particular, or nobody asked the question at all. Below is a one-line test that separates the two types, a worked example of NFRs as they usually arrive, and a free Excel checklist that runs the checks for you.

## The short version

| Question | Functional | Non-functional |
| --- | --- | --- |
| What does it describe? | A behaviour: input, rule, output | A quality of a behaviour: speed, volume, uptime, access, retention |
| How is it tested? | A scenario passes or fails | A measurement against a threshold |
| What happens when it is missing? | Someone notices in the demo | Nobody notices until production |

The last row is why this matters.

## The one-line test

Ask: could the system do this thing and still fail the requirement? If yes, it is non-functional.

"Refunds above Rs 5,000 go to the finance approval queue" is either done or not done. There is no slow version of it that passes, so it is functional. "The approval queue opens in under 2 seconds with 150 agents logged in" can fail while the queue works perfectly. The function exists; its quality does not. That is non-functional.

It settles the awkward cases better than a list of "-ilities". Take audit logging. Most templates file it under non-functional. But "every change to refund data writes an audit log entry with user and time" is a behaviour: the system either writes the entry or it does not. It is functional, and it gets a story and acceptance criteria like any other function. What is non-functional about audit is the part that can fail while the logging works: how long the records are kept, who can read them, how fast an auditor gets an export.

Security is the same. "Lock the account after five failed logins" is functional. "The portal must be secure" is not a requirement of any type. It is a topic heading.

## Why non-functional requirements fail

Here is the contrarian part. The argument about which column a requirement belongs in is not worth much of your time. Misfiling a well-written requirement costs nothing. What costs money is a non-functional requirement that cannot fail a test, because then nobody can say whether it was met.

Three patterns cover almost every bad NFR I have reviewed.

**No number.** "Fast", "user-friendly", "scalable", "secure", "highly available". Every stakeholder agrees with these sentences, which is exactly the problem. A tester cannot fail "fast". When you hear one of these words, ask the question that turns it into a number: fast for how many users at once, measured where, and how slow before someone complains?

**Constrains nothing.** "Response time under 3 seconds" for which screen? The status page and the month-end finance report are not the same problem. An NFR should name the functional requirements it applies to, or say plainly that it applies to all of them. That link makes it traceable, in the same way [a functional requirement should name the business requirement it serves](/posts/business-requirements-vs-functional-requirements/).

**Never asked.** This is the expensive one. A vague NFR at least shows somebody thought about the topic. A missing one shows nobody did. Nobody asked what month-end volume looks like, so the payout batch was tested with 200 refunds and met 5,000 on the 31st. Nobody asked how much data the business can afford to lose, so the backup policy is whatever the platform team assumed.

## A worked example: the refund portal

The project is synthetic but realistic: an online retailer building a self-service refund portal, with seven functional requirements. Here are some of its non-functional requirements as a first draft usually arrives after the stakeholder workshop.

| NFR | As written | Problem |
| --- | --- | --- |
| NFR-1 | Approval queue opens in under 2 seconds (95th percentile) with 150 agents logged in | None: a measure, a number, a named screen, a load test |
| NFR-2 | Payout batch processes 5,000 approved refunds in under 20 minutes | None, and it exists only because someone asked about month-end |
| NFR-4 | The portal must be secure | No measure. Split it into access rules (functional) and real thresholds |
| NFR-5 | Records kept 8 years, then deleted within 30 days | No test method: who proves the deletion happens? |
| NFR-7 | Status emails are easy to understand | The target is "low". Low compared to what? |

Fixing the wording is half the job. The other half is walking a fixed list of categories with the sponsor and recording a decision for each, including "not needed" and who said so.

In the example, four of twelve categories are covered. Three have something written that cannot be tested yet. Audit and compatibility were consciously marked not needed: audit because FR-7 covers it as a function, compatibility because the portal inherits the main site's browser list. Supportability was agreed in the room and never written down. And two were never raised at all: recoverability and compliance. For a portal that moves customers' money, a compliance gap is not a small one. That is the finding worth taking to the sponsor, not the wording of NFR-7.

## Where NFRs sit in your documents

In a BRD and FRD split, NFRs belong with the functional requirements, because they constrain them. The business requirement says approved refunds reach the customer within one business day. That is an outcome. The NFR says the batch must clear month-end volume before the bank's cutoff. That is a property of the system serving the outcome. If you are still deciding how to split the documents, [BRD vs FRD vs SRS](/posts/brd-vs-frd-vs-srs/) covers it, and its free Word template has an NFR table with a Measure column for this reason.

In agile teams, NFRs are awkward because they rarely fit one story. The cleanest arrangement: system-wide NFRs go into the [Definition of Done](/posts/acceptance-criteria-vs-definition-of-done/) ("every page meets WCAG 2.1 AA"), and NFRs specific to one function become acceptance criteria on that story. An NFR that lives in neither place does not get tested.

## How the file works

The Requirements sheet holds functional and non-functional requirements together, one row each. Non-functional rows carry a category, a measure, a target, the functional requirement IDs they constrain (or All), a test method and an owner. A formula column checks every NFR and returns Testable, Vague: no measure, Vague: no number, Orphan: constrains nothing, or No test method. Functional rows show how many specific NFRs name them, and flag the ones with none as a prompt, not an error.

The Categories sheet lists twelve categories, each with the question that surfaces it, from "what is the busiest hour, the busiest day and month-end, in numbers?" to "if data is lost, how much can we lose?". You record Needed or Not needed and who decided. Formulas count the NFRs per category and set a status: Covered, Not testable yet, Needed: none written, Not asked, or Not needed (decided).

Cream cells are inputs, blue-grey cells are formulas, and there are no macros.

## Get the template

[Download the functional and non-functional requirements checklist (Excel)](/download/non-functional-requirements-checklist.xlsx/). It is free, with the refund portal example filled in, and opens in Excel, Google Sheets and LibreOffice.

If you also want the BRD and FRD Word template, the traceability matrix and a decision log in one download, they come with the [BA Template Kit (Excel + Word)](https://requirementsfirst.gumroad.com/l/lglkd) for 19 dollars.

Before your next sign-off, open the Categories sheet with the sponsor and read the twelve questions aloud. Every "we never discussed that" is an incident you just moved from production into a meeting.

---

*If this was useful, the publication covers the rest of the requirements craft the same way: plainly, with a point of view. Subscribe below for new pieces as they publish.*
