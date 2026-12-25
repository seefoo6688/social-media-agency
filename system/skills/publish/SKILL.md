---
name: publish
description: "Prepares and records publishing of approved work. Use only after the owner has seen the final file."
---

# Publish

Publish exactly what the owner approved.

1. `python tools/agency.py approve publish <brand> --work <work> --words "their words"`. Week plan: repeat `--work`.
2. **By phone (start here):** `agency.py kit <brand> <work>` makes a folder with file, caption, time, label. Stories, and anything with `on_phone` (poll, link, song), only this way: read the owner what to add. After posting: `agency.py work posted <brand> <work> --url "link"`.
3. **Automatic (account connected):** `python tools/instagram.py due <brand>` sends what is approved and whose hour has come; `publish <brand> <work>` sends one now. Both refuse if anything is missing. "أُرسل ولم نعرف النتيجة": look in the account before anything else, or it may go out twice. Never tried on a real account: first time one post, owner present.

Before posting check the day: would a sad event or occasion make it hurtful? Tell the owner and postpone.
