---
name: verify
description: "Fact-checking reference: what counts as a claim, which evidence settles which kind, how to search, honest wordings, traps, checking the final file, and correcting an error after publishing. Use for any fact, number, promise, quote or picture that claims something, and when a follower says we were wrong."
---

# Verify

Marks: **[S]** study or official text, with its limit · **[P]** practitioners' habit · **[O]** our own rule. Sources: `سجل الأدلة.md`, part 28.

1 Claims · 2 Evidence by kind · 3 Searching · 4 Honest wording · 5 Traps · 6 Final file · 7 After publishing

## 1. What is a claim?
Anything a person could later say "this was not true" about: in the voice, on screen, in the caption, in the picture, in what the owner adds by phone.

| Claim | Not a claim |
|---|---|
| number, date, name, place, cause, comparison | taste: "أطيب قهوة عندي" |
| "أول، أقدم، الوحيد، الأفضل، مضمون، 100%، طبيعي" | a joke or exaggeration nobody would believe |
| price, offer, delivery, guarantee, stock | a scene that is clearly imagined |
| a quote, a customer's words, "أطباء ينصحون" | a wish, a question that hides nothing |
| **shown, not said:** before and after, size, result, a real place or person, a chart | a drawing that shows an idea |

Implied counts as said: advertising rules judge the overall impression, by words, picture, sound, omission or exaggeration [S: ICC Code 2024, art. 5]. "بدون مواد حافظة" also says that others have them.

**Splitting.** One row, one thing that can be true or false alone. Split only when the parts may get different verdicts; splitting an easy sentence adds errors [S: Decomposition Dilemmas, NAACL 2025]. After judging the parts, read the whole sentence once more: two true parts can make a false link ("شربه بعد الأكل فنزل وزنه").

## 2. Which evidence settles it?
| Claim | Settled by | Not by |
|---|---|---|
| **Brand's own** (price, method, hours, stock) | `brand.md` or the owner's answer. Always `--until` for a price or offer; no end date known: a week after it goes out [O], and say so | our guess, an old post |
| **First, oldest, only, best, most** | an independent record or measurement, with "in what, where, when". Almost never provable: offer "من أقدم..." | the brand saying so |
| **History, a person's life** | a book of the time or a historian, museum, manuscript. Two independent, one of them not Wikipedia | medical or shopping sites |
| **Health, body, food, beauty** | systematic reviews, then trials in people (PubMed, Cochrane), WHO, a ministry. Look: people or mice? the dose? this product or only its ingredient? | heritage books, sellers, one small study, "تجارب الناس" |
| **Statistic** | whoever counted it: how many, where, which year, question asked | a site repeating it |
| **Quote, proverb, poem** | the book, recording or speech itself; exact words; who, where, when | quote pages. Not found in an original: "يُنسب إلى" |
| **Religious text** | the verse exactly, by number; a hadith with who narrates it and how it was graded, knowing schools differ. Any doubt: do not use it. Never to sell without the owner's yes | a design found online |
| **Law, official rule** | the text itself and that it is still in force; else say "not checked" | an article explaining it |
| **App or device feature** | trying it, or its official page with today's date | reviews |
| **Comparison with others** | same thing, same conditions, same day, both recorded. No names | "الكل يعرف" |
| **Customer's words or result** | the original message, permission, still true; typical, or say it is one person | text we improved |
| **Picture or video "of" something** | where it first appeared, when, who took it (`media.csv`); reverse image search | the caption beside it |
| **Before and after** | same person, light, angle, distance; real dates; nothing edited | two nice pictures |
| **Promise** | something the brand can show today to whoever asks | intention |

Proof must exist **before** we say it, and be strong in proportion to the harm if wrong [S: ICC Code, art. 6]. Testimonials must be real, verifiable and still current [S: art. 18].
In Iraq the advertiser itself is responsible: misleading is forbidden (art. 9), at least three months' prison or at least one million dinars (art. 10); product data, origin and validity must be confirmed before advertising (art. 7) [S: Consumer Protection Law 1 of 2010, read in full text]. An advertising law 4 of 2019 is also cited, its text not found by us: clinics, medicines and supplements need a question to the owner about their Ministry of Health permission. You give facts, not legal advice.

More on who knows what: `python tools/agency.py doc "من يعرف الجواب"`.

