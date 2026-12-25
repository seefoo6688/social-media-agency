---
name: analyze
description: "Analysis reference for the analyst: what each Instagram number means and hides, order of work with few posts, diagnosis, account and sales journey, report form. Use for a weekly report, a drop or jump, or explaining why a post worked."
---

# Analyze

Marks: [M] Meta's documentation, [P] practice, [O] our own choice.

## 1. Commands
All run as `python tools/agency.py ...`.

| Need | Command |
|---|---|
| Everything together | `agency.py pack analyst <brand>` |
| What each choice did, by sign | `agency.py advise <brand> --by views` / `open` / `stay` / `send` / `save` / `reply` / `message` / `order` |
| The week | `agency.py report <brand>` |
| Post numbers | `agency.py numbers <brand> <work> --views ... --orders ...` |
| Account numbers for a period | `agency.py account <brand> --days 7 --followers ... --gained ... --viewers ... --visits ... --messages ... --orders ...` |
| Formulas | `agency.py doc 8`, `agency.py calc <name> <numbers>` |

Orders and messages never come from Instagram's connection: ask who answers customers.

**Worth asking the owner for,** by phone screenshot, only when it changes the answer:
- The retention curve of the best and the worst reel: the second where people leave.
- Followers against non-followers, and cities: do viewers live where we deliver?
- Which post brought each buyer: ask the buyer, or a code word in the post.
- How long a message waits for its answer.

## 2. What each number means and hides
| Number | Meaning | Trap |
|---|---|---|
| views | times played or shown [M] | one person counts many times; not reach |
| viewers / reach | people, estimated [M] | use the same one in every comparison |
| skip rate | share of first plays skipped in the first 3 seconds, estimated [M] | opening only; says nothing about the story |
| average watch ÷ length | how much of it they stayed for | short reels always look better: compare near lengths; replays raise it |
| shares ÷ people | worth sending | strongest sign for reaching new people |
| saves ÷ people | worth returning to | natural for lists and how-to, not for jokes |
| comments | what they think | giveaways and quarrels inflate them; read, do not count |
| story: last ÷ first frame, replies ÷ people | did they stay, did they answer | only our followers see it: compare with our own stories only |
| likes | light approval | rarely changes a decision |
| messages, orders | intent, money | few: read counts, not percentages; one buyer may come from several posts |
| follows | new people who want more | Meta gives them for feed posts, not for reels [M]: judge them on the account |

- Post numbers can arrive up to 48 hours late [M]. An empty answer from Meta means unknown, not zero [M].
- Accounts under 100 followers do not get some follower and audience numbers [M].
- Ratios: name what is divided by what. For a group, divide the sums; do not average the percentages.
- From an ad's start its post is no longer organic: the program leaves those readings out. (Meta's connection counts views without the ad's [M], phone screenshots may not, and an ad also wakes organic sharing.) A campaign running that week also lifts visits, follows and messages of the whole account.
- A trial reel is compared only with trial reels.

Each form is judged by its own sign first: `Judge` in `<form>.md` of the skill `formats`. A carousel has no watch time, a story has no 7 days. `style` in `advise` is the way of telling (قصة، شرح...): it says what kind of telling attracts, pleases or sells here. The bag never compares two forms by strength, since each is measured against its own usual.

## 3. Order of work
1. **Data.** Fix or list the problems the bag shows. Leave a post out only with a reason, and write how many you left out.
2. **Account.** Against the direction's goal in numbers, then the previous period: people reached → visits → follows, and people → messages → orders. Where is the first drop? (`doc 5`)
3. **Posts.** Beside each other, same kind and age. For each question (attracted, pleased, sold) the best and the worst.
4. **Prediction.** What we expected, what happened, and what it says about our judgement.
5. **Patterns.** `advise` for the sign that fits the goal, then one other sign that could contradict it.
6. **The piece.** Watch the best and worst of the same kind. Describe differences in words: opening, angle, feeling, proof, person, form, sound, length.
7. **Rival causes,** then the smallest test that separates them.
8. **Try to break your own conclusion:** could this post's viewers fit inside the account's for those days? Without the best post, does the pattern still stand? Do the newer posts agree with the older ones? Did something else change at the same time?

