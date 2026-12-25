---
name: campaign
description: "Meta campaign settings reference for the ads expert: objective, conversion location, budget, bidding, audience, placement, formats, tracking, policy, launch checks, diagnosis and the campaign plan template. Use when designing, building or fixing a paid campaign."
---

# Meta campaign reference

Read from Meta's developer docs on 2026-12-24 (API v27.0) unless marked: **[P]** common practice, no Meta source; **[S]** secondary source. Meta changes often: the live account and current docs win over this page.

1 Goal · 2 Structure and budget · 3 Bidding · 4 Audience · 5 Placement and schedule · 6 Ad · 7 Tracking · 8 Policy · 9 Launch checks · 10 Diagnosis · 11 Changes · 12 Plan template

## 1. Goal: objective → where it happens → what Meta optimises
| We want | Objective | Location (`destination_type`) | Performance goal |
|---|---|---|---|
| Orders in chat | Engagement or Sales | `INSTAGRAM_DIRECT`, `WHATSAPP`, `MESSENGER` | `CONVERSATIONS` |
| Orders on a site | Sales | website + Pixel | `OFFSITE_CONVERSIONS` on Purchase |
| Bookings, details | Leads | instant form, or chat | `LEAD_GENERATION`; in WhatsApp `CONVERSATIONS` |
| App users | App promotion | app store | installs, then an in-app event |
| Site visits (no Pixel data yet) | Traffic | website | `LANDING_PAGE_VIEWS`, not link clicks |
| Be known before a season | Awareness | none | `REACH` |

- Meta finds people who do what you optimise for, not what you hope for: never use Traffic or post engagement to get orders.
- No Pixel: use Engagement + `CONVERSATIONS` for chat. Sales with chat may ask for a Pixel event; test it in the account.
- Optimising for purchases inside chat needs Conversions API; available for Messenger and WhatsApp, **not** Instagram.
- Location: where the brand already closes sales and replies fastest. Several apps only if all are answered. Pin the page (`page_id`) and the exact WhatsApp number.
- Instant form: default is volume; `is_optimized_for_quality=true` adds a confirm step. Ask 1-3 qualifying questions [P]. Have a privacy policy link.

**Kinds that need more**
- **Retargeting:** source (site visitors, engaged, messaged), a window of days, exclude buyers, check pool size and frequency. Not a first campaign for a new account.
- **Catalog:** feed whose price and stock match the site, product IDs equal to the Pixel's `content_ids`, a product set, then Sales with catalog ads.
- **App:** app registered with Meta plus SDK or a measurement partner. Ceiling = value of a paying user × share of installs who pay, not price − cost.
- **Bookings, leads:** ceiling per lead = profit per paying customer × share of leads who pay and show up. Unknown share: measure it in a test.
- **Awareness:** judge by people reached, frequency and cost per 1,000. Promise no orders.
- **Boost:** prefer Ads Manager with the existing post. If the owner uses the Boost button, write the choice for every screen.

**Before the first campaign:** business portfolio, Facebook page, professional Instagram linked, ad account, payment method (owner), WhatsApp Business linked if used. Pixel and Conversions API are installed by the site platform or its developer: give them the event list, then test.

## 2. Structure and budget
- Declare `special_ad_categories` on every campaign: credit and financial products, employment, housing, politics; otherwise none.
- Default: 1 campaign → 1 ad set → 3 to 5 ads with really different ideas [P]. Fewer when the budget cannot feed them.
- A second ad set only for a different offer, city or a warm audience big enough to spend on. Never one per interest.
- Budget lives on the campaign **or** the ad sets, not both. One ad set: put it there.
- **Lifetime budget + end date** suits a fixed approved sum. A daily budget can overspend on a day (25% in developer docs, up to 75% [S]), staying within 7× per week. Campaign `spend_cap` adds a hard ceiling when the sum is $100 or more. Several ad sets: set budget sharing on or off deliberately.
- Feeding check: `daily budget × 7 ÷ expected cost per result`. Far under 50: easier result, fewer ad sets, or a longer run.
- Expected cost: this account's history, else a range from a small test. No history: say "لا نعرف".
- Minimum budget depends on country, currency and goal: read it from the account.
- **IQD is not in Meta's currency list**: the account runs in another currency, usually USD. Show both and the rate. API amounts are in the smallest unit (USD: 500 = $5).

## 3. Bidding
| Strategy | When |
|---|---|
| Highest volume, `LOWEST_COST_WITHOUT_CAP` | Default. New account, small budget |
| Cost per result goal, `COST_CAP` | Known, stable cost to hold. Too low = no delivery. [S] needs daily budget ≥ 5× the goal |
| Bid cap | Only an experienced reason |
| Minimum ROAS | Site sales with values sent. Cannot be switched later |

