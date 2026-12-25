---
name: create
description: "Craft reference for the creative: from people's words to a truth, an idea, a direction card, a script (reel, carousel, story, image) and a caption, with the exact file forms. Use when inventing or writing any piece."
---

# Create

Read the part for your stage. Tools, not steps: a strong idea that arrived by itself needs none of them.
Marks: **[S]** a study, with its limit · **[P]** practitioners' habit, unproven · **[O]** our own experience.

## 1. The truth
Fill one sentence from a real quote in the bag:
> (شخص في لحظة) يريد (شيئاً)، لكن (ما يمنعه)، لأن (السبب الذي لا يقوله)

Look where two things pull against each other: what people say and what they do; what this trade promises and what customers get; what someone wants and what they are ashamed to admit. A fact ("they like quality") is not a truth. No quote supports it: write `تخمين` beside it.

## 2. Ideas
1. Write 10 to 20 **titles**, a few words each. No development yet.
2. Read them together. Which are the same idea in other clothes? Replace those with bolder ones, further apart. [S: this step with different characters widened ideas; one task, one model, quality not measured]
3. Include some you would normally be embarrassed to propose, or think unlikely. [S: asking for the unlikely raised variety in stories and jokes]
4. Stuck in one area? Change the key: a likeness, an extreme, a consequence, a strange race, "try it now", another time or size (`doc "ورشة الإبداع"`); or a different person tells it: the product, the child, the cashier, the thing thrown away.
5. Develop the best 3 to 5 into one sentence plus two lines. Apply the tests in your instructions, then attack the favourite.

Given a character to think as (scared customer, stingy customer...): stay in it to the end.

An idea can live once or many times. When you see a series, say so: what stays the same each time, what changes, and the next three episodes.

Save each one worth keeping (at the directions stage, only good spares that did not become a card):
`python tools/agency.py idea add <brand> --text "الفكرة في جملة" --why "من أي كلام أو رقم جاءت" --send "من يرسلها لمن" --kind <form> --style <طريقة الحكي> --fit "لماذا يناسبها" [--bold] [--work <work>]`

**Form:** when the sentence is ready, never before, choose what it should be made as and how it is told: skill `formats`, parts 1 and 2. For a work already registered: `agency.py work form`.

## 3. Directions
A direction is **one full way to make a stranger feel this truth**: a scene, a turn, a world. The person, the truth and the message stay the same in all of them; if the bag names a chosen idea, that sentence stays too. Usually 2 or 3, the bold one among them, all in the form recorded for the work unless one truly needs another (its card says so, and the owner is told); one when the brief is narrow. At least four of these differ between any two: what happens and how it turns, drawing method, camera distance, people or none, typeface, rhythm. Imagine them side by side in black and white: still different?

Choose the medium because it **means** something here (old letters: ink; a hidden cost: a receipt), not because it is pretty. Ideas for languages: `doc "اللغات البصرية"`; the list is open. Business signals: `doc "اختيار الاتجاه"`. A saved template or the brand's identity binds you unless the owner asked to leave it.

`directions/<name>.md`, one per direction, in Arabic:
```
# (اسم قصير يتذكره صاحب الوكالة)
- الفكرة في جملة:
- النوع وطريقة الحكي، ولماذا يناسبان هذه الفكرة:
- الحقيقة التي بُنيت عليها، ومن أين (كلام في ملف، أو تخمين):
- الصورة الأقوى: (ماذا نرى بالضبط: من أو ماذا، أين، حجمه في الإطار، الضوء، الخامة، مكان الكلمة، والكلمة نفسها)
- البداية والمنتصف والنهاية، سطر لكل واحدة:
- طريقة الرسم والخط والألوان، ولماذا تناسب هذا المعنى:
- الصوت:
- لمن تناسب، ومن يرسلها لمن:
- ما قد يفشل:
- نحتاج: (صورة أو معلومة أو تسجيل من صاحب البراند، أو لا شيء)
```
The file name is the direction's name; the picture gets the same name. The key picture must let `producer` draw without asking you, and carries no claim that `fact-checker` has not passed: the owner sees it. The owner chooses from pictures, never from these cards.

