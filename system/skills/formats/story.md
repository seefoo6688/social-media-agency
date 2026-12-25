# Story

A short talk with people who already know us, gone in a day. Its job is closeness, answers and sales to the near ones, not new people. It is watched with less attention and the brand is remembered less [S: two experiments], so an important message also lives in a reel or a post.

## Workflow
| Step | Who | Leaves | Go on when |
|---|---|---|---|
| 1 What is true **today**, and the one action | manager with the owner | `brief.md` | the owner's side will be there for replies that day |
| 2 Look | saved template, or directions for a big one | approval | |
| 3 Frames and stickers | `creative` | `script.md`, and `on_phone` in `post.json` | the action comes before people tire, not on the last frame |
| 4 Facts, prices, dates | `fact-checker` | `facts.csv` | still true at the hour it goes out |
| 5 Frames | `producer` | `out/01`, `02`... | the sticker's place is empty and reachable |
| 6 Check, owner; the owner posts by phone with the kit | as always | posted at its hour | |
| 7 Same day, near hour 20: the numbers | manager | numbers, answers without names in `comments.txt` | |
| 8 Read | `analyst` | words worth keeping go to `studies/كلام-الزبائن.md`: next ideas start there | |

## Write
Table in `script.md`:
```
| اللوحة | صورة أو فيديو، وكم ثانية | ماذا نرى | الكلمات | ما يضاف من الهاتف (تصويت، سؤال، رابط، أغنية) |
|---|---|---|---|---|
```
- **First frame:** something happening now, best with a face or a hand. Most exits are there (about 24%, falling to 12% by the fifteenth) [S: Socialinsider, brand accounts, 2025].
- **Shape to start from:** opening → one or two frames of the real thing → the action → the answer, or what comes tomorrow. 3 to 5 frames; over about seven a day, fewer reach the end [S: Buffer, 15,000 stories of 200 brands, 2018].
- People say they prefer a short tale mixing photo, video and words (35%) over a quiz or poll alone (15%) [S: survey of 350, stated not observed]. So the question lives **inside** a small story.
- A few words a frame, said to one person. Plain is fine, careless is not.
- Never repost our own post bare: say what happened in its comments, or why it matters today.

**The sticker is chosen by what we want:**
| We want | Sticker |
|---|---|
| many easy answers | تصويت, two choices both honest |
| people's own words: fears, ideas, questions | صندوق أسئلة |
| to correct a common mistake | اختبار, explanation on the next frame |
| to send them somewhere real | رابط |
| a true date they can be reminded of | عد تنازلي |
| people making their own | دورك |

A question is answered with a thumb: "أي لون تلبسه للعيد؟" not "ما رأيكم بخدماتنا؟". Write what we will do with the answers. Whoever answers gets a reply from the owner; we never message someone who did not speak first.

| Way | Build |
|---|---|
| `تفاعل` | the question at once → vote or guess → the answer later or tomorrow |
| `جواب` | question box today → the most repeated real questions tomorrow, one a frame |
| `كواليس` | what is happening now, from the owner's phone, unpolished |
| `عرض` | the problem or moment → the thing, how much, until when (true) → proof → link or "اكتب لنا" |
| `زبون` | their message or picture, with permission, name hidden unless they agree |
| `قصة`، `موقف` | three frames: moment → trouble → turn. Longer: a reel |

## Make
- 1080×1920. Image, or video up to 60 seconds, each file one frame.
- Nothing important in the top 14% or the bottom 20%; an empty place for the sticker near the middle.
- Stickers, links and songs cannot be added by our connection. Write them exactly in `on_phone` (frame, sticker, words, choices); they reach the owner with the kit.
- No caption. Images were tapped past more than video [S: same data as the exits]: move what is worth moving.

## Check
First frame alone: a reason to stay? · one action, before the end, reachable by thumb · nothing under the app's own bars · true at the hour it goes out · `on_phone` complete, so the owner invents nothing.

## Judge
Once, near hour 20: Meta gives a story's numbers for one day only. `agency.py numbers <brand> <work> --views (first frame) --last-views (last frame) --replies ... --messages ... --orders ...`.
Reached the end = last ÷ first. Answered = replies ÷ people. Compare only with our own stories.
