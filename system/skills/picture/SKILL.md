---
name: picture
description: "How to use OpenAI's image model (through the owner's Pi) in any work: a fast prototype of the whole frame, then deciding for each thing in it whether it stays a picture, is cut out and placed, gets poses, turns in 3D, or is rebuilt in code. Characters, small objects, stickers, textures, backgrounds, covers, storyboards, professional prompts. Use when planning or making any image, carousel, story, reel or video, and for direction samples."
---

# Picture

See it first, then build it. The model gives a finished-looking frame in under a minute, so composition, light, character and material are judged before any code. Then each thing in the frame takes the cheapest road that still does its job.

```
python tools/picture.py --prompt "..." --out <work>/project/assets/<name>.png [--size 1024x1280] [--from a.png ...] [--cut]
python tools/picture.py --split <sheet.png> --out <folder>     # each thing on a --cut sheet becomes its own file
```
Sizes: 1024x1280 post, 1024x1536 tall, 1536x1024 wide, 1024x1024. `--cut`: transparent background. It runs on the owner's account: decide the shot, one picture, look, one correction. Three misses: the prompt or the idea is wrong, not the luck. Several at once: start them a few seconds apart.

## The road (the owner approved it)
| Step | Leaves | Go on when |
|---|---|---|
| 0 Think | `plan.md`: each second, its cause, its sound, what will move | one thought at a time, every movement has a cause |
| 1 Master picture | one frame of the whole | strong as a still |
| 2 Divide | sides, face, hands, things, background: each its own picture, all `--from` the master | `tools/views.py` passes, same light and hand |
| 3 Decide | for each thing: picture, cut-out, joints, 3D, code | the simplest that does the job |
| 4 Hardest two seconds | only these, moving | they look alive; else change the method now |
| 5 All of it, then real sound | the film | `joints.py` clean, 16 frames in a row clean |
| 6 Beside the master | the same frame, both | as beautiful as the picture was |

A wrong hand is repaired in the hand's picture, not patched in code, and only that piece is made again.

## 0. Think before the prompt
Every picture and every movement starts on paper, in `project/plan.md`: what happens and why, what must be felt, what each thing does, which parts will move and around which joint, what causes what, what is heard. Only then the prompt, always in **English** and as a full professional brief (last part of this file), written from that plan. A prompt written before the plan gives a pretty picture that cannot move.

## 1. Prototype
One picture of the whole frame, with calm space where our words go. For a reel or carousel: the hardest frame first, or a storyboard ("six panels, same character, same light") to judge the story before building it. For directions: one per card, equal care.
Ask of it: does a stranger get the idea with no words? Is the subject clear at phone size? What would I change? A weak prototype is thrown away; that is its use. A drawn, typographic or data idea that code already does well needs none.

## 2. Decide for each thing in it
Take the first line that is true:
| The thing | Road |
|---|---|
| words, numbers, prices, logo, chart, map, screen | **code**, always: the model misspells and invents |
| the brand's real product, shop or people | **their photo**, cut or edited with `--from` |
| does nothing but be there (table, wall, light, food) | **stays in the picture.** Rebuilding it costs hours and looks worse |
| moves, enters, falls, or is used in several places | **cut out**: a sheet of loose things with `--cut`, then `--split` |
| a character who acts | **parts sheet**, then a jointed puppet with weight (below). Swapping whole poses jumps: the owner refused it |
| turns, or the camera goes round it | **side sheet to 3D** (below) |
| changes shape exactly, draws itself, repeats by hundreds, follows a number | **rebuilt in code**, with the picture as the reference |
| smoke, ripples, thread, drops, shadows between pieces | **code** over the picture: they tie the pieces together |

A still post often ends here: the prototype itself, words in code, done. Do not rebuild what nobody will see move.

## 3. Get the pieces, always with `--from` the accepted prototype
- **Empty plate:** "Change: remove (the thing) completely; show what is behind it. Preserve: (everything else by name), light, shadows, colours, camera and framing exactly. No other change."
- **Loose things:** "Sheet of small separate objects in the same style, material and light as the image: ... Each alone, wide empty gaps, nothing touching or cropped, no ground shadow. Transparent background. No text."
- **Character parts:** "Cut-out puppet parts sheet for rigged character animation. The same character: (face, clothes, material, light by name), exactly the same view as in the image. Separate body parts, each alone, complete and unobstructed, same scale, wide empty gaps. TOP ROW: four heads with a short neck stump, identical size and angle, only the expression changes: ... BOTTOM ROW: torso without head, arms or legs, rounded clean shoulders; each arm from rounded shoulder to hand; hips and thighs; each lower leg. Transparent background, no shadow, no text, no labels."
- **Sides** (it turns, walks, or is seen again from elsewhere): one prompt per side gives four similar strangers. So: **all sides in one picture, from the master.** "Professional character model sheet. The one same (character, every garment and feature by name) from the image, standing, neutral. Exactly FOUR views in one row: 1) exact FRONT; 2) exact LEFT PROFILE, nose to the left edge; 3) exact BACK; 4) exact RIGHT PROFILE, nose to the right edge. True orthographic, zero perspective, identical scale: top of head, eyes, chin, shoulders, hems and soles on the same horizontal lines in all four. Wide empty gaps. Flat pure white background, no shadow. Even soft light, identical in every view. No text." `--size 1536x1024`.
  Then `python tools/views.py <sheet> --out <folder>`: compares heights, levels, colours and opposite outlines, and saves each side cut out at one height. First trial: 1% difference. [O] One side fails: make that side again with the good ones as `--from`. What is only on one side (a pocket, a watch) is named in the prompt with its side. Close details (face, hand, cloth) after this, each `--from` its own side.
