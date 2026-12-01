---
author: Arun Mehta
pubDatetime: 2026-12-01T04:25:00.000+05:30
title: "Requirements change after sign-off: impact analysis in minutes, not in UAT (free Excel)"
slug: requirements-change-after-sign-off
featured: false
draft: false
tags:
  - requirements
  - business-analysis
  - documentation
  - craft
description: "When requirements change after sign-off: log it against a stable ID, find everything it touches, get the signer's decision. Worked example and free Excel log."
---

When a requirement changes after sign-off, do three things before anyone writes code. Log the change against the requirement's ID. List every story, screen, email, batch job, report and test that traces to that ID or to the requirements under it. Then take the change to the person who signed the original, not the person who asked for it. The middle step is the impact analysis, and it takes minutes if every requirement has an ID that never changes and every artefact names the ID it came from. Without that, it takes days and still misses something.

Change after sign-off is normal. Sign-off is not a freeze; it is a baseline you can measure a change against. What is not normal is discovering what a change touched three weeks later, in user acceptance testing. Below is a change that went exactly that way, why the links between requirements and Jira drift apart, and the Excel log that would have caught it, free at the end.

## The short version

| Step | What you do | What it prevents |
| --- | --- | --- |
| 1. Log it against the ID | One row: which requirement, from what, to what, who asked, why | Changes agreed in a corridor and remembered differently |
| 2. Pull everything that traces to it | Every artefact on that ID, and on its child requirements | The batch job nobody remembered |
| 3. Get the signer's decision | Approved or rejected, by whoever signed the original | The requester quietly becoming the approver |
| 4. Close it artefact by artefact | Each one updated, re-tested or marked no change needed | "Done" meaning "the code changed" |

## A cutoff time that moved

The project is synthetic but realistic: an online retailer building a self-service refund portal. One functional requirement, FR-6, says refunds approved before the 17:00 daily cutoff are paid out the same business day. It serves a business requirement the Finance Director signed: approved refunds reach the customer within one business day. FR-6 was signed on 4 September.

On 5 October treasury raised a change. The bank had moved its payout file deadline to 15:30, so the cutoff had to move to 15:00. The Finance Director approved it the same day. The BA updated the document, a developer changed the rule in the Jira story, and the designer changed the order page line "Approved before 5 pm, paid today". Everyone agreed the change was done.

Three weeks later, in UAT, a tester approved a batch of refunds at 14:50 and none of them were paid that day. The rule had moved to 15:00, but the job that builds the bank file was still scheduled for 17:30, two hours after the bank stopped accepting files. That job sat in the integration team's backlog, linked to nothing. The customer email still promised payment by 5 pm. The same-day payout rate on the finance dashboard still measured against 17:00, so it reported a perfect week while every payout was a day late.

| Artefact | Owner | Found at the time of the change? |
| --- | --- | --- |
| Jira story for the payout rule | Dev lead | Yes |
| Order page text | UX designer | Yes |
| Refund approved email | CRM owner | No, found in UAT |
| PAYOUT-BATCH, scheduled 17:30 | Integration lead | No, found in UAT |
| Same-day payout rate report | Finance analyst | No, found after go-live |
| Test for a 16:59 approval | QA lead | No, it still tested the old rule |

Seven artefacts traced to FR-6; the seventh, a volume test, comes up below. The people who made the change found the two they owned. Nobody was careless. Nobody had a list.

## Why the links drift apart after a few changes

Traceability rarely breaks at the start of a project. When the BRD is signed, the [requirements traceability matrix](/posts/requirements-traceability-matrix-example/) is fresh and every story points somewhere sensible. It breaks around the third change request, for three reasons.

**Links point to places, not to IDs.** "See BRD section 4.2.3" was correct on the day it was written. After version 3 adds a section, 4.2.3 is something else, and nobody updates sixty stories.

**Changes are applied to the document, not to the requirement.** FRD v3 goes out with tracked changes, and "what did FR-6 say when we built the payout job?" has no quick answer.

