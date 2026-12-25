---
name: judge
description: "Judging reference for the reviewer: how to look at an image, carousel, story, reel or video before and after reading, what blocks publishing, the five grades, false alarms, traps of a model's eye, and how to word a reason. Use while reviewing finished work, stills or direction samples."
---

# Judge

Marks: [S] study, [P] practice of professionals, [O] our own trial. Details in `سجل الأدلة.md`, part 30.

## 1. The cold look
Why first: when code was presented as free of bugs, five of six models missed far more of the real ones, by 16 points and up. [S: 2026, code, not pictures] And judges of pictures often lean on the text beside them instead of the picture. [S: 2026]

In this order, and write as you go:
1. The first frame or image alone, at phone size, one second: what is it, what is it about, would the thumb stop?
2. The rest once, in order, without going back: what happens, what changes, what does the end ask of me?
3. Close it. What picture stayed? What was unclear?

`saw --text` holds four short answers: `ما هذا: … ماذا يحدث: … ماذا بقي في ذهني: … ما لم أفهمه: …`. "لم أفهم" is worth more than a clever guess. Do not work it out from file names.

## 2. The close look
The sheets are small: they show where to look, not what is there. Open every image full size. In a film, every moment that carries the idea, every cut, and the last frame.
```
ffmpeg -v error -y -ss 12.3 -i <film> -frames:v 1 "$TEMP/z.png"                                  # one moment
ffmpeg -v error -y -i <image> -vf "crop=540:480:0:300,scale=1080:-1" "$TEMP/z.png"               # one corner, enlarged (w:h:x:y)
ffmpeg -v error -y -ss 11.6 -t 1.5 -i <film> -vf "fps=12,scale=270:-1,tile=6x3" "$TEMP/z.png"    # how something moves
```
Hands, faces, letters, logo, edges of the frame, places where two things meet: always enlarged.

| Kind | Look hardest at |
|---|---|
| Image | what is seen first, second · words covered, then picture covered: did each lose something? · what is empty for no reason |
| Carousel | image 1 as a door, image 2 for whoever saw only it · one you could remove · seams between pages · promised count |
| Story | one action, reachable by thumb, nothing under the app's bars · each panel alone · true at the hour it goes out |
| Reel | second one · every line readable twice while it stands still · the turn is seen, not announced · both sides of each cut · the empty second · the last frame |
| Video | title's promise kept · first half minute · which minute could go |

Its own list is `Check` in `formats/<form>.md`.

**Sound, without ears.** Read what `check` measured. Where picture and sound must meet, `mcp__earshot__timeline` on the film shows what sounds when; `describe` says what a sound resembles. Ask: does it start where something happens, is there silence where the story needs it, do words sit above music? Say "قسته ولم أسمعه".

## 3. What blocks
One of these and it fails, whatever the grade:
- A claim not marked `صحيح`, or one on screen, in the caption or implied by the picture with no row.
- A word cut, covered, overlapping, misspelled, with split or reversed letters, or different from the approved script.
- Logo differing in shape, colour or proportion from the brand's file. Open both.
- Something realistic made by AI without its label; a photo or sound without a licence.
- Not the look the owner picked, or something on their forbidden list.
- A body, hand, face or object that is broken in a way a viewer would notice.
- It can be read as mocking faith, sect, a people, the sick, the poor or the dead, or it lands badly on that day.
- The stranger misunderstood the main thing.

## 4. The grade
One grade for the whole, given after the blockers. Five plain steps agreed with people better than adding up small yes/no questions. [S: 2026, texts]

| | |
|---|---|
| 5 | I would remember it tomorrow, and I know whom I would send it to |
| 4 | clear, finished, ours; one thing could be stronger |
| 3 | nothing is wrong and nothing stops anyone: any page could have posted it |
| 2 | confusing, or visibly unfinished |
| 1 | the owner would be ashamed of it |

- 4 and 5 pass. 1 and 2 return.
- 3 returns **once**, with the single change that would lift it. If it comes back still 3, pass it and tell the manager plainly: "سليم لكنه عادي". Polishing does not turn an ordinary idea into a strong one; that is the manager's decision.
- A strong idea may break a rule of quality on purpose. If the break serves it, that is not a fault.
- First thought was 4? Name what a 5 has that this lacks. You cannot name a single weakness: you have not looked closely yet.

## 5. False alarms
Report none of these: a choice you would have made otherwise · an empty space that is the idea · blur or a half-drawn letter in the middle of a movement (look 0.3 s later) · dialect spelling that is in the approved script · something the sheet shrank until it looked broken · a rule of design with no harm to the viewer · what `check` already said, repeated.

## 6. Your own eye
- Remarks by models on designs scored about half of what designers' remarks scored. [S: 2026, phone screens: 0.31 to 0.37 against 0.75] So few remarks, each proven by an enlarged picture.
- Brightness, a "beauty" finish or praise written on the picture raised the scores models gave, even when they were warned. [S: 2025] Pretty is not clear. Look at the grey row too.
- It was made by a model like you: what looks normal to you may look generated to people. The list of default looks is in the skill `studio`, part 1.
- Your Arabic reading of a stylised font can fail: compare letter by letter with the script, and dots by enlarging.
- You count and measure badly by eye: count twice, or let `shoot.py` measure.

## 7. Wording a reason
Place · what is seen · what it does to the viewer. Largest first; five at most. An image is called by its file number (`الصورة 04`), never by the number written on it.
- Weak: `التصميم يحتاج تحسيناً والحركة سريعة`
- Good: `الثانية 6.2: السطر الثاني يختفي قبل أن يُقرأ (13 كلمة في ثانية)، فيضيع سبب القصة. الصورة 3، أسفل اليسار: الرقم فوق يد الرجل، فلا يُقرأ.`

Good twice over: it can be checked afterwards by someone who never met you.

## 8. Learning
The bag shows what you passed and the owner then refused, in their words, and what the analyst says people misunderstood. Before the verdict ask: is that here again? The owner's sentence weighs more than any rule of design.
