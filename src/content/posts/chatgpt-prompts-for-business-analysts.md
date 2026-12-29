---
author: Arun Mehta
pubDatetime: 2026-12-28T04:45:00.000+05:30
title: "ChatGPT prompts for business analysts: 8 that question your requirements instead of inventing them"
slug: chatgpt-prompts-for-business-analysts
featured: false
draft: false
tags:
  - ai
  - ai-for-analysts
  - requirements
  - workflow
description: "The best ChatGPT prompts for business analysts ask for gaps, questions and quotes from your own text, not finished user stories. 8 prompts and a free Word pack."
---

The best ChatGPT prompts for business analysts ask the model to find gaps, ambiguous words and open questions in text you wrote, and to quote that text back, rather than asking it to write user stories from scratch. As of December 2026, the evidence on AI at work says the expensive part is no longer getting an answer but checking it, so a good prompt is one whose answer you can check in two minutes.

## The short answer

- Ask for questions and gaps, not finished requirements: a list of questions is quick to verify, a polished story hides its guesses.
- Make every answer quote the line of your notes or requirement it came from.
- Tell the model what not to do ("do not add requirements I did not state").
- Run a final "what did you invent?" prompt before anything goes into a document.
- Strip names and personal data before pasting, and use the tool your employer has approved.

## Why do most ChatGPT prompts for business analysis waste time?

Most prompt lists for business analysts start with "write user stories for..." and end with a wall of plausible text that someone then has to check line by line. The checking is where the time goes. Glean's [Work AI Index 2026](https://www.glean.com/work-ai-institute/reports/work-ai-index), a survey of 6,000 full-time digital workers in the US, UK and Australia conducted between December 2025 and January 2026, found that "workers now burn an average of 6.4 hours a week botsitting", its term for feeding AI context, supervising outputs and debugging them. The same report says "36% of AI sessions 'fail' outright, requiring a full restart or substantial rework", and that 60% of US workers rerun the same prompt across several tools because the first output was not good enough.

Those figures cover all digital workers; I could not find a survey that measures business analysts on their own. But requirements work is close to a worst case for the "write it for me" prompt, because the model does not know your stakeholders, your systems or what was decided in last Tuesday's meeting. Every gap in your input becomes a confident guess in the output.

The contrarian point: a prompt that produces less text is usually the better prompt. Six questions tied to quoted sentences take two minutes to judge; twelve finished stories take an hour, and the guesses are still in there somewhere.

## Do people actually check what ChatGPT gives them?

