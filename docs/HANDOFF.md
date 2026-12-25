# Handoff

For the next engineer, human or AI. State on 25 December 2026. `CLAUDE.md` has the map and the working rules; this file has what you cannot see in the code: where the work stands, what the owner decided and why, and what is open.

## The product in five lines
An agency inside Claude Code. The owner runs a command in any project, and that project becomes one brand with a manager (the conversation itself) and seven experts: researcher, creative, fact-checker, producer, reviewer, analyst, ads.
The owner approves twice a week: the week's plan, then the finished works. Money is always a separate yes. Between those the team works and judges alone.
The program (`system/tools`, Python and SQLite) keeps memory, numbers and approvals, says whose turn it is, and hands each expert a small bag with only what changes its decision.
A hook (`guard.py`) records the owner's real words, so nobody can approve in their name, and it stops production, spending and cross-brand mistakes.
Content is made in code: HTML pages filmed with HyperFrames and Playwright, sound and assembly with FFmpeg.

## Where it stands
| Part | State |
|---|---|
| Experts, skills, program, hook | written; `python tests/run.py` passes |
| Whole road on a brand | only on invented brands in throwaway folders. **No real brand yet** |
| Instagram (`instagram.py`) | written and tested with fake answers. Never connected to a real account |
| Installing in another project | **not built.** The owner asked to wait |
| Long video, stories, voice-over inside a film | written as method, not tried in full |

Passing tests means the rules of the program hold. It says nothing about whether the content is good; only the owner has judged that, see "Taste".

## Run it
```
python tests/run.py                  all tests; half a minute when the machine is free, two minutes when busy
python tests/run.py week facts       some groups
```
Try a command by hand on a throwaway brand:
```powershell
$env:AGENCY_HOME = "$env:TEMP\brand-try"
python system/tools/agency.py brand new "Test" --kind "cafe"
python system/tools/agency.py status
```
Without `AGENCY_HOME` the program writes a `data` folder inside `system/`. If you see one there, delete it: the product holds no data.

**Needs:** Windows (the only system it was run on), Python 3.14, FFmpeg, ImageMagick (`magick`), and for Python: `numpy scipy pillow requests pypdf playwright`, then `playwright install chromium`.
**For production, not for the tests:**
- `agency-kit` in the user's home folder. This repository has its code; fonts, pictures, recordings, models and binaries are not here. Downloads and checksums: `agency-kit/downloads-manifest.txt`. Then `npm install` in it.
- The global skills `hyperframes` and `earshot`, which the skill `studio` leans on.
- `picture.py` draws through the owner's own Pi program and image server. On another machine it needs another provider.
- `sound.py` fetches recordings from open libraries. The sound files themselves are not here, only their list and licences in `system/sounds`.

**Not in this repository, on purpose:** `data/` (the owner's words, numbers and keys), `samples/` (trial works), and all pictures, films, sounds and fonts. One of them is used by an agent file: `system/skills/create/six-worlds.png`.

## Decided by the owner
Do not reopen these without them.
1. **Fishing, not customer care.** The system attracts people and grows the page. Never write or plan replies to customers. Reading comments to learn stays.
2. **Two approvals a week, plus money.** They found many small stops bureaucratic. No new gate for a rare case unless a real run showed the fault.
3. **One project is one brand.** This folder is only the workshop.
4. **The idea picks the form** (reel, carousel, story, image, video), and each form has its own complete workflow in the skill `formats`. Never reel by default.
5. **Knowledge, not orders.** The constitution informs. Fixed stages and rigid rules were refused because they kill ideas.
6. **Science decides.** A popular open source project is something to look at, never proof.
7. **Research fits the subject.** Ads are studied when something is sold; the kind of information picks the source.
8. **Code first.** A tool enters only when it beats code. Blender is excluded; 3D is three.js. Image models are allowed: some pictures are rebuilt in code, many are cut out and placed.
9. **Models:** experts on Sonnet, only `creative` on Opus. Keep Opus use low.
10. **Voice is chosen per brand.** No default voice. Check the ElevenLabs licence of the current plan before anything is published with it.

## Taste, learned from refusals
- Two early reels passed every tool check and were refused: uncomfortable cuts, unclear meaning, no soul, reality imitated with simple shapes. **Never present a passed check as quality.**
- Four directions with the same scene in other colours were refused. Directions differ in idea, medium, camera and people.
- Movement made by swapping poses, and then by loose springs, was refused. They want weight, one cause, smoothness, and real recorded sounds.
- They like: plan, one master picture, divide it, decide each part, move, compare.

## Open work, in the order that makes sense
1. **Install as one command.** The name is not decided (`/setup studio` was an example). To solve:
   - agents and skills say `python tools/agency.py`; from another project that path does not exist. A Claude Code plugin can put a command on the PATH;
   - `system/hooks.json` points to `${CLAUDE_PROJECT_DIR}/tools/guard.py`; a plugin has its own root variable;
   - `guard.homes()` recognises a brand's home by `tools/agency.py` beside `brands/`. When the two live apart it finds nothing, and the brand and production checks silently stop. **Fix this with the install, and test it;**
   - `HOME` should be the open project, one brand, without `brands/<name>/`;
   - general lessons should be shared between projects; today they are written under `HOME/lessons`;
   - `system/instructions.md` must reach every agent of a brand project.
2. **First real brand,** start to finish. It will teach more than any further polishing.
3. **Instagram on a real account.** The owner writes the key by hand in `data/secrets.env`; nobody reads that file, and the hook enforces it.
4. **Voice-over** in the film workflow.
5. **Physics base.** Proposed, **waiting for the owner's yes, nothing built:** a scene sheet with real units, a ready solver (Newton), an exam on the simulation's numbers before drawing, then drawing. Hand-written rope and cloth solvers failed in trials.
6. **`agency-kit` lives twice:** the working copy in the user's home folder, and the code here. After changing one, copy it to the other. The install should end this.

## Traps
- `core.HOME` changes while running (tests move it). Read it as `core.HOME`; never `from core import HOME`.
- Arabic headings, column names and command values are read by the code. Search before renaming one: `agency.py doc "أين تعمل"` finds a heading by its words.
- The hook reads the text of a command, so a test command that contains the words of an ad launch is blocked. Put such text in a file under `tests/`.
- If the path of `guard.py` in `.claude/settings.json` breaks, every tool call is blocked. Copy first, change the setting, check, then remove the old file.
- Never forge an owner approval, not even in a drill. Approval paths are covered in `tests/`.
- Do not store what the owner decides only in an assistant's memory. Brand projects never see it; write it into `system/`.

## Working with the owner
They speak everyday Arabic and are neither a marketer nor a programmer. Give one recommendation and its reason, not a list. Say what is not tested. Show a simple model before big work, and ask before anything that costs money or goes public.