- **Background:** the empty plate first; depth wanted: far, middle and near as separate pictures (`--cut` for the near ones). It stays a picture; code moves the layers, light and smoke over it.
- **Poses** (stills, carousels, the storyboard of a film): "Exactly four full-body poses in one row, equal scale...", saying what body, eyes and hands do.
- **Layers for depth:** the empty place, then the near things with `--cut`.
- **Second state** (full to empty, day to night): `--from` the first.
- **Texture or pattern:** "seamless flat (clay, paper, brass), even light, no objects"; code puts it inside letters and shapes (`background-clip: text`).

## 4. Put it together
- Same light direction on every piece, one contact shadow under each, same grain and sharpness. A piece sharper than its scene looks stuck on.
- Anchor poses by the point that must not move (seat, feet), measured from the file, not by eye.
- Movement: the next part. Steps of 12 a second only when the idea itself is stop-motion and the owner chose it.
- Words sit on the empty part, not on an edge of the picture. `tools/shoot.py` measures it.
- Still example: `~/agency-kit/examples/clay-post/still.html`.

## 5. Make it move like a real thing
Start from `~/agency-kit/examples/clay-puppet/`: `smooth.html` the world, `smooth.py <folder> <seconds> [frames]` films or gives stills, `joints.py <page> <out.json>` measures, `smix.py` the sound. Take its engine, not its look. The owner refused two versions before it: swapped poses ("no physics"), then springs with shaking ("not comfortable"). [O]
- **Few actions, one at a time:** calm, notice, act, answer, rest. Stillness between them is what makes the action strong. Slower than feels right while building.
- **Flow through poses:** a curve that passes the key poses without stopping (`curve`). Easing in and out at every key makes stop-and-go.
- **One cause:** write the force as one function (`pull`); hand, shoulder, back, head answer it in that order, each 0.03 to 0.1 s later. Never a sine on each joint: that is shaking. Joints that change direction more than 3 times a second look mechanical; `joints.py` counts them.
- **Main joints calm, loose things free:** damping 0.8 to 1 for back, head, arms; 0.15 to 0.4 only for what hangs (legs, hat, belly).
- **Soft bodies:** a part bends as a mesh between two bones (`skin`, `bl`): spine, elbow, ankle, hat. Rigid cut-outs turning on pins look like paper.
- **Rhythm from life:** a laugh pulses at the syllables of the real recording, growing weaker; steps and breath the same way.
- **The rest is simulated:** thread, fish, water, drops, smoke, 240 steps a second, fixed seed. Something whirls or flies off: speed limit and damping.
- **Eyes lead:** eyes, then head, then body. A blink hides a change of eyes. Never quite still: slow breath.
- **60 pictures a second**, each the average of its 4 moments.
- **Nothing leaves the frame** by accident: look at hands at the widest gesture.
- Look at 16 frames in a row around the strongest second. How it feels at speed is the owner's to say: ask.
- **When code is not enough** (a real person walking, hair, cloth, a crowd): film it with a phone, or an image-to-video model that starts from our picture. Such a model costs money or a large download: ask the owner first.

## What else it gives us
Reel covers and highlight covers in one family; a recurring character for the brand; stickers for stories; one wide scene cut across a carousel's cards; an object made of the subject's own material; an icon set in one hand; a metaphor that cannot be photographed; the same scene in another season. What the brand will use again (character sheet, poses, things, textures, and the prompt that made them) is kept in `brands/<brand>/assets/library/`: it appears in the bag, and the page gets a face people recognise.
A page where everything is this same clay-and-soft-light look becomes a machine's page. The look comes from the brand and the idea; the model can do ink, collage, woodcut, old print, photograph.

## The prompt: brief a photographer or illustrator, in English
Use and medium → place → subject → details → light → camera → where it stays empty → what must not appear.
- **Facts, not praise.** "Stunning, cinematic, 8K" is noise. "One low window on the left, tea stain on the saucer, worn table edge" can be drawn.
- **Subject:** exact shape, material, colour, age, size against its neighbour. Local things by name and by look ("istikan: small waisted tulip-shaped tea glass").
- **Light:** where from, hard or soft, colour, what it does to this material.
- **Camera:** distance, height, lens feeling, what is out of focus.
- **Room for our words:** "calm empty upper left third".
- **One flaw** keeps it from looking made: a crumb, a fingerprint, uneven steam.
- **End with the noes:** no text, no letters, no logo, no extra objects.
- Editing: "Change: ... Preserve: ..." with the full list every time; details drift. What must stay exact is laid back over it from the original in code.

Look at the result large: hands, letters, impossible joints, a foreign look where Iraq was asked, a landmark that does not exist.

## Side sheet to 3D
"Product turnaround reference sheet for 3D modelling. One single object: (exact description). Exactly three views of the SAME object in one row, equal scale, same baseline, wide gaps: exact side, exact front, exact back. True orthographic, camera at mid height, zero perspective. Flat pure white background, no floor, no shadow. Even soft light from all sides, no strong highlights. Crisp edges. No text, no lines." `--size 1536x1024`. Heights must match across the views before building.
Build: `~/agency-kit/examples/turntable/` (`build.py` measures, `view.html` shows, `film.py <folder>` films). As it stands: a round body with parts on its sides (cup, pot, bottle, lamp). A box: one picture for each face. Weak from straight behind a handle. [O] Cloth, plants, people: poses or layers instead. Glass needs traced light, about 35 seconds a frame: stills only. [O]

## Honest
- Never an invented product, portion, shop, customer, result or before-and-after shown as the brand's.
- Real people and historical events are not painted as photographs.
- `media.csv`: source "OpenAI gpt-image, Pi", licence "مصنوعة لنا"; looks real: `looks_real_and_made_by_ai` and `ai_label` true.