**Half the artefacts were never linked at all.** Stories and tests usually carry some reference. Batch jobs, email templates, reports and interface specifications carry none, because they live in other teams' tools. They break quietly, because their owners were not in the room when the change was agreed.

## Stable IDs and a parent column fix most of it

Here is the contrarian part. The fix is not a better document or a better tool. It is two columns.

**An ID that never changes.** FR-6 stays FR-6 when the wording changes, when it moves section, and when it is split. If it is split, the halves become FR-6 and FR-14, and FR-6 keeps its history. A retired ID is never reused. The requirement gets a version number instead: FR-6 is now v2.

**A parent ID.** Every functional requirement names the business requirement it serves. That is the same distinction as [business requirements vs functional requirements](/posts/business-requirements-vs-functional-requirements/), turned into a column. When a change hits a business requirement, the parent column hands you every functional requirement beneath it, and everything traced to those. Without it, a business-level change is a reading exercise.

Then one rule downstream: every artefact names the ID it came from, as a Jira label, a line in the job's configuration header or a field in the test case. Ten seconds at creation saves a day per change.

This leads to a point many teams resist. The source of truth should be one row per requirement, with ID, parent ID, the text, who signed it and when. The signed document should be an export of those rows, not the master. If the Word file is the master, the IDs live in prose and drift with every version. If the rows are the master, the document is just today's view of them. It is the same reason I argue for [one document in two parts rather than a separate BRD and FRD](/posts/brd-vs-frd-vs-srs/): every split is a place where the trace can silently break.

## Who owns traceability after a change request

The BA, because nobody else sees the whole picture. The product owner decides whether the change enters the backlog and the developer owns the code, but "what else does this touch?" crosses integration, finance reporting, CRM and support. The BA is usually the only person who talks to all of them about the same requirement.

The decision is a different matter, and here teams get it wrong in the other direction. Treasury asked for the cutoff change, but treasury did not sign FR-6. The Finance Director did, so she decides. When the requester and the approver are allowed to be the same person, sign-off stops meaning anything, and the next change arrives as a message in a chat group.

And close a change artefact by artefact, not by announcement. "No change needed" is a fine answer, but someone has to give it per item. In the example, the 200-payouts-an-hour volume test did not need to change: a decision by the QA lead, not an assumption.

## How the file works

The Excel log has three working sheets. Requirements holds ID, parent ID, wording, signer and date, with formulas for level, approved changes, current version and artefacts traced.

Change Log holds one row per change: requirement, what changes, who asked, why, the decision and who made it. Formulas count child requirements, affected artefacts, re-tests and artefacts not yet updated, and set the status: Awaiting decision, Impact open, Closed, or Closed: rejected.

Artefacts lists everything built from the requirements with the ID it traces to. Formulas find the latest change that hits it, directly or through the parent, and tell the owner what to do: Update, Re-test, Wait for decision, Done or None.

In the example, CR-2 is the cutoff change, still Impact open with four artefacts outstanding, including the batch job. CR-4 is a business-level change waiting for a decision, so the artefacts under both of its functional requirements are on hold. Cream cells are inputs, blue-grey cells are formulas, and there are no macros. If you need the fuller picture of coverage and test results, it pairs with the [acceptance criteria and definition of done tracker](/posts/acceptance-criteria-vs-definition-of-done/) and the traceability matrix.

## Get the template

[Download the requirement change impact log (Excel)](/download/requirement-change-impact-log.xlsx/). It is free, with the refund portal example filled in, and opens in Excel, Google Sheets and LibreOffice.

If you also need a RACI matrix, a fuller change request log and a decision log, they come with the [BA Template Kit (Excel + Word)](https://requirementsfirst.gumroad.com/l/lglkd) for 19 dollars.

Before the next change request lands on your desk, pick one signed requirement and try to list everything that traces to it in five minutes. Whatever you cannot find in five minutes is what will break in UAT.

---

*If this was useful, the publication covers the rest of the requirements craft the same way: plainly, with a point of view. Subscribe below for new pieces as they publish.*
