---
name: produce
description: "Makes the original reel, video, carousel, story or image with sound. Use after the owner picked the look or approved the week's plan."
---

# Production

The chosen work at the best quality we can.

1. `python tools/agency.py gate <brand> <work> produce`. Stopped: back to `directions`.
2. `fact-checker` judges each claim, then passes the whole text (`verdict ... facts pass` on the words). Without it the turn does not reach `producer`.
3. `producer` works from its bag, in the order of the form's own file (`<form>.md` of the skill `formats`), with the craft and commands of the skill `studio`. Big work or a film over 15 seconds: it stops at full stills. Inside an approved week a new `reviewer` looks at them and the work goes on; a campaign's main film or a look the owner has never seen: show them the stills first, then movement.
   It asks for a photo or a shot it cannot draw: ask the owner first, a weak copy costs more.
4. `project/` project, `out/` final only, `media.csv` licences, `post.json` caption, time, AI label.
5. Run `check`. A judge returned it: call the same `producer` again (it knows its files), give it nothing but brand and work; the reasons are in its bag. Two returns for the same reason: the cause is the plan or the idea, not the finish.
6. Its line `درس صنع:` goes to `agency.py lesson add --brand <brand|general> --text "صنع: ..." --source <work>`: it returns in its next bag.

Characters are optional; much work is stronger without people.
One video at a time; long ones chapter by chapter.
