---
name: studio
description: "Production craft reference for the producer: planning a look, drawing in code, Arabic type, stills, motion, sound, looking at the result, exact commands and known traps. Use while making or repairing any image, carousel, story, reel or video."
---

# Studio

Marks: [S] study or official page, [P] practice of professionals, [O] our own trial. Details in `سجل الأدلة.md`, part 29. The form's own file (`formats/<form>.md`) says what this kind of work needs; this file says how to make it well.

## 1. Plan (`project/plan.md`, half a page; for samples a few lines in `directions/src/`)
```
Remember:   the one picture that stays
World:      place, hour, materials, taken from the subject
Light:      where from, how hard, colour of the shadows
Colours:    ground, main, dark, one accent and the only thing allowed to wear it (hex)
Letters:    display face and size, reading face and size
Method:     how it is drawn (paper, ink, pixels, 3D, type alone...) and how that thing moves
Shots:      number · what happens · words exactly as in script.md · sound · what leads to the next
Not this:   the look I would have made by default, and what the last three works did
```
Default looks of generated work, each a tell when the subject did not ask for it: cream paper with an old serif and a clay accent; near-black with one bright accent or a glow; purple gradients; three equal rounded cards; small label over every title; 01/02/03 on what is not a sequence; floating particles; everything centred; everything fading upwards. [P: Anthropic's design guide, 2026; HyperFrames] And strong saturated colour made people suspect AI; ads that looked made by AI lost their advantage in clicks. [S: 2025, display ads, not Instagram]

Do not add detail to look rich. Likes were highest at a middle amount of colour, light and edges, not at the least or the most. [S: 2022, correlation]

## 2. Draw
A scene, character or object: prototype and pieces first (skill `picture`). What follows is for what code draws itself, and for judging both.
- **Subject large.** At least 40% of the frame's height or width, or it leaves. A small thing in a big empty frame is not calm, it is unfinished, unless emptiness is the idea.
- **Silhouette first.** Fill it black: still recognisable? Only then details.
- **One light, three tones** (lit, body, shadow) on every form, and a contact shadow where it touches a surface. Without it things float.
- **Three depths** in a scene: something near, the subject, something far; far things lose contrast.
- **Values before colours.** Look at the grey row of the sheet: does the subject separate from its ground?
- **Hand, not ruler:** lines of different weight, edges that differ. Repeated objects vary in size, turn and age. Ten identical boxes made our 3D city look primitive. [O]
- **People:** only the character system (`~/agency-kit/characters/README.md`), after its `check.js` and a close look at every face and hand. [O]
- **Imitated reality looks cheap in code:** food, skin, glass, a real place. The owner's photo first (cut out with `agency-kit/scripts/cutout.cjs`), then a made photograph (skill `picture`), or a drawn language that does not pretend.
- **A chart is computed from its numbers,** never placed by eye; its axis starts at zero.

## 3. Arabic letters
- Font file inside the project with `@font-face` (`~/agency-kit/fonts`, all with licences). A name alone may silently give the machine's font.
- `direction: rtl`. **Letter spacing 0, always**: Arabic is stretched inside the word, not by gaps. [S: W3C] Move whole words or lines, never letters.
- Line height 1.35 to 1.6 for reading, 1.15 to 1.3 for large titles; look for dots and hamzas touching the line above.
- Break lines by meaning, and leave no single word on the last line. `text-wrap: balance`, then your eye.
- On 1080: titles 80 to 160, reading text from 40, nothing under 28. [P]
- One display face with character, one quiet for reading. Weight and size make order, not five colours.
- Numbers: one system in the whole work (3,500 or ٣٬٥٠٠), copied from `script.md`.
- Words on a picture need a calm place in it. Move the picture or the words before adding a dark sheet.

## 4. Stills: image, carousel, story, samples, frames of a film
Write HTML (CSS, SVG, canvas); one page is one image, or many in one file with `data-page` on each. A page that draws itself sets `window.ready` to a promise.
```
python tools/shoot.py <page.html> --kind carousel --out <work>/out          # samples: --out <work>/directions
```
It writes JPEG at the right size, measures (cut, covered, overlapping, faint or split letters, machine font, under the app's buttons) and lays all pages in `review/بحجم الهاتف.jpg`: phone size first, then grey and blurred as a passer-by sees them. Carousel pages touch there, so the seam is visible. Intended: `data-ok="السبب"` on the element.
A sample's page is called like its card and lives with its other sources in `directions/src/`; `directions/` itself holds only cards and their pictures.

## 5. Film
HyperFrames, the installed copy: `DO_NOT_TRACK=1 "$APPDATA/npm/hyperframes" <command>` inside `project/`. Not the launcher named in its skill: that one fetches a new version. **Skip its usage note, account, paid media, storylines and desktop app.** Our idea and script are already chosen.

Read only what the work needs, in `~/.claude/skills/hyperframes/`: `SKILL.md` (Contract) always; `references/motion.md` before moving anything; `references/types/vertical.md` for a reel; `references/spec.md` for turning adjectives into numbers; `references/types/explainer.md` for teaching.

1. `init film --resolution portrait --skip-skills --non-interactive`, 30 frames a second.
2. Stills first: build each shot at its strongest moment, `snapshot --at 1.2,4,7.5`, look. Big work: hand these stills to the manager before any movement, and stop.
3. Movement from what the thing is: paper is cut and lifted, ink is drawn, a door opens. One main move at a time; the rest is still.
4. Reading time: half a second plus a third of a second a word, words standing still. Last line at least two seconds.
5. `check --safe-zone reels --json`: repair errors, weigh warnings.
6. `render --output ../../out/<name>.mp4 --quality high`. Heavy or long: chapter by chapter. Sound alone changed: replace it with `ffmpeg -c:v copy`.
7. `python tools/shoot.py <work>/out/<name>.mp4 --kind reel --out <work>/review`: moments with their second, both sides of each cut, and what the app covers.

**Count before you render.** Time one finished frame, multiply by all of them, and write it in the plan. Over about ten minutes: change the method first. Render the still parts once and move only what moves (a shadow, a hand, the light) as a flat layer over them; render every second frame of a slow scene; lower samples with denoising. A 17-second table scene at 6 to 10 seconds a frame ate most of an hour before a word was on it. [O]
**Tool by need.** The idea picks it, one main tool a work; plain CSS and SVG first.
| The shot needs | Use |
|---|---|
| words, cards, pictures, timing (most works) | HyperFrames with GSAP |
| a real object, building or machine seen in space | three.js inside HyperFrames; shape and skin from a sheet of its sides (skill `picture`) |
| a real-looking place, food, light, material | pictures in layers, moved by code (skill `picture`) |
| lines that look drawn by hand | rough.js, fixed `seed` |
| a formula, a graph, a step of proof | Manim (skill `manim-video`) |
| the owner's own footage: cut silences, words on speech | auto-editor, whisper large, then HyperFrames |

Not needed: Anime.js, mo.js, Motion Canvas and Remotion do what GSAP and HyperFrames already do. Not Blender: the owner excluded it, its renders take too long. Everything that moves is driven by the frame, never by the clock. A hand 3D cannot make well stays out of the frame: show its shadow or what it did. Our complete example: `agency-kit/examples/baghdad/` (take the technique, not the look).

What looks generated in motion [P]: the same ease and half second on everything, every scene entering the same way, titles that keep drifting after they arrive, slow zoom on everything, breathing and floating.

## 6. Sound
You do not hear. Choose by measure, say so, and let the owner's ear decide.
- Every effect has a cause on screen, and lands on its frame or one after, never before. A simulated film writes its own moments (`cues.json`): place the sound's first hit there, not the start of its file. Few. Repeated sound: two or three different takes.
- Order: words, then the one important effect, then music, then place. Under speech music drops about 12 dB.
- Music has a shape: something changes at the turn. Silence before it is the cheapest strong effect.
- Pick: **real recordings first**: `python tools/sound.py find "water plop" "old man laugh" ...` (Openverse and Freesound, CC0, English words, several names for one sound), then `get <id> ... --out <work>/project/sound`: it writes the licence in `media.csv`. Check them with earshot (`realness` on the folder, `describe`: its names for voices are often wrong). Sounds made by code (`sounds/`, `mcp__earshot__make`) only for interface clicks, abstract movement, or when no recording exists. Then music built in code as in `agency-kit/examples/baghdad/mix.py`. Licensed recordings and songs from the app: `doc "عتاد الصوت"`.
- A phone's speaker has no deep bass: whatever matters must live above 250 Hz. `check` warns when it does not.
- End: `loudnorm` to -14 LUFS, peak under -1, then **`-ar 48000`**: loudnorm leaves a higher rate that Instagram refuses. [O]
- **Voice-over belongs to the brand, never to the agency.** Its voice stands in `brand.md` (`صوت التعليق`). None yet: cast it like an actor from who the listener is and how the brand speaks (age, man or woman, accent, warmth, speed); the first real sentence of the script in three clearly different voices, one of them the owner's or a real person's when possible; the owner chooses by ear and the manager writes it in `brand.md` with its id.
  It is a starting point, not a chain. The delivery changes with each work's feeling (whisper, excitement, a tired sigh, a pause); a story may have several characters; a work whose idea wants another voice takes it, says why, and the owner hears it with the finished work. The same reading every time is a fault.
  Tool: the ElevenLabs connector, `creative_list_voices` (accent), `creative_generate_speech` (`eleven_v4`; feelings in brackets as its `creative_get_model_guide` says), then `creative_get_flow_run_status`. About one credit a letter: settle the words first. Its tools load late: `ToolSearch` "elevenlabs" before saying it is not connected.
  Level each voice (they differ up to 16 dB), transcribe with whisper, compare with the script. [O] In `media.csv`: source ElevenLabs, licence "مجاني" or "مدفوع". **Free plan: samples only**, `check` stops it. It sounds human: `looks_real_and_made_by_ai` and `ai_label` true.
- Keep music alone and the rest alone in `project/`, so one can be changed.

## 7. Look
Judging your own work: refining with a separate critic improved pages by about 4 to 6% in its first round, refining alone by 1.5%, and most of the gain came early. [S: 2026, web pages, scored by a model] Our separate critics are `reviewer` and `fact-checker`; your part is to give them something worth their time.

In this order, opening the pictures at full size too:
1. **Broken?** What `shoot.py`, `check` and the edges of the frame show.
2. **Understood?** The first frame alone, muted, one second. Every object named without explaining. Words covered: does the picture still say it?
3. **Beautiful?** Where does the eye go first, second? Which corner is dead? What looks like the default list in part 1? Beside the owner's picked picture: same level of finish?
4. **Ours?** Beside the last three works in the bag: same identity, another opening and composition?

Write findings as `second or image · where · problem → change`. Repair the largest first, one cause at a time, and shoot again. After a repair, look at its neighbours too.

A judge returned it: go through their list line by line against the new file. Not one line "should be fixed": open it.

## 8. Traps we fell into
- Everything passed the automatic check and the owner called it primitive: check is for faults only.
- An empty screen for more than a second hid between two scenes; nobody saw it until frames were laid side by side.
- Samples drawn as one scene in four colours looked like one design.
- A long title wrapped to a second line and covered what was under it.
- `svgOrigin` in a `dir="rtl"` page threw the map off the screen: write `transform` yourself.
- Cut-out, 3D and rendering at the same time exhaust the memory: one at a time.
More, by tool: `python tools/agency.py doc "أين تعمل"`.