## 3. Searching
1. **Date first.** Know today's date; "latest", "now", "record" are judged against it.
2. **Check what we already judged** (in the bag). Same sentence, not expired, low harm: reuse its link and proof after one look that the page still says it. Health and money: open again.
3. **Leave the page to judge the page.** Professional checkers opened other tabs to ask who is behind a site, and reached better conclusions in less time than historians and students [S: Wineburg and McGrew 2019, 45 people]. Look over the results before clicking the first.
4. **Climb to the origin.** Who said it first? Follow the link behind the link. A source with something to sell: say so and find one without.
5. **Search both ways:** the claim, then its opposite ("... خرافة", "... criticism", "did not"). Arabic and English; exact phrase in quotes; a number with its unit.
6. **More than one named source for the parts that matter,** unless only one can know (as the international fact-checkers' code requires) [S: IFCN].
7. **Page closed:** another copy, the abstract, an archive; if only an abstract or a news report was read, say so in the proof ("من الملخص فقط"). For health, a news report of a study is not enough for `صحيح`.
8. **Stop** when the next source could not change the verdict; three honest tries without an answer: `بلا دليل`.

When you need the exact words: `python tools/find.py <brand> page <link> --look "words"` keeps the page (PDF too) and prints the lines around them. The researcher's pages are already in `studies/raw/`. A site that refuses one tool may open in the browser pane; PubMed abstracts also come from its official address `eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id=<number>`. A site that asks whether you are a robot: leave it, use another source. A proof taken from a table: write the row as it stands and say it is a row.

## 4. Honest wording
Save the idea, not the lie. Offer the strongest sentence the evidence holds:

| Instead of | When the evidence says | Offer |
|---|---|---|
| "أقدم مقهى في بغداد" | old, not proven first | "من أقدم مقاهي بغداد"، or the year: "منذ 1917" if proven |
| "يعالج الأرق" | a few small trials | "وجدت دراسات صغيرة أنه قد يساعد على النوم" or drop it |
| "80% من الناس..." | one survey | "في سؤال 350 شخصاً، قال 8 من كل 10..." |
| "قال ابن سينا..." | found only in quote pages | "يُنسب إلى ابن سينا" or drop it |
| told in old books, not certain | | "يُروى أن..." |
| historians differ | | "يختلف المؤرخون..." |
| "الأفضل" | an opinion | the detail that makes it good, which can be checked |

`يُروى` and `يُقال` are for stories. They do not clean a health claim or a false number. A sentence worded honestly gets `صحيح` as worded.

## 5. Traps
- **The link is real, the sentence is not in it.** Independent audits of AI research tools found citation accuracy of only 40 to 80% [S: DeepTRACE, 2025], and 3 to 13% of links invented [S: 2026 preprint, links only]. This includes our own researcher and you.
- **The sentence is there, but someone else said it,** or "he" is another man. In our trial the researcher and then the fact-checker both missed one: a customer's story told as the owner's. When the proof is somebody's speech the program shows the lines around it and asks `--who`: read them before you type a name.
- Correlation told as cause. A result in mice, in a tube, or for a much larger dose.
- "حتى 70%" where 70 is the best single case. A percentage without "of what". A small base: "تضاعف" from 2 to 4.
- Sources differ on a detail (an age, a count): several independent ones against one outlier may stand, with the difference in the note; an even split is `بلا دليل`. Either way offer a wording that does not need the detail.
- A true number from an old year, another country, another currency; dinar and thousands; Hijri and Gregorian years; ص and م.
- Names that match: two people, two cities, two studies.
- A picture from another place or year. An AI picture beside a real name.
- An average told as everyone; one customer told as usual.
- A page updated yesterday is not a fact from yesterday.
- Our own earlier post as the source of our new one.
- A tidy, moving story with no original: usually too good.

## 6. The final file
The words passed; now only what people will see counts. Open every image; for video, take frames with `ffmpeg` into a temporary folder, about one a second and at each text. Listen: transcribe the voice if there is one.
1. Every number, name, date on screen equals its row, digit by digit, Arabic digits too, with unit and currency.
2. No qualifier disappeared to fit the frame ("من", "قد", "حتى", "ابتداءً من").
3. The picture does not promise more than the words: size, result, place, people, chart starting from zero.
4. Voice, screen and caption agree. What the owner adds by phone too.
5. Prices, offers and dates are true on the day it goes out, not today: check `--until`.
6. A condition that changes the decision (minimum order, city, end date) is visible, not only in the caption.

Then `verdict ... facts pass|fail`, naming the second or image and its correction. A slip of the maker (a digit, a lost word, a reversed chart) lives only in this reason: no row for it, or the row would stay wrong after the picture is fixed. A **new** claim gets a row.

## 7. After publishing
A follower, the owner, or we find a possible error: same method, same bar, and no hurry to defend ourselves.
1. `fact add` if it had no row, then `fact judge`. Not true: the program puts it in front of the manager until it is corrected.
2. Offer the manager a correction to show the owner: what we said, what is true, thanks to who noticed (no name without permission). Short, no excuses. More than a third of professional checkers' corrections did not explain the cause [S: about 300 European corrections, HKS 2026]: we do.
3. Size by harm: health, money, a person's honour: take it down or stop the ad today and publish the correction in the same place. A small slip: edit the caption or pin a comment.
4. After the owner's yes and the correction is out: `agency.py fact fixed <brand> <work> <n> --how "..."`.
5. How did it pass us? One line: `agency.py lesson add --brand <brand> --text "..."`.