Fewer than 5 posts with numbers: no patterns. Describe each post, read the comments, and propose the first tests. Do not run statistical tests on a handful of posts.

## 4. Diagnosis of one post
| Opening | Staying | Sending / saving | Messages | Likely | Ask for |
|---|---|---|---|---|---|
| weak | any | any | any | first second unclear or not for them | same idea, new opening |
| good | weak | any | any | promise late, or story sags | shorten, move the surprise forward |
| good | good | weak | weak | pleasant, not useful or moving | stronger angle or a real reason to send |
| good | good | good | weak | liked, no path to buy | clearer offer, price, one request |
| any | any | weak | good | speaks to few, but the right ones | keep it; a candidate for `ads` |
| good | good | good | good | it works | repeat the reason in a new form |

Messages many, orders few: look at price, reply speed and the answer itself before the content.
Everything low together: account state, day or season first (`doc "متى نتوقف"`).
Good and weak are always relative to our own usual.

## 5. Comments
Sort by `doc "كيف نقرأ التعليقات"`: question, fear, complaint, wish, intent to buy, praise. A repeated question is next week's topic; a repeated fear is what the next ad must answer. People who comment are not all viewers: never turn comments into percentages.
Words worth keeping go, without names, as quoted lines in `brands/<brand>/studies/كلام-الزبائن.md`; they reach `creative` and `ads` from there.

## 6. How sure [O]
| Say | When |
|---|---|
| **إحساس فقط** | 1-2 posts |
| **احتمال** | 3+ posts agree, a rival cause remains or luck above 5% |
| **مؤكد عندنا** | repeated on purpose in new posts, three times |

This scale is for your conclusion. `advise` prints another word, only for how strong the numbers are: even "جيدة" stays **احتمال** until repeated on purpose. Its luck figure rules out chance, not a rival cause: two things that always came together can both show 0%.

Give a percentage only for a written prediction, so that it can be judged later.

## 7. Tests
One change (price and "message us" together are two); same kind, close length, similar time. Write the prediction, with a number and a chance, in the report; the manager registers the works and records it with `agency.py predict` before publishing. Two or three posts each side, not one. Prefer the test whose answer changes the most next work. Always one untried thing a week: following only what worked repeats us until people tire.

## 8. Report form (Arabic, one page, exact headings)
```
# تقرير <البراند>، أسبوع <من> إلى <إلى> (أيام الحساب)
الأرقام حتى: <تاريخ>. المنشورات: <عدد>، واستبعدنا: <عدد ولماذا>

## الخلاصة
أهم خبر في جملة. هل نقترب من الهدف؟ (رقم)

## ماذا حدث
ما جذب، وما أعجب، وما باع. توقعنا كذا وحدث كذا.

## لماذا
السبب الأرجح، والسبب المنافس، وثقتنا، وما يمكن أن يخدعنا.

## للمبدع
ما نكرر سببه، وما نغيّر، وما نترك. مع المنشور والرقم والثقة.

## للمنتج
ما أبقى الناس وما أخرجهم في صورتنا وصوتنا: الثانية أو الصورة، وماذا كان على الشاشة. بلا ذوق.

## للباحث
A cause that may lie outside the account, as one open question, without our guess. Leave out if none.

## للمراجع
ما فهمه الناس خطأ، أو عيب ذكروه في التعليقات ومرّ منا: كلامهم كما هو، والمنشور والمكان.

## لخبير الإعلانات
منشور يستحق النظر وسببه، وسؤال أو خوف متكرر، وما لا نعرفه عنه.

## للمدير
القرار المقترح، والخلل خارج المحتوى إن وُجد، وما نحتاجه من صاحب الوكالة.

## التجربة القادمة
نغيّر كذا وحده. نتوقع أن يتحرك كذا. نكون مخطئين إذا كذا.
```
A heading with nothing to say: "لا شيء هذا الأسبوع". Each line understood alone, since the expert sees only its own part.