The API defaults to a bid cap: always set the strategy explicitly. Chat ads: `billing_event` is `IMPRESSIONS`.

## 4. Audience
- **Fixed controls:** places we deliver to or serve, minimum age (18 for weight loss, diet, cosmetics, finance), language only if needed, exclusions.
- **Cold (default):** Advantage+ audience on; interests and ages as suggestions, not fences. It fixes maximum age at 65 and minimum between 18 and 25: a product that must exclude ages needs it off. Set `advantage_audience` to 1 or 0 explicitly.
- **Local shop or clinic:** a radius people really travel; broad inside it.
- **Warm:** people who messaged, engaged with or visited us. Small budget: only when the pool is large enough not to see the ad daily.
- **Existing customers:** exclude for first purchase; separate message for repeat purchase.
- **Lookalike:** from buyers, not followers; 1,000+ source people is better [P].
- Build all of these from Meta's own signals (messages, engagement, Pixel), never from uploaded customer lists. Buyers cannot be told apart: say so and exclude recent chats instead.
- Large advertisers often did better manual than automatic (`سجل الأدلة.md` 13): start automatic, compare later.

## 5. Placement and schedule
- Default: Advantage+ placements, with a vertical version supplied. Limit only for a reason (ad works only as a Reel, or replies only on Instagram).
- Chat only on Instagram: check in the account which placements that location allows; do not assume Facebook ones.
- Judge by total cost per order; moving money to the "cheapest" placement usually misleads.
- Dayparting needs a lifetime budget and needs `timezone_type` chosen (`user` or `advertiser`). Use it when nobody answers at night.
- Season: finish learning before the peak, stop before the last delivery day.

## 6. The ad
Which content to use, and the brief: `promote` skill. **Plan ideas in this order** [P]: offer → angle → idea → opening → format. Angles: pain, cost of waiting, proof, speed, simplicity, no risk, price said openly. Stating the price mattered in Iraqi Kurdistan (`سجل الأدلة.md` 10).

| Place | Shape | Notes |
|---|---|---|
| Reels | 9:16, 1080×1920 | keep text out of top 14%, bottom 35%, sides 6%; ~44 characters shown |
| Stories | 9:16, 1080×1920 | same safe area; 15 s or less plays in one piece |
| Feed | 4:5, 1080×1350 | text 50-150 characters, headline ~27 |
| Carousel | up to 10 cards | own link per card |

Meta recommends 1440 wide; our `check` accepts 1080, so order 1080.

- **Existing post** (`source_instagram_media_id`): keeps likes and comments. Check `boost_eligibility_info`. Licensed music and filters block it, and interactive elements may: ask `producer` for a version with cleared sound.
- **Button** matches the step: message, WhatsApp, shop, book.
- **Chat start** (`page_welcome_message`): a greeting that continues the ad's promise, plus 3-4 ready questions (price, delivery, sizes, order now). Question ≤80 characters, automatic answer ≤300. Never leave the default greeting.
- **Advantage+ creative:** set each feature `OPT_IN` or `OPT_OUT`; do not trust defaults. Off unless the owner agrees: generated backgrounds, text rewriting or overlays, image animation, translation. Music is a separate setting (`asset_feed_spec.audios`): empty means none. They change the approved look. Usually fine: `adapt_to_placement`.
- Realistic AI content: declare it, as the agency does for posts. Meta also adds its own label for ads made with AI tools.
- **Partnership ad:** runs from the creator's account with their permission.

## 7. Tracking
- **Chat:** results = conversations started. Real orders: a tally by the person answering (order, value, which ad). A different code word or greeting per ad identifies the source.
- **Site:** Pixel **and** Conversions API; same event name and `event_id` in both, sent within 48 hours, or orders count twice. Events: ViewContent, AddToCart, InitiateCheckout, Purchase with value and currency. Set `conversion_domain`.
- **Links:** `url_tags` = `utm_source=meta&utm_medium=paid&utm_campaign={{campaign.name}}&utm_content={{ad.name}}`. Names freeze at first publish: name before launching.
- **Attribution:** read the ad set's setting and write it down. Windows depend on the goal; do not assume one.
- **Names:** `offer_angle_format_opening_YYMMDD`; campaign `goal_offer_YYMMDD`.

