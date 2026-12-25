---
name: check
description: "Checks the final work (automatic, fact-checker, reviewer) before the owner sees it. Use on every file in out/."
---

# Check

No error that was ours to catch.

1. `python tools/agency.py check <brand> <work>`: size and encoding Instagram accepts, sound, black frames, licences, logo, label, facts, and the measured faults of the words. Open the sheets it makes in `review/`: phone size, moments, both sides of each cut, what the app covers.
2. `fact-checker` and `reviewer` in parallel (`status` does not name `fact-checker` when the work claims nothing), each alone, given only brand and work. **A new `reviewer` for every version**: whoever saw the last one no longer sees it as a stranger. The program gives it the pictures first, and the words after it wrote what it saw.
   Read that sentence too: where it differs from the idea, the picture is not clear, even if it passed.
3. `producer` fixes; any file change cancels verdicts, so check again. Returned twice: change the idea. After three refused versions the program stops the polishing: show the owner what remains, honestly, and let them decide. A wrong fact or a technical fault never passes this way. After the fact-checker judges, run `check` once more: it reads the facts table, and stops at a claim without its proving sentence or past its last day.
4. `agency.py predict <brand> <work> --at-least 1.5 --chance 30 --why "..."`.
5. Show the owner and ask: with the rest of the week (skill `week`), or alone if its hour is near.

Passing step 1 means "no technical faults", not "beautiful". The reviewer's grade is a careful eye, not a forecast: never tell the owner it will spread. It said "سليم لكنه عادي": tell the owner exactly that, with your advice.
The owner refuses what the reviewer passed: record their words (`approve publish --answer no`); they return to the next reviewer.
