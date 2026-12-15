---
author: Arun Mehta
pubDatetime: 2026-12-15T04:30:00.000+05:30
title: "Assumption vs risk vs constraint: two questions that tell them apart (free Excel assumption log)"
slug: assumption-vs-risk-vs-constraint
featured: false
draft: false
tags:
  - business-analysis
  - requirements
  - documentation
  - craft
description: "Assumption vs risk vs constraint: two questions separate them, and most constraints turn out to be assumptions. Worked example and a free Excel assumption log."
---

An assumption is something the plan treats as true that nobody has confirmed. A risk is something that may or may not happen later and would hurt if it did. A constraint is a confirmed limit the project has to work within and cannot change. "Finance will accept refunds under Rs 5,000 without manual approval" is an assumption. "The bank may move its payout cutoff during the project" is a risk. "Refund records must be kept for 8 years" is a constraint, provided somebody can show you the policy.

Two questions sort almost any statement. Can it be confirmed today? Could the project change it? If only time will tell, it is a risk. If someone could confirm it today and nobody has asked, it is an assumption. If it is confirmed and the project cannot change it, it is a constraint. The label matters less than what you do next, because each one needs a different action.

## The short version

| Type | The test | What you do with it |
| --- | --- | --- |
| Assumption | Could be confirmed today, and has not been | Ask the person who knows |
| Risk | Only time will tell | Plan a response |
| Constraint | Confirmed by a named source, and not yours to change | Design around it |

Mislabelling costs you the right action. Put an assumption in the risk register and it gets a mitigation plan when it needed a phone call. Write it down as a constraint and the team spends months designing around something nobody checked.

## Two questions, in order

**Can it be confirmed today?** Take "order data older than 18 months is still in the main database". Teams often log this as a data risk, with a likelihood and an impact. But there is nothing uncertain about it except us. The platform lead can run one query and tell you before lunch.

Now take "refund volume will stay near 3,000 a month after launch". It sounds like an assumption, and most documents file it as one. Nobody can confirm it today, because it has not happened. You can check last year's figures, and you should, but a portal that makes refunds easy may well produce more of them. Treat it as a risk: decide what you will do if the number is 6,000.

**Could the project change it?** This one is for statements that are already confirmed. "Refunds can only go back to the original payment method" comes from the gateway contract, so you design around it. "The portal must go live before the March sale" is confirmed too, because the sponsor said so in the kickoff. But the sponsor could also move it. That is not a constraint. It is a choice someone made, and you are entitled to ask what changing it would cost.

## Most constraints are assumptions in a suit

Here is the part I would argue with a textbook about. The usual advice is to worry about assumptions, because they are unproven, and accept constraints, because they are fixed. In practice the constraints list deserves more suspicion.

An assumption at least announces that it might be wrong. A constraint closes the conversation. "We must use the existing payment gateway" gets written down in week one, in a firm voice, and nobody opens the subject again. Ask who said it and you often get one of three answers: a contract, a policy, or "that is what we have always used". The first is a constraint. The second may be one, if the policy owner agrees that it applies here. The third is a habit.

So use one hard rule: **a constraint with no named source is an assumption.** It goes into the assumption log, gets a question and an owner, and stays there until someone can point at the document or the person behind it. It will annoy people, and it is the cheapest scope conversation you will have on the project.

## A worked example: the refund portal

The project is synthetic but realistic: an online retailer building a self-service refund portal. The first draft of its requirements document has eleven statements spread across the assumptions, risks and constraints sections. After the two questions, four have the wrong label.

| Statement | Document says | It really is |
| --- | --- | --- |
| The portal must use the existing payment gateway | Constraint | Assumption: nobody could name a source |
| Order data older than 18 months is still in the main database | Risk | Assumption: one query settles it |
| Refund volume will stay near 3,000 a month after launch | Assumption | Risk: only time will tell |
| The portal must go live before the March sale | Constraint | Choice: the sponsor set it and can move it |

The document listed four constraints. Two survive: the 8-year retention rule, which has a policy and a Finance Director behind it, and the original payment method rule, which has a contract clause.

The gateway is the interesting one. If it can be replaced, the team has options it had ruled out. If it cannot, that should be known before anyone designs partial refunds around it. Once it is in the assumption log and rated (high impact, pure guess, touches the whole project) it scores 75 out of 100. Only the finance approval assumption scores higher, at 100.

## Where dependencies and issues fit

Two neighbours cause most of the remaining confusion.

A **dependency** is something the project needs from someone outside it, such as sandbox credentials from the gateway provider. It needs a name and a date, then chasing. An **issue** has already happened. When an assumption is checked and turns out to be false, it stops being an assumption and becomes an issue, usually with a change to the plan attached.

That covers the four letters of a [RAID log](/posts/raid-log-template/). Notice that constraints are not one of them, which is one reason they go unchecked: they get written into the document once and never appear in a weekly review.

## One statement, two entries?

People ask whether an assumption should also be logged as a risk, since "finance might say no" is clearly risky. My answer is no, not while you can still ask finance. Two entries for one unknown means two owners and two statuses, and the risk entry lets everyone feel that the matter is being managed.

Log the assumption and ask the question. Move it to the risk register only if the answer comes back as "we will decide in March". Now only time will tell, so now it is a risk.

## How the file works

The Sort sheet takes one statement per row, in the words someone used. You record what the document calls it and answer the two questions. Formulas return what it really is, the next step, and whether the label needs fixing. A statement marked Confirmed with nobody named as the source comes back as an assumption, which is the rule above doing its job.

The Assumption log sheet ranks only the assumptions. You enter the ID, then rate impact, confidence and reach, and formulas give a score from 0 to 100, a band, the days each question has been waiting, and an action such as "Ask this week" or "Chase: over a week". The scoring is the one explained in the [assumption log template](/posts/assumption-log-template-for-business-analysts/) article.

Cream cells are inputs, blue-grey cells are formulas, and there are no macros.

## Get the template

[Download the assumption log template (Excel)](/download/assumption-log-template.xlsx/). It is free, with the refund portal example filled in, and opens in Excel, Google Sheets and LibreOffice.

The choices you uncover belong in a decision log, with who decided and why. There is one in the [BA Template Kit (Excel + Word)](https://requirementsfirst.gumroad.com/l/lglkd), 19 dollars, along with the BRD and FRD template and the traceability matrix.

Before your next review, open the constraints section of your [BRD](/posts/brd-vs-frd-vs-srs/) and write a name next to every line. The lines where you cannot are the ones to ask about this week.

---

*If this was useful, the publication covers the rest of the requirements craft the same way: plainly, with a point of view. Subscribe below for new pieces as they publish.*
