---
author: Arun Mehta
pubDatetime: 2026-12-22T04:25:00.000+05:30
title: "Business requirements vs technical requirements: one question tells them apart (free Excel breakdown)"
slug: business-requirements-vs-technical-requirements
featured: false
draft: false
tags:
  - requirements
  - business-analysis
  - documentation
  - craft
description: "Business requirements vs technical requirements: who must agree before it changes? The layer between them is where projects go wrong. Free Excel sheet."
---

A business requirement states an outcome the organisation needs, in business terms, and only the business sponsor can change it. A technical requirement states how the system will be built: a technology, a component, a data structure, an interface. Only the engineering team needs to agree to change it. "Cut the cost of handling a refund from Rs 180 to under Rs 60" is a business requirement. "Store refund requests in a new table in the orders database" is a technical one.

So the question that tells them apart is not "is it about technology?" but **who must agree before it changes?** If the sponsor must agree, it is business. If engineering can change it and nobody outside engineering would notice, it is technical. And if users or the product owner would notice, it is neither: it is a functional requirement, the layer in between, which is the layer most "business vs technical" comparisons leave out and most projects get wrong.

## The short version

| Type | Who must agree to change it | Example from a refund portal |
| --- | --- | --- |
| Business | The business sponsor | Refunds paid within 3 working days of approval |
| Functional | Users or the product owner | Customer sees the refund status on the order page |
| Technical | The engineering team only | Approval rules run as a separate service behind a REST API |

If you only remember one thing: a technical requirement should never hang directly from a business requirement. Something has to sit in between that says what a person will see or do. I covered the business and functional pair in [business requirements vs functional requirements](/posts/business-requirements-vs-functional-requirements/); this piece is about the bottom of the chain.

## Why "is it technical?" is the wrong test

The usual test is vocabulary. If a requirement mentions a database, an API or a framework, people file it as technical. If it mentions customers or money, it goes in the business section. That test fails in both directions.

"The refund page loads in under 2 seconds on a 4G connection" sounds technical. It has numbers, a network type and a page. Most documents put it in the technical section. But customers feel it, and if engineering wanted to relax it to 5 seconds, the product owner would have to agree. It is a functional requirement, of the non-functional kind. The technical requirement is whatever engineering decides to do to hit 2 seconds: caching, a smaller bundle, a closer data centre. (The [functional vs non-functional](/posts/functional-vs-non-functional-requirements/) piece has the test for that split.)

"Build the refund form in React" sounds like it belongs with the screens, so it often lands in the functional section beside the form fields. But no customer will ever know or care. Engineering could switch to something else tomorrow and the acceptance tests would still pass. It is technical, and arguably not a requirement at all: it is a design decision.

The vocabulary test sorts by what a line sounds like. The approval test sorts by who it belongs to, which is what you actually need to know when someone wants to change it.

## The contrarian bit: BAs should write very few technical requirements

Here is where I part company with a lot of templates. Many BRD templates have a "technical requirements" section, and BAs dutifully fill it with database choices, hosting and integration styles. I think a business analyst writing technical requirements is usually a sign that something has gone wrong upstream.

Every technical line in a BA's document is a design decision made by the person least qualified to make it, before the people qualified to make it have seen the problem. It also hides the functional requirement it was meant to serve. If the document says "nightly job matches refunds against the gateway settlement file" and nothing else, nobody has written down what finance actually needs to see, or by when. Engineering builds a nightly job. Finance needed same-day exceptions. Both sides did what was written.

What a BA should do with technical lines is two things. First, make sure each one hangs from a functional line, so there is a reason for it that someone outside engineering can check. Second, catch the technical-sounding lines that are not technical at all.

## Constraints in technical clothing

The second kind is the one that costs money. "The portal must run on the existing Salesforce Service Cloud licence" names a product, so it looks technical. But engineering did not choose it, and engineering cannot change it. The sponsor insists on it. That makes it a constraint, and as I argued in [assumption vs risk vs constraint](/posts/assumption-vs-risk-vs-constraint/), a constraint with no named source is an assumption. Ask who decided, and whether it comes from a contract, a policy or a habit.

So the full sort has a fourth bucket. If a line names a technology and someone outside engineering must agree to change it, it is a constraint. It goes at the top of the document with the business requirements, with a name next to it.

## A worked example: the refund portal

The project is synthetic: an online retailer building a self-service refund portal. The first draft has twelve lines across its business, functional and technical sections. After the two questions (who must agree, and does it name a technology), the picture changes.

| Line | Document says | It really is |
| --- | --- | --- |
| Must run on Salesforce Service Cloud | Business | Constraint: name the source |
| Refund page loads in under 2 seconds on 4G | Technical | Functional: customers feel it |
| Build the refund form in React | Functional | Technical: nobody outside engineering cares |

Three of twelve labels were wrong. The parent check found two more problems. "Customer can cancel a refund request before it is approved" had no parent at all: it serves no business requirement anyone wrote down. Either there is an unstated goal (fewer refunds paid by mistake, perhaps) or it should not be built yet. And "a nightly job matches approved refunds against the gateway settlement file" hung straight from the business requirement about paying customers within 3 days. Nobody had written the functional line in between: what does finance see when a refund fails to settle, and by when?

That missing line is the expensive one. It is where the reconciliation design should have started.

## How the file works

The Breakdown sheet takes one requirement per row, in the document's words, with what the document calls it and its parent ID. You answer two questions from drop-downs: who must agree before it changes, and does it name a technology, product, component or data structure. Formulas then return what the line really is, whether the label needs fixing, whether the parent is the right level, how many lines hang under it, and a next step such as "Write what the user sees first" or "Name the source, or log it as an assumption".

A summary block counts the labels before and after, plus orphans, skipped levels and business lines that nobody has broken down yet. Cream cells are inputs, blue-grey cells are formulas, and there are no macros. If you later need to prove that every line was built and tested, the parent IDs carry straight over to a [requirements traceability matrix](/posts/requirements-traceability-matrix-template/).

## Get the template

[Download the requirements breakdown sheet (Excel)](/download/business-functional-technical-requirements-breakdown.xlsx/). It is free, with the refund portal example filled in, and opens in Excel, Google Sheets and LibreOffice.

If you want the document the lines end up in, the BRD and FRD template, a traceability matrix and a decision log are bundled in the [BA Template Kit (Excel + Word)](https://requirementsfirst.gumroad.com/l/lglkd) for 19 dollars.

Before your next review, take the technical section of your current document and write a functional parent ID next to every line. The lines where you cannot are the conversation to have with engineering this week.

---

*If this was useful, the publication covers the rest of the requirements craft the same way: plainly, with a point of view. Subscribe below for new pieces as they publish.*