## 8. Policy (open transparency.meta.com/policies/ad-standards first)
- Never state or imply something about the viewer: health, money, religion, body ("هل تعاني من...؟" is a risk; describe the product instead).
- Beauty, weight: 18+, no shaming, no perfect body. Before/after side by side is banned for weight loss, wrinkles and anti-ageing; for other cosmetics read the current health page.
- Credit, loans, insurance, medicine, supplements, gambling, dating, crypto: special rules or written permission.
- The destination is reviewed too: same offer, same price.
- Review usually within 24 hours: set the start date at least 2 days after activation. Cannot open the policy page: say it was not checked. Rejected: read the reason (not connected: ask for a screenshot of it), fix that thing, or appeal through the owner. Do not resubmit unchanged or open new accounts.

## 9. Launch checks
Offer and price same in ad, greeting and reply · link or chat tested end to end on a phone · person answering is ready with stock, price list, delivery · tracking test arrived · right page, Instagram account and WhatsApp number · dates, time zone, currency, total sum · exclusions · every placement previewed, Arabic text uncut · creative features set · payment method valid (owner) · all PAUSED.

## 10. Diagnosis: first break wins
| Symptom | Likely cause | First move |
|---|---|---|
| Not delivering | status, rejection, billing, tight cap or audience | read `effective_status`, `issues_info` |
| Costly to show (CPM) | small audience, season, weak ad | widen, then new idea |
| Shown, people skip | opening | new opening |
| Watched, no click | offer or button unclear | offer, price, call |
| Clicks, no message | slow page, wrong button or destination | shorten the step |
| Messages, no orders | price, slow reply, wrong promise | read the chats' reasons; not a targeting problem |
| Good then rising cost, frequency up, clicks down | tired idea | new idea, not more money |
| Meta says sales, owner does not | double counting, attribution | check tracking before anything |

Compare 7 days with the previous 7 (short run: with the plan). Small numbers: say so. One ad taking most of the budget is normal; do not pause the ad that brings orders.

## 11. Changes and tests
- Stop rules count the whole campaign's spend and orders. A single ad is replaced, not judged by them, until it alone has spent the same.
- Second ad not ready: wait for it if it comes within about a week; otherwise start with the proven one and add the other at a reading, accepting that learning restarts [P].
- Significant edits (budget jump, audience, goal, bid, ad) restart learning. `learning_stage_info` shows status and last significant edit.
- **Default rules for orders** (ceiling from section 1 or profit per order). First reading when three ceilings are spent, the ad has run 3 days, and late orders had time to arrive:
  - no orders, or twice the ceiling or more per order: stop.
  - from the ceiling to twice it: one fix; stop if the next reading is not below the ceiling.
  - below the ceiling: leave, and say how far from the target.
  - orders exceed capacity, or the last delivery day passed: stop.
- **Sum smaller than three ceilings** (costly products, small tests): orders cannot judge it. Say so before launch and judge the earlier step: ceiling per conversation = ceiling × share of chats that buy (unknown: say so).
- **Early stop:** write the spend with no message or click at all that means something is broken. Reach or traffic goals get their own measure and stop number.
- Raise about 20% a step, days apart [P]; step back if cost per order passes the ceiling.
- Test one difference, decision rule written before. Use Meta's A/B test for real decisions: two ads in one ad set reach different people. Under ~20-30 results a side only a doubling means anything [P]. "غير محسوم" is a valid result. Repeat the winner before trusting it.

## 12. Plan template (Arabic, one file)
First two lines: `الحالة: ...` and, once it runs, `القراءة القادمة: YYYY-MM-DD HH:MM`.
1. **للمالك، ستة أسطر:** ماذا نروّج، لمن، ماذا سيرى، ماذا يفعل بعده، المبلغ والمدة، ماذا نتوقع وأسوأ ما قد نخسره.
2. **الأرقام:** السعر، الكلفة، ربح الطلب، أقصى كلفة، الكلفة المتوقعة ومصدرها، كم طلباً نقدر أن نلبّي.
3. **الإعدادات:** جدول لكل مستوى (الحملة، المجموعة، كل إعلان): الإعداد، القيمة، السبب.
4. **الإعلانات:** لكل واحد: الزاوية، البداية، الشكل، الزر، الترحيب، الأسئلة الجاهزة، والمادة: موجودة أو مطلوبة ممن.
5. **القياس:** كيف نعرف الطلب الحقيقي ومن أي إعلان.
6. **الجدول:** تجهيز، مراجعة Meta، تشغيل، أول قراءة، قرار، نهاية.
7. **قواعد القرار:** متى نوقف، متى نزيد، متى ننتظر، وما البديل الجاهز.
8. **فحص الإطلاق** (الفقرة 9)، ثم **سجل المتابعة** بالتاريخ، ثم **النتيجة**، ثم `## ما تعلمناه للمحتوى`.
