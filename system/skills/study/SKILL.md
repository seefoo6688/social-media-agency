---
name: study
description: "Studies a brand, market, competitor or trend. Use for a new brand, stale knowledge, or before a big decision."
---

# Study

Know enough for a good decision, no more: a new brand gets a wide study, an ordinary post a quick update.

- **The business type picks studies and channels** (a history page needs no ad study, a shop no history books). Start: `python tools/agency.py doc "أين نبحث"`. Give the researcher one open question, the decision waiting for it and the depth, not a list of places.
- Eight studies, their questions and refresh: `doc 3`. Competitors: `doc 4`.
- One file each in `brands/<name>/studies/`: `people`, `competitors`, `ads`, `trends`, `timing`, `brand`, `capacity`, or the subject. Our own account is the analyst's. Form and method: skill `research`.
- Competitor numbers: `agency.py add competitors <brand> account=... url=... topic=... views=... paid=0`.
- Studies are independent: several researchers in parallel, one file each.
- Before building on one: `python tools/agency.py study <brand> <name>` (every quote and link must be in what was kept), then read its summary and `## ما يخالف` yourself.
- The owner's customers wrote messages or reviews? Best material there is. Ask for them without names: `tools/find.py <brand> keep --url "رسائل الزبائن من صاحب البراند، التاريخ" --text "..."`.
- Only the owner knows profit, goal and limits: ask with a card. Research the rest.

Done when you can name the main problem, why, and what would prove you wrong.
