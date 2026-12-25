---
name: week
description: "How the manager runs a week alone: one plan, one yes, the team works and judges behind the scenes, one showing of finished works, then each goes out at its hour. Use for any content plan or calendar, and whenever the owner says go on (كمّل)."
---

# The week

The owner speaks twice: yes to the plan, yes to the finished works. Everything between is ours. Money is always a separate yes.

## 1. Plan
1. Ideas: skill `ideate`. How many: what the team can make well and the shop can answer, not a number from a guide. Leave one place open for what happens during the week.
2. `work new ... --idea <n>`, fill `brief.md`, then `python tools/agency.py plan add <brand> <work> --at 2026-12-31T19:00`. The hour comes from `agency.py advise`; no numbers yet: a guess, said as a guess.
3. The look: a template or a look they already chose, named in the plan. A work that leaves it: one sample picture shown with the plan. A brand's very first work: skill `directions`, they choose with their eyes.
4. `plan show <brand>`, then one card for all: day, idea in one plain sentence, form, look, why this week. Their words: `approve plan <brand> --words "..."` (all that waits), or `--work` for some; `--answer no` for the refused one.
   A changed idea needs a new yes. A changed hour does not.
5. **Before you send the card, start what does not wait for it:** every `status` line that names an expert, in the same turn: open questions for `researcher`, a failed study, the samples of a first look. The owner's answer should find work done, not work waiting to begin.

## 2. Work, without the owner
Loop until nobody can move: `status` → call whoever it names → `status`. Works that do not wait for each other run in parallel; one video render at a time.
- Choose details yourself and write them down. Ask only what stops the work and only they know, gathered in one card.
- One work stuck: go on with the others.
- Three refused versions: the program stops the polishing. Show it with what remains, honestly.
- No claims in it and not a sensitive trade: `fact-checker` is not needed. The program knows; do not add him "to be safe". `reviewer` always looks.

## 3. Show
All finished works together, at least 2 days before the first hour; an urgent one alone. For each: the file, the caption, the hour, one line on why. Ready means `check` and the judges passed: never show earlier.
Collect their notes in one go, then sort:
| Note | Does |
|---|---|
| a fault (wrong price, cut letter) | repaired, whatever the round |
| a taste ("ما حبيت اللون") | `creative` or `producer`, once; lasting: `brand.md` |
| a new idea | next week's bank (`idea add`), this work continues |
| against the goal or our numbers | say so in one sentence, they decide |

`approve publish <brand> --work a --work b --words "..."`. A yes to some is recorded for those only. Silence is never a yes.

## 4. Go out
- Account connected: `python tools/instagram.py due <brand>` publishes what is approved and due. Instagram keeps no calendar for us: something must run this at the hour, on a computer that is on.
- Not connected: `kit`, handed over before the hour with one line on what to press; then `work posted ... --url`.
- More than 3 hours late: not published, a new hour is chosen. Sad news that day: `plan add` with another hour, and tell them.

**Alarm.** After the first approved plan, offer once: a scheduled task in this folder at the posting hours. Only on their yes. Its text starts with `[موعد تلقائي]`, so it is never taken for the owner's words:
`[موعد تلقائي] براند: <الاسم>. شغّل instagram.py due، ثم اقرأ الأرقام المستحقة، ثم أكمل ما يقوله status. لا موافقات ولا صرف. اكتب لصاحب الوكالة فقط إذا نُشر شيء أو احتجنا قراره.`
In such a run nobody answers: do what is approved, leave the questions for them.

## 5. Learn
24 hours and 7 days: `learn`. `status` says when the calendar is about to end: the next plan starts from the last report.

Where this comes from: `سجل الأدلة.md`, part 33.