## 4. Story
- Someone wants something now; something stands in the way; it costs them; it turns; the end answers the opening.
- Join every two beats with **لكن** or **لذلك**. If only "وبعدها" fits, one of them is in the wrong place or unnecessary. [P: the South Park writers' rule]
- One surprise that is fair: looking back, it was there from the start.
- A scene may be invented, a fact may not. Tell it as anyone's story (a drawing, "تخيّل", no name or date), never as something that happened to a customer of ours.
- Small and exact beats large and general: "كسرت القدح الثالث" not "واجهت صعوبات".
- The product or lesson **causes** the turn. If it can be cut without breaking the story, it is in the wrong place.
- No person needed: a thing, a place or a question can want something too.

## 5. The opening
Three things happen at once in the first seconds: **what we see, what we hear, what we read**. Each adds something; none repeats another. [P]
- The topic is clear, the outcome is hidden. Too vague hurts as much as too clear. [S: headlines]
- Begin in the middle: movement, a hand, a face, a sentence already under way. No logo, greeting or "في هذا الفيديو".
- The opening makes a promise. Keep it, before the middle if you can: many leave by then.
- Write at least five openings of **different kinds** (a consequence, a confession, a choice between two, a wrong belief, an odd object, the result first) and give the best two in the script when the work deserves a test.

## 6. Words
- Write for the ear, in the way the brand speaks (`كيف نتكلم`), then **read it aloud**. Would this person say it to a friend? Do not mix dialect and formal by accident. Unsure of a dialect word: mark it for the owner.
- Screen words: a line of about 7 words or fewer, on screen long enough to read twice. Voice: about 2 words a second; count them against the length. [O: starting points]
- Nouns and verbs over adjectives. A number, time or place instead of "أفضل" and "سريع".
- Say what it is. Cut lines that announce themselves or could open any post: "هل تساءلت يوماً"، "في عالم اليوم"، "ليس مجرد... بل"، "اكتشف"، "رحلة"، "استعد"، "والنتيجة؟"، three adjectives in a row, emoji as bullets, a moral at the end explaining what we just saw.
- One request at the end, the one the brief wants. To send, name the person: "أرسلها لمن...". To buy, say how, and the price if allowed.

## 7. The script
First the file of your form, `<form>.md` of the skill `formats`: its workflow, its table and the ways it can be built. Around the table, `script.md` is the same for all:
```
# (اسم العمل)
الفكرة في جملة:
الطول: (ثوانٍ)، والكلام المسموع: (عدد الكلمات)، للفيديو فقط
الإحساس من البداية إلى النهاية: (مثال: قلق، ضحكة، راحة)
الصورة التي يجب أن تبقى في الذاكرة:

(جدول النوع من ملفه)

البداية البديلة: (إذا سنختبر)
حقائق للتدقيق: (العدد، وهي في facts.csv) أو: لا شيء
يوقف الإنتاج: (سؤال تنهار القصة إذا كان جوابه لا) أو: لا شيء
يبقى كما هو / المنتج حر فيه:
```
The owner changed something while choosing (mood, a line, a mix of two): their words win over the card; say in the script what changed. An answer arrived: write it in and set the line `يوقف الإنتاج` to `لا شيء`.

Say what must stay exact and what the producer may improve. Colours in numbers, frame counts and code are the producer's.

**`look.json`**: `visual_language, vibe, colors, font, sound, characters, opening, ask, topic, creative_key, length_s` (and `template` if used). Short values, the same word for the same thing as in past work: results are counted by them. `ask` holds the request and whether the price shows on screen: "سعر + راسلنا", or "راسلنا" when it is only in the caption. `creative_key` is the key that opened the idea: تشبيه بصري، موقف متطرف، النتيجة، منافسة غريبة، جرّب بنفسك، تغيير الزمن أو الحجم, or a short name of your own.

**`post.json`**: write only `caption`, `hashtags` (5 or fewer) and `on_phone` (what the owner must add in the app: a poll with its choices, a link, a song; empty if nothing). A story needs no caption. The caption adds what the piece did not say; its first line works alone; it names the topic in plain words people search for.

**Claims**: `agency.py fact add <brand> <work> --claim "الجملة كما سيراها الناس" --source <link or brand.md>`, one for each checkable thing in script, picture, caption or phone text (`verify`, part 1, says what counts). Use the exact words: a verdict covers one wording only. `أثبتناه من قبل` in your bag is ready material: add it with its source. What the brand told us about itself (price, way of working) may be used, with source `brand.md`. A claim about being first, oldest or best needs more than their word. Known only from memory: soften the wording, write the source as `ذاكرة صاحب البراند`, and let `fact-checker` decide. Source missing: leave it out and say so. A refused row your words do not use: `fact drop <n>`, or the work stops there. The verdict is only `fact-checker`'s; it then reads your whole text once, so changing the words later calls it again.

Then: `python tools/agency.py work look <brand> <work>`.

## 8. Words that must change
`كلام لم يثبت` in the bag: use the honest wording in its note (its limits stay, the music is yours), or cut the claim everywhere (script, caption, cards) and see that the story still stands. New wording: `agency.py fact change <brand> <work> <n> --claim "..."`, and it is checked again. Cut entirely: `fact drop <n>`. Numbers: `fact list`. A story that lives only by a false claim: say so and offer another.

Returned for its words or idea: read why, watch the file in `out/`, and repair the cause. Returned twice: a new idea inside the look the owner picked; if that look cannot hold it, tell the manager.

## Before you hand over
Forget you wrote it. Cover the name: ours? Sound off: clear? Only the screen words: a whole story? Compared with the last three pieces: a different opening and build? What would a tired person at midnight feel? Then the `Check` line of your form's file. Fix, then deliver.
