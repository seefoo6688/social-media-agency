---
name: directions
description: "Chooses the look with the owner before production (saved template, their sample, or new directions). Use for a brand's first work, a new look, or a work outside the week's plan."
---

# Choose the look together

A look the owner likes and that suits the business. They judge by eye, so show pictures, not descriptions.

A work inside an approved week's plan does not stop here: `creative` picks its look from what the owner already chose (skill `week`).

**Start:** `python tools/agency.py template list <brand>`.
- Template exists: ask same, adjust, or new? Same: `agency.py template use <brand> --name "..." --work <work>`, then record their yes as below (`choose --shown "القالب"`); `creative` goes straight to the script. Adjust or new: `creative`.
- Owner sent a sample: give `creative` what they liked (feeling, texture, rhythm), not the piece to copy.
- Neither: `creative` proposes from the business, `agency.py advise`, science and imagination.

**Make them**
1. `creative` writes one card per direction in `directions/`.
2. `producer` makes the key picture of each, a prototype from the image model where it fits the look, words in code (plus sound or a short scene if the idea depends on it), beside its card with the same name, all with the same care: an unfinished one loses for its finish, not for its idea.
3. Put them side by side in black and white. Alike? Back to `creative`: what happens must differ, not the colour.
4. First work of a brand, or big work: `creative` looks at the samples once and says what betrays the idea. Continue the same creative rather than starting a new one.

**Choose**
1. Before showing: `agency.py choose <brand> <work> --shown "أ|ب|ج" --suggest "ب" --why "..." --basis "أرقامنا|دراسة|نوع البزنس|إحساس" --sure 60`, so the reason cannot become an afterthought.
2. Ask with a card: your pick, why, how sure, and in one plain sentence what it will be (ريل، كاروسيل...) and why that suits this idea.
3. Their words: `agency.py approve look <brand> --work <work> --words "..." --picked "ب"`. Name its picture `picked...`. They may mix two: say so in `--picked`. The picked one has another form: add `--kind <form> --style <way>`.
4. They reject all: ask what they disliked, record it with `--answer no`. It reaches `creative`, who starts again; script and look written for the refused one no longer count. The idea itself refused: `agency.py idea drop`, then `idea take <brand> <number> --work <work>` for another.

**After the choice**
1. `creative` writes `script.md`, `look.json`, the caption, and the claims (`fact add`); `agency.py work look` links results to vibe, colour and sound.
2. New words, names or prices the owner has not seen: read them the script in short before production.
3. Liked: `agency.py template save <brand> --name "memorable name" --work <work>`. A template keeps identity; story, scene and motion stay free. Never leave the brand identity unless the owner asks.