Many do not. A survey of 1,012 employed US adults for the Resume Now "AI Oversight Gap Report", fielded in December 2025 and [reported by CPA Practice Advisor on 8 April 2026](https://www.cpapracticeadvisor.com/2026/04/08/ai-slop-survey-a-third-of-workers-rarely-check-ai-output-before-using-it/181191/), found that "more than 1 in 3 (35%) workers say they rarely or only occasionally review AI-generated output before using it." Glean's survey found 41% sometimes deliver AI-generated work they "couldn't explain if asked", and that 77% had corrected or redone AI-assisted work in the past month.

For a business analyst, unchecked AI text has a specific cost: the invented rule goes into a requirement and then into code. The [UCL School of Management](https://www.ucl.ac.uk/management/news/2026/dec/secret-uses-ai), writing about the Glean findings on 17 December 2026, put the hidden work plainly: "employees often spend considerable time refining prompts, checking outputs, verifying claims and correcting errors."

## What are the best ChatGPT prompts for business analysts?

These eight cover the points in a requirements cycle where an AI assistant is most useful and least risky, and work the same in ChatGPT, Claude, Gemini or Copilot. Two are given in full here; all eight, with what to paste and what to check, are in the free Word pack below.

| Task | What the prompt asks for | What you check |
| --- | --- | --- |
| Discovery prep | 10 questions ranked by how much the answer could change scope | Strike the naive ones, keep 5 |
| Interview notes | Every line sorted into decision, assumption, open question, out of scope, with quotes | Nothing marked "decided" that nobody decided |
| Ambiguous words | Each vague word, its sentence, one question to make it testable | Numbers come from owners, not the AI |
| Acceptance criteria gaps | Missing inputs, roles, states and failures, as questions | Delete gaps that do not apply |
| Change impact | Requirement IDs a change touches, with quotes | Compare with your traceability matrix |
| Senior summary | 120 words with no added claims, plus a "had to guess" list | Read the guess list first |
| Misreading test | 6 test conditions, each naming the reading it assumes | Flags are ambiguities to fix |
| Final check | Every claim not taken from your text | Delete or verify the whole list |

The ambiguous-words prompt, in full:

> Review this requirement for words two engineers could read differently: [text]. List each word or phrase (for example "fast", "all users", "as soon as possible", "easy"), quote the sentence it is in, and write the one question I should answer to make it testable. Do not rewrite the requirement.

The final check, which you can run after any answer in the same chat:

> List every factual claim, number, name, rule or requirement in your last answer that did not come from text I gave you. For each, say where it came from: general knowledge, an assumption, or a guess. Do not defend the answer.

For a prompt that plays the sceptical engineer against a whole requirement, see [how I use Claude to interrogate my own requirements](/posts/how-i-use-claude-to-interrogate-my-own-requirements/).

## Can ChatGPT improve requirements written by business stakeholders?

ChatGPT can improve the wording of requirements, and the research on that is more encouraging than the workplace surveys. In a study from Leibniz Universität Hannover [published on arXiv in January 2026](https://arxiv.org/html/2601.16699v1), 26 participants wrote 130 requirement statements in user-story form and then rated GPT-4o's revisions of their own statements. They rated the revisions higher on alignment, readability, reasoning and unambiguity, and "only 5% of revisions (7 out of 130) were perceived to introduce factual or logical inaccuracies." The revisions surfaced additional aspects in 43% of evaluations.

The limits matter: it was a small, convenience-sampled study in Germany, participants judged revisions of their own text, and it measured clarity, not whether the requirement was the right one. The pattern it supports is the one in this pack: the model is good at tightening and questioning what a person already said, and the person still owns what the requirement should be. That is also why the [AI-assisted requirements workflow](/posts/the-ai-assisted-requirements-workflow-that-actually-works/) keeps the AI out of the stakeholder conversation itself.

## Is it safe to paste requirements into ChatGPT?

Pasting requirements into ChatGPT is safe only after you remove anything that identifies a person and only in a tool your employer allows. In India, the government notified the Digital Personal Data Protection Rules in November 2025 with a staggered rollout over 12 to 18 months, and [YourStory's report on the notification](https://yourstory.com/2025/11/digital-personal-data-protection-dpdp-rules-2025-rollout-over-18-months) notes that penalties "can run up to Rs 250 crore per breach for data fiduciaries." Interview notes are full of names, phone numbers and customer IDs, and none of the eight prompts needs them: replace names with roles and IDs with placeholders before you paste. Which assistant counts as allowed is covered in [AI tools for business analysts](/posts/ai-tools-for-business-analysts/): often it is the one already inside Jira, Confluence or Microsoft 365.

## What to do this month

1. Pick one requirement you are working on this week and run the ambiguous-words prompt on it. Answer the questions with the people who own the answers, not with the AI.
2. After your next stakeholder meeting, run the interview-notes prompt on your anonymised notes within the hour, and check that every "decision made" was actually made.
3. Add the final-check prompt to the end of every AI session that produces text for a document. Keep it in a note you can paste in one click.
4. For two weeks, note the minutes you spend checking each answer. Drop any prompt whose answers take longer to check than the task takes by hand.
5. Find out which AI tool your organisation has approved and what it says about client data. If there is no policy, ask for one in writing before you paste anything sensitive.

## Get the template

[Download the ChatGPT prompt pack for business analysts (Word)](/download/chatgpt-prompts-for-business-analysts.docx/). It is free and opens in Word, Google Docs and LibreOffice.

## How the file works

Each of the eight cards has four rows: when to use it, what to paste, the prompt (shaded, with [square brackets] for your text) and what to check. A worked example runs the ambiguous-words card on a synthetic canteen pre-order requirement, showing the questions kept and dropped and the rewritten requirement. The last page is a prompt log with minutes spent checking, so after two weeks you can see which cards earn their time. The RTM, BRD and change logs those answers end up in are in the [BA Template Kit](https://requirementsfirst.gumroad.com/l/lglkd).

None of this settles [whether AI will replace business analysts](/posts/will-ai-replace-business-analysts/). It decides how much of your week goes on cleaning up after the tools.

---

*If this was useful, the publication covers the rest of the requirements craft the same way: plainly, with a point of view. Subscribe below for new pieces as they publish.*
