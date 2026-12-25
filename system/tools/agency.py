"""ذاكرة الوكالة وبوابتها. بلا مكتبات إضافية.   python tools/agency.py -h

The database holds numbers, predictions, choices and approvals. Thinking lives in text files.
An approval is accepted only if the owner's words were recorded by the hook (tools/guard.py),
so nobody can approve on the owner's behalf, not even by mistake.
"""
# Commands only. The thinking lives in core, gates, results, turns and bags.
import argparse, csv, json, re, shutil, sqlite3, sys
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

import core, find
import formulas as F
from core import (
    FACTS, JUDGED, KINDS, LOOK, STYLES, Stop, brand_dir, cold_look, db, expired, form, form_line, going_out, idea_line, need_brand, need_idea,
    need_post, now, one, proven, put, question_line, read_json, read_rows, version, when, words_version, work_dir)
from gates import STATES, find_words, gate, last_approval, plan_state, plan_version, planned_works
from results import NUM, SIGNS, account_lines, advise, gaps, judge_predictions, lesson_level, reading, save_reading, scored, write_lessons
from turns import analysis_due, brand_steps, campaign_lines, direction_version, turn
from bags import BAGS, pack


def c_brand(con, a):
    if a.do == 'list':
        for b in con.execute('SELECT * FROM brands'):
            print(f"{b['name']}  |  {b['kind'] or 'بلا نوع'}  |  مستوى الموافقة {b['autonomy']}")
        return
    if not a.name or a.name.startswith('_') or re.search(r'[\\/:*?"<>|]', a.name):
        raise Stop('اسم البراند لا يصلح اسماً لمجلد.')
    if one(con, 'SELECT 1 FROM brands WHERE name=?', a.name):
        raise Stop('هذا البراند موجود.')
    shutil.copytree(core.ENGINE / 'template', brand_dir(a.name), dirs_exist_ok=True, ignore=shutil.ignore_patterns('brief.md', '.gitkeep'))
    put(con, 'brands', name=a.name, kind=a.kind, created=now())
    f = brand_dir(a.name) / 'brand.md'
    f.write_text(f.read_text(encoding='utf-8').replace('{{الاسم}}', a.name).replace('{{النوع}}', a.kind or ''), encoding='utf-8')
    print(f'أُنشئ مجلد «{a.name}»: {brand_dir(a.name)}')


def c_work(con, a):
    need_brand(con, a.brand)
    if a.do == 'new':
        idea = need_idea(con, a.brand, a.idea) if a.idea else None
        kind, style = form(a.kind or (idea and idea['kind']) or ('reel' if a.trial else None), a.style or (idea and idea['style']))
        if a.trial and kind != 'reel':
            raise Stop('التجربة على غير المتابعين للريل فقط.')
        if idea and idea['state'] != 'new':
            raise Stop(f"الفكرة {a.idea} {'أخذناها من قبل' if idea['state'] == 'taken' else 'تركناها، لأن: ' + (idea['reason'] or '؟')}.")
        folder = f'{datetime.now():%Y-%m-%d}-{a.slug}'
        d = brand_dir(a.brand) / 'content' / folder
        (d / 'directions').mkdir(parents=True, exist_ok=True)
        i = put(con, 'posts', brand=a.brand, slug=a.slug, folder=folder, kind=kind, style=style, form_why=a.why or (idea and idea['form_why']), topic=a.topic, trial=int(a.trial), idea_source=a.source or (idea and idea['why']), created=now())
        if idea:
            con.execute("UPDATE ideas SET state='taken', post_id=? WHERE id=?", (i, idea['id']))
            con.commit()
        (d / 'brief.md').write_text((core.ENGINE / 'template' / 'brief.md').read_text(encoding='utf-8'), encoding='utf-8')
        (d / 'facts.csv').write_text(','.join(FACTS) + '\n', encoding='utf-8-sig')
        (d / 'media.csv').write_text('file,source,licence,owner\n', encoding='utf-8-sig')
        (d / 'post.json').write_text(json.dumps({'caption': '', 'hashtags': [], 'when': '', 'on_phone': '', 'looks_real_and_made_by_ai': None, 'ai_label': None}, ensure_ascii=False, indent=1), encoding='utf-8')
        print(d)
        return
    p = need_post(con, a.brand, a.slug)
    if a.do == 'form':   # what it is made as, and how it is told: chosen for the idea, with the reason
        kind, style = form(a.kind or p['kind'], a.style or p['style'])
        if p['posted_at']:
            raise Stop('هذا العمل منشور، فلا يتغير نوعه.')
        if not kind or not style or not (a.why or p['form_why'] or '').strip():
            raise Stop('الاختيار يحتاج ثلاثة: النوع --kind، وطريقة الحكي --style، ولماذا يناسبان هذه الفكرة --why.')
        ok = last_approval(con, p, 'look')
        if p['kind'] and kind != p['kind'] and ok and ok['answer'] == 'yes':
            raise Stop(f"صاحب الوكالة اختار شكل هذا العمل وهو {KINDS[p['kind']]}. اعرض عليه النوع الجديد (choose)، ثم سجّل كلماته: approve look ... --kind {kind}")
        con.execute('UPDATE posts SET kind=?, style=?, form_why=? WHERE id=?', (kind, style, a.why or p['form_why'], p['id']))
        con.commit()
        print(f"{KINDS[kind]}، {style}. مساره: {(core.ENGINE / 'skills/formats' / f'{kind}.md').as_posix()}")
    elif a.do == 'look':   # copy look.json into the numbers, so results can be tied to every choice
        look = read_json(work_dir(p) / 'look.json')
        extra = {k: look[k] for k in LOOK if look.get(k)} | ({'length_s': look['length_s']} if look.get('length_s') else {})
        if not extra:
            raise Stop('اكتب look.json أولاً، وفيه ما يخص هذا العمل من: ' + '، '.join(LOOK + ['length_s']))
        con.execute(f"UPDATE posts SET {','.join(k + '=?' for k in extra)} WHERE id=?", [str(v) if k != 'length_s' else v for k, v in extra.items()] + [p['id']])
        con.commit()
        print('حُفظ شكل العمل:', json.dumps(extra, ensure_ascii=False))
    elif a.do == 'posted':
        why = gate(con, p, 'publish')
        if why:
            raise Stop('لا يُسجَّل منشوراً:\n- ' + '\n- '.join(why))
        con.execute('UPDATE posts SET posted_at=?, url=? WHERE id=?', (a.at or now(), a.url, p['id']))
        con.commit()
        print('سُجّل النشر.')
    elif a.do == 'paid':   # from this moment its views are bought: they must not teach us about content
        if not p['posted_at']:
            raise Stop('سجّل نشره أولاً: work posted.')
        at = datetime.fromisoformat(a.at).isoformat(timespec='seconds') if a.at else now()
        con.execute('UPDATE posts SET paid=1, paid_at=? WHERE id=?', (at, p['id']))
        con.commit()
        print(f'سُجّل: «{p["slug"]}» ممول منذ {at}. أرقامه بعد هذا الوقت لا تُحسب مع العادية.')


def c_idea(con, a):
    need_brand(con, a.brand)
    if a.do == 'add':
        if not (a.text or '').strip() or not (a.why or '').strip():
            raise Stop('الفكرة تحتاج جملة --text، ومن أي كلام أو رقم جاءت --why. إذا لا يوجد شيء يسندها فاكتب: تخمين.')
        p = need_post(con, a.brand, a.work) if a.work else None
        kind, style = form(a.kind, a.style)
        print(f"فكرة رقم {put(con, 'ideas', brand=a.brand, text=a.text.strip(), why=a.why.strip(), send=a.send, kind=kind, style=style, form_why=a.fit, bold=int(a.bold), post_id=p and p['id'], created=now())}.")
    elif a.do == 'drop':
        i = need_idea(con, a.brand, a.id)
        if i['state'] == 'taken' and one(con, 'SELECT 1 FROM posts WHERE id=? AND posted_at IS NOT NULL', i['post_id']):
            raise Stop('هذه الفكرة نُشرت.')
        if not (a.why or '').strip():
            raise Stop('اكتب لماذا تركناها --why، حتى لا تعود.')
        con.execute("UPDATE ideas SET state='dropped', reason=? WHERE id=?", (a.why.strip(), i['id']))
        con.commit()
        print('تُركت.')
    elif a.do == 'take':   # a new idea for a work that already exists
        i, p = need_idea(con, a.brand, a.id), need_post(con, a.brand, a.work or '')
        if i['state'] != 'new':
            raise Stop('هذه الفكرة قررنا فيها من قبل.')
        con.execute("UPDATE ideas SET state='dropped', reason=COALESCE(reason, 'استبدلناها بفكرة أخرى') WHERE post_id=? AND state='taken'", (p['id'],))
        con.execute("UPDATE ideas SET state='taken', post_id=? WHERE id=?", (p['id'], i['id']))
        ok = last_approval(con, p, 'look')
        keep = p['kind'] and ok and ok['answer'] == 'yes'   # the form the owner chose stays until they say otherwise
        con.execute('UPDATE posts SET kind=?, style=?, form_why=? WHERE id=?', (p['kind'] if keep else i['kind'] or p['kind'], i['style'], i['form_why'], p['id']))
        con.commit()
        print(f"صارت فكرة «{p['slug']}»." + (f" النوع بقي {KINDS[p['kind']]} لأن صاحب الوكالة وافق عليه، والفكرة اقتُرحت {KINDS[i['kind']]}." if keep and i['kind'] not in (None, p['kind']) else ''))
    else:
        print('\n'.join(idea_line(i) for i in con.execute("SELECT * FROM ideas WHERE brand=? AND state='new' ORDER BY id DESC", (a.brand,))) or 'لا توجد أفكار تنتظر.')


def c_status(con, a):
    if not one(con, 'SELECT COUNT(*) FROM brands')[0]:
        print('لا يوجد براند بعد. البداية: brand new "الاسم" --kind "نوع البزنس"')
    for b in con.execute('SELECT * FROM brands WHERE name=? OR ? IS NULL', (a.brand, a.brand)).fetchall():
        print(f"\n## {b['name']}")
        ps = con.execute('SELECT * FROM posts WHERE brand=? ORDER BY id DESC LIMIT 20', (b['name'],)).fetchall()
        print('' if ps else 'لا يوجد عمل بعد.')
        for l in brand_steps(con, b['name']) + campaign_lines(b['name']) + analysis_due(con, b['name']):
            print(l)
        for p in ps:
            if p['posted_at']:
                m = reading(con, p['id'], '7d') or reading(con, p['id'], '24h')
                print(f"- {p['slug']}: نُشر {p['posted_at'][:10]}، " + (f"{m['views']} مشاهدة" if m else 'ينتظر قراءة الأرقام'))
                continue
            who, what = turn(con, p)
            print(f"- {p['slug']}: الدور على {who}. {what}")


def c_choose(con, a):
    p = need_post(con, a.brand, a.work)
    if p['posted_at']:
        raise Stop('السبب يُكتب قبل النشر، لا بعده.')
    shown = [s.strip() for s in a.shown.split('|') if s.strip()]
    if a.suggest not in shown:
        raise Stop('اقتراحنا يجب أن يكون واحداً مما عُرض.')
    put(con, 'choices', brand=a.brand, post_id=p['id'], shown=json.dumps(shown, ensure_ascii=False), suggest=a.suggest, reason=a.why, basis=a.basis, confidence=a.sure, made_at=now())
    print(f'حُفظ: عرضنا {len(shown)}، واقترحنا «{a.suggest}» بثقة {a.sure}%، والدليل: {a.basis}. الآن اسأل صاحب الوكالة.')


def c_approve(con, a):
    need_brand(con, a.brand)
    if a.what == 'plan' and not a.work:   # one answer for the whole plan
        a.work = [p['slug'] for p in planned_works(con, a.brand) if plan_state(con, p)[0] in ('draft', 'changed')]
    for slug in (a.work or [None]):
        p = need_post(con, a.brand, slug) if slug else None
        if a.what == 'plan' and not p:
            raise Stop('لا يوجد في الخطة ما ينتظر جوابه. أضف الأعمال أولاً: plan add')
        if a.what in ('look', 'publish') and not p:
            raise Stop('حدّد العمل: --work')
        since, v = (p['created'] if p else one(con, 'SELECT created FROM brands WHERE name=?', a.brand)[0]), None
        if a.what == 'plan':
            v = plan_version(con, p)
            if not p['due'] or not p['kind'] or not v:
                raise Stop(f"«{slug}» ليس جاهزاً للعرض. يحتاج موعداً (plan add) وفكرة ونوعاً.")
            since = p['planned_at']
        if a.what == 'look':
            c = one(con, 'SELECT * FROM choices WHERE post_id=? ORDER BY id DESC LIMIT 1', p['id'])
            if not c:
                raise Stop('لم نعرض عليه شيئاً بعد. سجّل ما عُرض بالأمر choose، ثم اسأله.')
            since = c['made_at']
        if a.what == 'publish':
            v = version(p)
            if not v:
                raise Stop('لا يوجد ملف نهائي ليوافق عليه.')
            r = one(con, "SELECT at FROM verdicts WHERE post_id=? AND kind='check' AND version=? ORDER BY id LIMIT 1", p['id'], v)
            if not r:
                raise Stop('افحص الملف النهائي أولاً (check)، ثم اعرضه عليه.')
            since = r['at']
        if a.what == 'direction':
            v = direction_version(a.brand)
            if not v:
                raise Stop('اكتب الاتجاه في direction.md أولاً، ثم اعرضه عليه.')
            since = max(since, datetime.fromtimestamp((brand_dir(a.brand) / 'direction.md').stat().st_mtime).isoformat(timespec='seconds'))   # a yes given before the last change was for another text
        if a.what == 'spend' and not a.amount and a.answer == 'yes':
            raise Stop('الموافقة على الصرف تحتاج مبلغاً قاله هو.')
        kind, style = form(a.kind, a.style)
        w = find_words(con, a.words, since)
        if a.what == 'spend' and a.answer == 'yes' and not re.search(rf'(?<!\d){a.amount:g}(?!\d)', re.sub(r'[,٬\s]', '', (w['question'] or '') + w['text']).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))):
            raise Stop('المبلغ غير مذكور في كلامه أو في السؤال الذي أجاب عنه.')
        put(con, 'approvals', brand=a.brand, post_id=p['id'] if p else None, what=a.what, answer=a.answer, words=a.words, word_id=w['id'], amount=a.amount, currency=a.currency, version=v, at=now())
        if a.what == 'look' and a.answer == 'yes':
            con.execute('UPDATE choices SET picked=?, picked_at=? WHERE id=?', (a.picked or a.words, now(), c['id']))
            con.execute('UPDATE posts SET kind=COALESCE(?, kind), style=COALESCE(?, style) WHERE id=?', (kind, style, p['id']))
        if a.what == 'autonomy' and a.answer == 'yes':
            if a.level not in (1, 2, 3):
                raise Stop('المستوى 1 أو 2 أو 3.')
            con.execute('UPDATE brands SET autonomy=? WHERE name=?', (a.level, a.brand))
        con.commit()
        print(f"سُجّل: {a.what} = {a.answer}، لأنه قال: «{w['text'][:120]}»" + (f"  جواباً عن: «{w['question'][:120]}»" if w['question'] else ''))


def c_plan(con, a):
    """The calendar: what goes out and when. One yes covers the week."""
    need_brand(con, a.brand)
    if a.do == 'show':
        for p in planned_works(con, a.brand):
            i = one(con, "SELECT text FROM ideas WHERE post_id=? AND state='taken' ORDER BY id DESC LIMIT 1", p['id'])
            print(f"- {when(p['due'])} | {KINDS.get(p['kind'], 'بلا نوع')} | {p['slug']}: {i['text'] if i else p['topic'] or 'بلا فكرة'} [{STATES[plan_state(con, p)[0]]}]")
        if not planned_works(con, a.brand):
            print('لا يوجد شيء في الجدول.')
        return
    p = need_post(con, a.brand, a.work or '')
    if p['posted_at']:
        raise Stop('هذا العمل منشور.')
    if a.do == 'drop':
        con.execute('UPDATE posts SET due=NULL, planned_at=NULL WHERE id=?', (p['id'],))
        con.commit()
        print('خرج من الجدول.')
        return
    try:
        t = datetime.fromisoformat(a.at or '')
    except ValueError:
        raise Stop('اكتب الموعد هكذا: --at 2026-12-31T19:00')
    if t.tzinfo or len(a.at) < 16:
        raise Stop('اكتب اليوم والساعة بتوقيت هذا الجهاز: --at 2026-12-31T19:00')
    if t <= datetime.now():
        raise Stop('هذا الوقت مضى.')
    at = t.isoformat(timespec='seconds')
    con.execute('UPDATE posts SET due=?, planned_at=?, publishing=NULL WHERE id=?', (at, now(), p['id']))
    con.commit()
    if not version(p):   # a finished file keeps its fingerprint: a new hour is not a new work
        f = work_dir(p) / 'post.json'
        f.write_text(json.dumps(read_json(f) | {'when': at[:16].replace('T', ' ')}, ensure_ascii=False, indent=1), encoding='utf-8')
    near = [x['slug'] for x in planned_works(con, a.brand) if x['id'] != p['id'] and abs((datetime.fromisoformat(x['due']) - t).total_seconds()) < 3 * 3600]
    print(f"«{p['slug']}»: {when(at)}." + (f" قريب جداً من: {'، '.join(near)}." if near else ''))


def c_gate(con, a):
    why = gate(con, need_post(con, a.brand, a.work), a.step)
    if why:
        raise Stop('توقف:\n- ' + '\n- '.join(why))
    print('مسموح.')


def c_saw(con, a):
    p = need_post(con, a.brand, a.work)
    if not version(p):
        raise Stop('لا يوجد ملف نهائي لننظر إليه.')
    if len(a.text.split()) < 8:
        raise Stop('اكتب ما رأيته فعلاً: ما هذا، ماذا يحدث، ماذا بقي في ذهنك، ما لم تفهمه.')
    put(con, 'verdicts', brand=a.brand, post_id=p['id'], kind='saw', passed=1, why=a.text, version=version(p), at=now())
    print('سُجّل. الآن خذ الحقيبة مرة أخرى: فيها النص وما أردناه.')


PLACE = re.compile(r'[0-9٠-٩]|ثاني[ةه]|الصور[ةه]|اللوح[ةه]|اللقط[ةه]|البداي[ةه]|النهاي[ةه]|الغلاف|نص المنشور|الزاوي[ةه]|اللوغو|^\s*(الكلام|الفكرة)\s*:')


def review_rules(con, p, a):
    """A judge who has not looked, or cannot say where, has not judged."""
    if not cold_look(con, p):
        raise Stop('انظر أولاً، واكتب ما رأيته قبل أن تقرأ عن العمل: saw <brand> <work> --text "..."')
    if not a.grade:
        raise Stop('اكتب الدرجة: --grade من 1 إلى 5 (مهارة judge، الجزء 4).')
    if a.result == 'fail' and not PLACE.search(a.why):
        raise Stop('أين بالضبط؟ اكتب الثانية أو رقم الصورة أو المكان، حتى يعرف من يصلحه.')
    if a.result == 'pass' and a.grade < 3:
        raise Stop('درجة 1 أو 2 لا تمر.')
    if a.result == 'pass' and a.grade == 3 and not one(con, "SELECT 1 FROM verdicts WHERE post_id=? AND kind='review' AND passed=0", p['id']):
        raise Stop('درجة 3 تعود مرة واحدة: fail مع التغيير الواحد الذي يرفعها. وإذا عادت 3 تمر، وتقول للمدير إنها سليمة لكنها عادية.')
    return f'{a.why} (الدرجة {a.grade} من 5)'


def c_verdict(con, a):
    p = need_post(con, a.brand, a.work)
    v = version(p) or (words_version(p) if a.kind == 'facts' else None)   # the fact-checker reads the words first, and the final file later
    if not v:
        raise Stop('لا يوجد ملف نهائي لنحكم عليه.' if a.kind == 'review' else 'لا يوجد نص ولا ملف نهائي لنحكم عليه.')
    if not a.why:
        raise Stop('اكتب السبب، حتى عندما يمر.')
    why = review_rules(con, p, a) if a.kind == 'review' else a.why
    if a.kind == 'facts' and a.result == 'pass':
        d = work_dir(p)
        bad = [f"{i}. {r['claim']}" for i, r in enumerate(read_rows(d / 'facts.csv'), 1) if not proven(r) or expired(r, going_out(d))]
        if bad:
            raise Stop('لا يمر، لأن هذه بلا حكم، أو بلا جملة تثبتها من مصدرها، أو انتهى وقتها (fact judge):\n- ' + '\n- '.join(bad))
    put(con, 'verdicts', brand=a.brand, post_id=p['id'], kind=a.kind, passed=int(a.result == 'pass'), why=why, version=v, at=now())
    print('سُجّل الحكم.')


def c_fact(con, a):
    """The table of claims, written by the program: a comma inside a sentence breaks a table written by hand."""
    p = need_post(con, a.brand, a.work)
    f = work_dir(p) / 'facts.csv'
    rs = read_rows(f)
    if a.do == 'list':
        print('\n'.join(f"{i}. [{(r.get('verdict') or '').strip() or 'بلا حكم'}{'، انتهى وقته' if expired(r) else ''}] {r['claim']} | {r.get('source') or 'بلا مصدر'}" + (f" | {r['note']}" if r.get('note') else '') for i, r in enumerate(rs, 1)) or 'الجدول فارغ.')
        return
    if a.do == 'add':
        if not (a.claim or '').strip():
            raise Stop('اكتب الادعاء كما سيراه الناس: --claim')
        if any(r['claim'].strip() == a.claim.strip() for r in rs):
            raise Stop('هذا الادعاء موجود في الجدول.')
        r = dict.fromkeys(FACTS, '') | {'claim': a.claim.strip(), 'source': a.source or '', 'note': a.note or ''}
        rs.append(r)
        a.n = len(rs)
    else:
        if not a.n or not 1 <= a.n <= len(rs):
            raise Stop(f'رقم الادعاء من 1 إلى {len(rs)}. اعرضها: fact list')
        r = rs[a.n - 1]
    if a.do == 'fixed':
        if not (a.how or '').strip():
            raise Stop('كيف صححناه، وأين؟ --how')
        n = con.execute("UPDATE claims SET fixed=? WHERE post_id=? AND claim=? AND fixed IS NULL AND verdict<>'صحيح'", (f'{now()[:10]}: {a.how}', p['id'], r['claim'])).rowcount
        con.commit()
        if not n:
            raise Stop('لا يوجد خطأ مفتوح بهذا الرقم.')
        print('سُجّل التصحيح. اكتب كيف مرّ علينا: lesson add')
        return
    if a.do == 'drop':
        rs.pop(a.n - 1)
    if a.do == 'change':   # new words, or an answer that arrived: judged again from the start
        if not (a.claim or a.source or a.note):
            raise Stop('ماذا تغيّر؟ --claim أو --source أو --note')
        r |= {'claim': (a.claim or r['claim']).strip(), 'source': a.source or r.get('source') or '', 'note': a.note or '', 'verdict': '', 'proof': '', 'date': '', 'until': ''}
    if a.do == 'judge':
        source = (a.source or r.get('source') or '').strip()
        lacks = [n for n, v, need in (('--source المصدر الذي فتحته', source, a.verdict != 'بلا دليل'), ('--proof الجملة التي تثبته هناك، كما هي', a.proof, a.verdict != 'بلا دليل'),
                                      ('--note الصياغة الصادقة البديلة، أو أين بحثت', a.note, a.verdict != 'صحيح')) if need and not (v or '').strip()]
        if not a.verdict or lacks:
            raise Stop('ينقص الحكم: ' + '، '.join(lacks or ['--verdict ' + ' أو '.join(JUDGED)]))
        if a.until and not re.fullmatch(r'\d{4}-\d\d-\d\d', a.until):
            raise Stop('--until تاريخ مثل 2026-12-31')
        if a.verdict == 'صحيح':   # a warning in words was not enough: twice a customer's sentence was taken for the owner's
            near = find.spoken(a.brand, source, a.proof)
            if near and not ((a.who or '').strip() and any(f' {w} ' in f' {find.norm(near)} ' for w in find.norm(a.who).split() if len(w) > 2)):
                raise Stop(f'هذا كلام شخص. من هو بالضبط؟ اقرأ الأسطر حوله، ثم أعد الأمر مع --who "اسمه كما هو مكتوب هنا". وإذا لم يكن الشخص الذي في الادعاء فالحكم ليس صحيحاً:\n---\n{near}\n---')
            if near:
                a.proof = f'{a.proof} (المتكلم: {a.who})'
        r |= {'source': source, 'date': now()[:10], 'verdict': a.verdict, 'note': a.note or '', 'proof': a.proof or '', 'until': a.until or ''}
        put(con, 'claims', brand=a.brand, post_id=p['id'], claim=r['claim'], verdict=a.verdict, source=source, proof=a.proof, note=a.note, until=a.until, at=now())
    with f.open('w', encoding='utf-8-sig', newline='') as h:
        w = csv.DictWriter(h, FACTS, extrasaction='ignore', restval='')
        w.writeheader(); w.writerows(rs)
    print({'add': f'أُضيف برقم {a.n}.', 'drop': 'حُذف. تغيّرت الأرقام بعده.', 'change': 'تغيّر، ويعود إلى المدقق.', 'judge': f'حُكم على {a.n}: {a.verdict}.'}[a.do])
    if a.do == 'add' and a.source and a.note:
        near = find.spoken(a.brand, a.source, max(re.split(r'[:«»"|]', a.note), key=len))
        if near:
            print(f'هذا كلام شخص. هل هو الشخص الذي في الادعاء؟ اقرأ الأسطر حوله، وإذا لا فصححه (fact change):\n---\n{near}\n---')
    if a.do == 'judge' and a.verdict != 'صحيح' and p['posted_at']:
        print('هذا العمل منشور. الخطأ الآن أمام المدير حتى يُصحَّح.')


def c_predict(con, a):
    p = need_post(con, a.brand, a.work)
    if p['posted_at']:
        raise Stop('التوقع يُكتب قبل النشر.')
    if a.metric == 'follows' and p['kind'] in ('reel', 'video'):
        raise Stop('إنستغرام لا يعطي متابعي كل ريل، فلن نستطيع الحكم. اختر مقياساً آخر.')
    put(con, 'predictions', brand=a.brand, post_id=p['id'], metric=a.metric, at_least=a.at_least, chance=a.chance, reason=a.why, made_at=now())
    print(f'حُفظ التوقع: {a.metric} ≥ {a.at_least:g} بنسبة {a.chance}%.')


def c_numbers(con, a):
    if a.file:
        n = 0
        for r in csv.DictReader(Path(a.file).read_text(encoding='utf-8-sig').splitlines()):
            save_reading(con, need_post(con, a.brand, r['work']), {k: float(r[k]) if r.get(k) else None for k in NUM}, r.get('read_at') or None, 'ملف')
            n += 1
        print(f'حُفظت {n} قراءة.')
        return
    save_reading(con, need_post(con, a.brand, a.work), {k: getattr(a, k) for k in NUM}, a.at)
    print('حُفظت القراءة.')


def c_advise(con, a):
    need_brand(con, a.brand)
    r = advise(con, a.brand, a.at, a.by)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    if r['known'] >= 5 and not r['posts']:
        print(f"{r['known']} منشوراً، و{SIGNS[a.by]} فيها كلها صفر: لا يوجد ما نقارنه.")
        return
    if r['posts'] < 5:
        print(f"عندنا {r['posts']} منشوراً بأرقام في {SIGNS[a.by]}. هذا لا يكفي لأي حكم. نبدأ من نوع البزنس والعلم، ونقول ذلك بصراحة.")
        return
    print(f"المقياس: {SIGNS[a.by]}. من {r['posts']} منشوراً بعمر {r['read_at']}، قارنّا {r['compared_values']} اختياراً.\nكلما قارنّا أكثر، ظهر رابح بالحظ وحده. لذلك نعيد تجربة الرابح قبل أن نبني عليه.\n")
    for v in r['values'][:a.top]:
        print(f"- {v['what']} = {v['value']}: {v['times_usual']} ضعف المعتاد، والتقدير العادل {v['fair']}، من {v['posts']} منشور ({v['above_usual']} فوق المعتاد)، طلبات {'؟' if v['orders'] is None else v['orders']}، الإرسال {v['sends_vs_usual']}، الثقة {v['trust']}"
              + (f"، والحظ وحده يصنع رابحاً كهذا في {v['luck']}% من المرات" if v.get('luck') is not None and v['fair'] > 1 else ''))
        for m in v['might_be'][:3]:
            alone = f" وبدونه: {m['without_it']} ضعف من {m['without_it_posts']} منشور، وغيرها {m['others_without_it']}." if m['without_it_posts'] else ' ولا يوجد منشور بدونه، فلا نستطيع أن نفصل بينهما بعد.'
            print(f"    انتبه: {m['in']} منها كان فيها أيضاً {m['what']} = {m['value']}، فقد يكون هو السبب.{alone}")


def c_report(con, a):
    need_brand(con, a.brand)
    done, since = judge_predictions(con, a.brand), (datetime.now() - timedelta(days=a.days)).isoformat()
    s, day = scored(con, a.brand), {r['id']: r for r in scored(con, a.brand, '24h')}
    week = [p for p in con.execute('SELECT * FROM posts p WHERE brand=? AND posted_at IS NOT NULL AND (posted_at>=? OR EXISTS(SELECT 1 FROM metrics m WHERE m.post_id=p.id AND m.read_at>=?)) ORDER BY posted_at', (a.brand, since, since))]
    full = {r['id']: r for r in s}
    print(f'# أرقام {a.brand}، آخر {a.days} أيام\n\nنُشر {sum(p['posted_at'] >= since for p in week)}، ووصلت أرقام {sum(p['id'] in full or p['id'] in day for p in week)}.')
    for p in week:
        r = full.get(p['id']) or day.get(p['id'])
        q = one(con, 'SELECT * FROM predictions WHERE post_id=? ORDER BY id DESC LIMIT 1', p['id'])
        t = ('(فيها مشاهدات مدفوعة) ' if r and r['paid'] else '') + f"{r['views']} مشاهدة بعد {'7 أيام' if p['id'] in full and p['kind'] != 'story' else '24 ساعة'}، " + (f"{r['strength']:.2f} ضعف المعتاد (مقارنة بـ{r['compared']})" if r['strength'] is not None else 'والمعتاد غير معروف بعد') + f"، {'؟' if r['orders'] is None else r['orders']} طلب" if r else 'بلا أرقام بعد'
        print(f"- {p['slug']} ({form_line(p)}): {t}" + (f"\n  توقعنا {q['metric']} ≥ {q['at_least']:g} بنسبة {q['chance']}%: " + ('لم يُحسم' if q['hit'] is None else 'أصبنا' if q['hit'] else f"أخطأنا، كان {q['actual']:.2f}") if q else ''))
    if done:
        avg, hits = sum(q['chance'] for q in done) / len(done), sum(q['hit'] for q in done)
        print(f"\nكل توقعاتنا حتى الآن: أصبنا {hits} من {len(done)}، وكان متوسط ثقتنا {avg:.0f}%." + (' ثقتنا أعلى من نتائجنا، فنخفضها.' if len(done) >= 5 and avg / 100 - hits / len(done) > .15 else ''))
    views = [r['views'] for r in s if not r['paid'] and not r['trial']]
    if len(views) >= 20:
        t = F.tired(views)
        print(f'تعب الشكل: {t:.2f}' + (' (الناس ملّت غالباً)' if t < .5 else ' (لا تعب)'))
    low = [r['strength'] for r in [x for x in s if not x['paid']][-6:] if r['strength']]
    if len(low) == 6 and max(low) < 1:
        print('آخر ستة منشورات كلها تحت المعتاد: نغيّر الموضوع أو الشكل.')
    for t, x in (('الحساب', account_lines(con, a.brand, 2)), ('قبل أن نفسّر', gaps(con, a.brand))):
        if x:
            print(f'\n{t}:\n' + '\n'.join(x))


def c_account(con, a):
    need_brand(con, a.brand)
    v = {k: getattr(a, k) for k in ('followers', 'gained', 'viewers', 'visits', 'messages', 'orders') if getattr(a, k) is not None}
    if v:
        at = datetime.fromisoformat(a.at).isoformat(timespec='seconds') if a.at else now()
        if min(v.values()) < 0:
            raise Stop('الرقم لا يكون سالباً.')
        con.execute("DELETE FROM account WHERE brand=? AND days IS ? AND substr(at,1,10)=? AND source='يدوي'", (a.brand, a.days, at[:10]))   # entered again: a correction
        put(con, 'account', brand=a.brand, at=at, days=a.days, source='يدوي', **v)
    print('\n'.join(account_lines(con, a.brand)) or 'لا توجد أرقام للحساب بعد.')


def c_lesson(con, a):
    if a.do == 'add':
        brand = None if a.brand == 'general' else need_brand(con, a.brand)['name']
        names = [b[0] for b in con.execute('SELECT name FROM brands')]
        if not brand and any(n in a.text for n in names):
            raise Stop('الدرس العام لا يذكر اسم براند.')
        if not brand and re.search(r'\d{3,}', a.text):
            raise Stop('الدرس العام لا يحمل أرقام براند. اكتب المعنى فقط.')
        i = put(con, 'lessons', brand=brand, text=a.text, source=a.source, created=now(), review_at=(datetime.now() + timedelta(days=90)).isoformat(timespec='seconds'))
        print(f'درس رقم {i}، درجته: احتمال.')
    else:
        r = one(con, 'SELECT * FROM lessons WHERE id=?', a.id)
        if not r:
            raise Stop('لا يوجد درس بهذا الرقم.')
        brand = r['brand']
        q = {'hit': 'hits=hits+1', 'miss': 'misses=misses+1', 'drop': f"dropped='{now()}'"}[a.do]
        con.execute(f'UPDATE lessons SET {q} WHERE id=?', (a.id,))
        con.commit()
        r = one(con, 'SELECT * FROM lessons WHERE id=?', a.id)
        if r['misses'] >= 3 and r['misses'] > r['hits'] and not r['dropped']:
            con.execute('UPDATE lessons SET dropped=? WHERE id=?', (now(), a.id))
            con.commit()
            r = one(con, 'SELECT * FROM lessons WHERE id=?', a.id)
        print(f'الدرس {a.id}: {lesson_level(r)}.')
    write_lessons(con, brand)


def c_template(con, a):
    need_brand(con, a.brand)
    if a.do == 'list':
        s = scored(con, a.brand)
        for t in con.execute('SELECT * FROM templates WHERE brand=?', (a.brand,)):
            g = [r['strength'] for r in s if r['template'] == t['name'] and r['strength'] and not r['paid']]
            print(f"- {t['name']}: " + (f'{len(g)} منشور، {median(g):.2f} ضعف المعتاد' if g else 'بلا أرقام بعد') + f"  {t['look']}")
        return
    p = need_post(con, a.brand, a.work)
    if a.do == 'use':
        t = one(con, 'SELECT * FROM templates WHERE brand=? AND name=?', a.brand, a.name)
        if not t:
            raise Stop('لا يوجد قالب بهذا الاسم.')
        f = work_dir(p) / 'look.json'
        f.write_text(json.dumps(read_json(f) | json.loads(t['look']) | {'template': a.name}, ensure_ascii=False, indent=1), encoding='utf-8')
        con.execute('UPDATE posts SET template=? WHERE id=?', (a.name, p['id']))
        con.commit()
        print('هذا العمل على القالب. ' + ('مسموح أن نكمل.' if not gate(con, p := need_post(con, a.brand, a.work), 'produce') else 'سجّل موافقة صاحب الوكالة: choose ثم approve look.'))
        return
    ok = last_approval(con, p, 'look')
    if not (ok and ok['answer'] == 'yes'):
        raise Stop('نحفظ القالب بعد أن يختار صاحب الوكالة شكله.')
    look = {k: v for k, v in read_json(work_dir(p) / 'look.json').items() if k not in ('topic', 'creative_key', 'opening', 'ask', 'length_s', 'template')}
    if not look:
        raise Stop('look.json فارغ.')
    d = brand_dir(a.brand) / 'templates' / a.name
    d.mkdir(parents=True, exist_ok=True)
    (d / 'template.json').write_text(json.dumps({'name': a.name, 'from': p['folder'], 'owner_said': ok['words'], 'keeps': look, 'free_every_time': ['القصة', 'المشهد', 'الحركة', 'البداية', 'النهاية']}, ensure_ascii=False, indent=1), encoding='utf-8')
    for f in (work_dir(p) / 'directions').glob('picked*'):
        shutil.copy2(f, d / f.name)
    con.execute('INSERT OR REPLACE INTO templates VALUES(?,?,?,?,?)', (a.brand, a.name, p['id'], json.dumps(look, ensure_ascii=False), now()))
    con.execute('UPDATE posts SET template=? WHERE id=?', (a.name, p['id']))
    con.commit()
    print(f'حُفظ القالب «{a.name}»: {d}')


def c_add(con, a):
    need_brand(con, a.brand)
    v = {}
    for kv in a.pairs:
        k, _, x = kv.partition('=')
        v[k] = x
    if a.table == 'funnel':
        v = {'post_id': need_post(con, a.brand, v.pop('work'))['id'], 'at': now(), **v}
    else:
        v = {'seen_at': now(), **v}
    cols = {r[1] for r in con.execute(f'PRAGMA table_info({a.table})')} - {'id', 'brand'}
    if set(v) - cols:
        raise Stop('خانات غير معروفة: ' + '، '.join(set(v) - cols) + '. المعروف: ' + '، '.join(sorted(cols)))
    put(con, a.table, brand=a.brand, **v)
    print('حُفظ.')


def c_question(con, a):
    """What any expert needs found out, or only the owner knows. It waits here, so it is not lost in a reply."""
    need_brand(con, a.brand)
    if a.do == 'add':
        t = (a.text or '').strip()
        if not re.search(r'[؟?]$', t):   # a statement asks to be confirmed, a question asks to be answered
            raise Stop('اكتبه سؤالاً مفتوحاً ينتهي بعلامة استفهام، لا رأياً نبحث عما يثبته.')
        if one(con, 'SELECT 1 FROM questions WHERE brand=? AND text=? AND closed IS NULL', a.brand, t):
            raise Stop('هذا السؤال ينتظر جواباً من قبل.')
        n = put(con, 'questions', brand=a.brand, post_id=need_post(con, a.brand, a.work)['id'] if a.work else None, asker=a.by, text=t, at=now(), to_owner=int(a.to == 'owner'))
        print(f'سُجّل السؤال رقم {n}. ' + ('المدير يسأل عنه صاحب الوكالة.' if a.to == 'owner' else 'الباحث يجده في حقيبته.'))
    elif a.do == 'done':
        q = one(con, 'SELECT * FROM questions WHERE brand=? AND id=? AND closed IS NULL', a.brand, a.id)
        if not q:
            raise Stop('لا يوجد سؤال مفتوح بهذا الرقم.')
        if q['to_owner']:   # nobody answers for the owner
            if not (a.words or '').strip():
                raise Stop('هذا السؤال لصاحب الوكالة. اسأله ببطاقة، ثم انسخ جوابه كما هو: --words')
            find_words(con, a.words, q['at'])
            a.answer = f'قال صاحب الوكالة: «{a.words.strip()}»' + (f'. {a.answer.strip()}' if (a.answer or '').strip() else '')
        elif not (a.answer or '').strip():
            raise Stop('أين الجواب؟ --answer "studies/people.md: الجواب بجملة"، أو "لم أجد: أين بحثت".')
        con.execute('UPDATE questions SET answer=?, closed=? WHERE id=?', (a.answer, now(), q['id']))
        con.commit()
        print('أُغلق السؤال، والجواب يصل إلى من سأل.' + (' وإذا كان يبقى صحيحاً فاكتبه في brand.md أيضاً.' if q['to_owner'] else ''))
    else:
        print('\n'.join(question_line(q) for q in con.execute('SELECT * FROM questions WHERE brand=? AND closed IS NULL ORDER BY id', (a.brand,))) or 'لا سؤال مفتوح.')


def c_study(con, a):
    """Reads a study the way a strict editor would: every quote and link must be in what was kept."""
    need_brand(con, a.brand)
    f = brand_dir(a.brand) / 'studies' / (a.file.removeprefix('studies/').removesuffix('.md') + '.md')
    if not f.exists():
        raise Stop(f'لا توجد دراسة بهذا الاسم: {f.name}')
    stop, look = find.study(a.brand, f.read_text(encoding='utf-8-sig'))
    print('\n'.join(['للنظر:'] + ['- ' + x for x in look]) if look else 'لا ملاحظات.')
    if stop:
        raise Stop('لم تمر الدراسة:\n- ' + '\n- '.join(stop))
    print('مرت: كل اقتباس ورابط موجود في ما حفظناه. هل المعنى صحيح؟ هذا عليك.')


def c_kit(con, a):
    """What the owner needs to publish from the phone."""
    p = need_post(con, a.brand, a.work)
    why = gate(con, p, 'publish')
    if why:
        raise Stop('لا يُسلَّم للنشر:\n- ' + '\n- '.join(why))
    d, post = work_dir(p), read_json(work_dir(p) / 'post.json')
    k = d / 'للنشر'
    shutil.rmtree(k, ignore_errors=True)
    shutil.copytree(d / 'out', k)
    tags = ' '.join('#' + t.lstrip('#') for t in post.get('hashtags', [])[:5])
    if (post.get('caption') or '').strip():
        (k / 'النص.txt').write_text(post['caption'] + ('\n\n' + tags if tags else '') + '\n', encoding='utf-8')
    phone = str(post.get('on_phone') or '').strip()
    (k / 'اقرأني.txt').write_text(f"الموعد: {when(p['due']) if p['due'] else post.get('when') or 'أي وقت تختاره'}\nالنوع: {KINDS.get(p['kind'], '؟')}{' (تجريبي أولاً)' if p['trial'] else ''}\n{f'تضيفه أنت من الهاتف: {phone}' + chr(10) if phone else ''}وسم الذكاء الاصطناعي: {'فعّله' if post.get('ai_label') else 'لا يحتاج'}\nبعد النشر أرسل لي الرابط.\n", encoding='utf-8')
    print(k)


def c_doc(con, a):
    """Print one part of the constitution instead of loading all of it."""
    t = (core.ENGINE / 'knowledge' / 'دستور الوكالة.md').read_text(encoding='utf-8').split('\n')
    heads = [(i, len(l) - len(l.lstrip('#')), l.lstrip('# ')) for i, l in enumerate(t) if re.match(r'#{2,3} ', l)]
    if not a.part:
        print('\n'.join('  ' * (lv - 2) + h for _, lv, h in heads))
        return
    hit = [h for h in heads if (h[1] == 2 and h[2].startswith(a.part + '.')) or (not a.part.isdigit() and a.part in h[2])]
    if not hit:
        raise Stop('لا توجد فقرة بهذا الاسم. شغّل doc وحده لترى العناوين.')
    i, lv, _ = hit[0]
    end = next((j for j, l2, _ in heads if j > i and l2 <= lv), len(t))
    print('\n'.join(t[i:end]).strip())


def c_check(con, a):
    import check
    p = need_post(con, a.brand, a.work)
    r = check.run(core.HOME, p, work_dir(p))
    v = version(p)
    if v:
        put(con, 'verdicts', brand=a.brand, post_id=p['id'], kind='check', passed=int(not r['stop']), why='؛ '.join(r['stop']) or 'مرّ', version=v, at=now())
    print('\n'.join(['يوقف النشر:'] + ['- ' + x for x in r['stop']] if r['stop'] else ['لا يوجد ما يوقف النشر آلياً.']))
    print('\n'.join(['للنظر:'] + ['- ' + x for x in r['look']] if r['look'] else []))
    if r.get('sheet'):
        print('افتحها وانظر إليها بعينك:', r['sheet'])
    if r['stop']:
        sys.exit(2)


def c_pack(con, a):
    p = need_post(con, a.brand, a.work) if a.work else None
    body, sizes, empty = pack(con, a.expert, a.brand, p, a.ask)
    if a.list:   # for people: what goes in, how big, and what stays out
        print(f'حقيبة {a.expert}:')
        print('\n'.join(f'- {t}: {n} حرف' for t, n in sizes))
        print(f'المجموع: {sum(n for _, n in sizes)} حرف.\nفارغ الآن: {"، ".join(empty) or "لا شيء"}\nلا يدخل له: {BAGS[a.expert][1]}')
        return
    put(con, 'bags', brand=a.brand, post_id=p['id'] if p else None, expert=a.expert, parts=json.dumps(dict(sizes), ensure_ascii=False), chars=len(body), at=now())
    print(body + (f'\n\n---\nلا يوجد بعد: {"، ".join(empty)}.' if empty else ''))


def c_calc(con, a):
    fn = getattr(F, a.name, None)
    if not callable(fn) or a.name == 'median':
        raise Stop('المعادلات: ' + '، '.join(n for n in dir(F) if callable(getattr(F, n)) and n[0] != '_' and n != 'median'))
    args = [[float(y) for y in x.split(',')] if ',' in x else float(x) for x in a.args]
    r = fn(*args)
    print(r if isinstance(r, bool) or r is None else f'{r:g}' if abs(r) < 1e6 else f'{r:.0f}')


def parser():
    ap = argparse.ArgumentParser(description='ذاكرة الوكالة وبوابتها')
    sp = ap.add_subparsers(dest='cmd', required=True)

    def cmd(name, fn, hlp, *pos):
        x = sp.add_parser(name, help=hlp)
        for q in pos:
            x.add_argument(q)
        x.set_defaults(fn=fn)
        return x
    x = cmd('brand', c_brand, 'براند جديد أو القائمة'); x.add_argument('do', choices=['new', 'list']); x.add_argument('name', nargs='?'); x.add_argument('--kind')
    x = cmd('work', c_work, 'عمل جديد، أو نوعه وطريقة حكيه، أو حفظ شكله، أو تسجيل نشره، أو بداية تمويله'); x.add_argument('do', choices=['new', 'form', 'look', 'posted', 'paid']); x.add_argument('brand'); x.add_argument('slug')
    x.add_argument('--kind', help='، '.join(KINDS)); x.add_argument('--style', help='طريقة الحكي: ' + '، '.join(STYLES)); x.add_argument('--why', help='لماذا يناسبان هذه الفكرة'); x.add_argument('--topic'); x.add_argument('--source'); x.add_argument('--trial', action='store_true'); x.add_argument('--url'); x.add_argument('--at'); x.add_argument('--idea', type=int, help='رقم الفكرة التي صارت هذا العمل')
    x = cmd('idea', c_idea, 'بنك الأفكار: أضف، اعرض ما ينتظر، خذ لعمل موجود، أو اترك بسبب'); x.add_argument('do', choices=['add', 'list', 'take', 'drop']); x.add_argument('brand'); x.add_argument('id', nargs='?', type=int)
    x.add_argument('--text'); x.add_argument('--why'); x.add_argument('--send', help='من يرسلها لمن'); x.add_argument('--bold', action='store_true'); x.add_argument('--work')
    x.add_argument('--kind', help='، '.join(KINDS)); x.add_argument('--style', help='، '.join(STYLES)); x.add_argument('--fit', help='لماذا يناسبها هذا النوع')
    x = cmd('status', c_status, 'أين وصل كل عمل'); x.add_argument('brand', nargs='?')
    x = cmd('choose', c_choose, 'سجّل ما عرضناه ولماذا، قبل السؤال', 'brand', 'work'); x.add_argument('--shown', required=True, help='أسماء الاتجاهات وبينها |'); x.add_argument('--suggest', required=True); x.add_argument('--why', required=True)
    x.add_argument('--basis', required=True, choices=['أرقامنا', 'دراسة', 'نوع البزنس', 'إحساس']); x.add_argument('--sure', type=int, required=True)
    x = cmd('approve', c_approve, 'سجّل موافقة صاحب الوكالة بكلماته'); x.add_argument('what', choices=['plan', 'look', 'publish', 'spend', 'direction', 'autonomy']); x.add_argument('brand')
    x.add_argument('--work', action='append'); x.add_argument('--words', required=True); x.add_argument('--answer', choices=['yes', 'no'], default='yes'); x.add_argument('--picked'); x.add_argument('--kind', help='إذا اختار اتجاهاً بنوع آخر'); x.add_argument('--style')
    x.add_argument('--amount', type=float); x.add_argument('--currency'); x.add_argument('--level', type=int)
    x = cmd('plan', c_plan, 'جدول النشر: ضع عملاً في موعد أو انقله، اعرض الجدول، أو أخرج منه عملاً'); x.add_argument('do', choices=['add', 'show', 'drop']); x.add_argument('brand'); x.add_argument('work', nargs='?'); x.add_argument('--at', help='2026-12-31T19:00')
    x = cmd('gate', c_gate, 'هل مسموح أن نبدأ؟', 'brand', 'work'); x.add_argument('step', choices=['produce', 'publish'])
    x = cmd('check', c_check, 'الفحص الآلي للملف النهائي', 'brand', 'work')
    x = cmd('verdict', c_verdict, 'حكم المدقق أو المراجع', 'brand', 'work'); x.add_argument('kind', choices=['facts', 'review']); x.add_argument('result', choices=['pass', 'fail']); x.add_argument('--why', required=True); x.add_argument('--grade', type=int, choices=range(1, 6), help='درجة المراجع')
    x = cmd('saw', c_saw, 'ما رآه المراجع قبل أن يقرأ أي شيء عن العمل', 'brand', 'work'); x.add_argument('--text', required=True)
    x = cmd('fact', c_fact, 'جدول الادعاءات: اعرض، أضف، غيّر الكلام، احكم، احذف، أو سجّل تصحيح خطأ منشور'); x.add_argument('do', choices=['list', 'add', 'change', 'judge', 'drop', 'fixed']); x.add_argument('brand'); x.add_argument('work'); x.add_argument('n', nargs='?', type=int, help='رقم الادعاء')
    x.add_argument('--claim'); x.add_argument('--source'); x.add_argument('--note', help='صياغة بديلة أو ملاحظة'); x.add_argument('--verdict', choices=JUDGED); x.add_argument('--who', help='من قال الجملة، كما في الصفحة'); x.add_argument('--proof', help='الجملة التي تثبته، كما هي في المصدر'); x.add_argument('--until', help='آخر يوم يبقى فيه صحيحاً'); x.add_argument('--how', help='كيف صححناه')
    x = cmd('predict', c_predict, 'توقع مكتوب قبل النشر', 'brand', 'work'); x.add_argument('--metric', default='strength', choices=['strength', 'views', 'orders', 'send', 'save', 'stay', 'reply', 'shares', 'follows']); x.add_argument('--at-least', type=float, required=True)
    x.add_argument('--chance', type=int, required=True); x.add_argument('--why', required=True)
    x = cmd('numbers', c_numbers, 'أدخل أرقام منشور، أو ملف CSV', 'brand'); x.add_argument('work', nargs='?'); x.add_argument('--file'); x.add_argument('--at')
    for k in NUM:
        x.add_argument('--' + k.replace('_', '-'), type=float)
    x = cmd('advise', c_advise, 'ماذا تقول أرقامنا عن كل اختيار', 'brand'); x.add_argument('--at', default='7d', choices=['7d', '24h']); x.add_argument('--json', action='store_true'); x.add_argument('--top', type=int, default=12)
    x.add_argument('--by', default='views', choices=list(SIGNS), help='المقياس')
    x = cmd('account', c_account, 'أرقام الحساب نفسه لفترة', 'brand'); x.add_argument('--at'); x.add_argument('--days', type=int, default=7)
    for k in ('followers', 'gained', 'viewers', 'visits', 'messages', 'orders'):
        x.add_argument('--' + k, type=int)
    x = cmd('report', c_report, 'أرقام التقرير الأسبوعي', 'brand'); x.add_argument('--days', type=int, default=7)
    x = cmd('lesson', c_lesson, 'درس جديد أو تكراره'); x.add_argument('do', choices=['add', 'hit', 'miss', 'drop']); x.add_argument('--brand', help='اسم البراند أو general'); x.add_argument('--text'); x.add_argument('--source'); x.add_argument('--id', type=int)
    x = cmd('template', c_template, 'احفظ قالباً باسمه أو اعرض القوالب'); x.add_argument('do', choices=['save', 'list', 'use']); x.add_argument('brand'); x.add_argument('--name'); x.add_argument('--work')
    x = cmd('add', c_add, 'سجّل منافساً أو رحلة بيع'); x.add_argument('table', choices=['competitors', 'funnel']); x.add_argument('brand'); x.add_argument('pairs', nargs='+', help='خانة=قيمة')
    x = cmd('question', c_question, 'سؤال ينتظر الباحث أو صاحب الوكالة: أضف، اعرض، أغلق'); x.add_argument('do', choices=['add', 'list', 'done']); x.add_argument('brand'); x.add_argument('id', nargs='?', type=int); x.add_argument('--text'); x.add_argument('--work'); x.add_argument('--by', help='من يسأل'); x.add_argument('--answer'); x.add_argument('--to', choices=['researcher', 'owner'], default='researcher', help='من يعرف الجواب'); x.add_argument('--words', help='جواب صاحب الوكالة كما قاله')
    x = cmd('study', c_study, 'افحص دراسة: كل اقتباس ورابط محفوظ، وكل نتيجة بدرجة ثقة', 'brand', 'file')
    x = cmd('kit', c_kit, 'حقيبة النشر من الهاتف', 'brand', 'work')
    x = cmd('pack', c_pack, 'حقيبة خبير: كل ما يحتاجه لهذا العمل، ولا شيء غيره'); x.add_argument('expert', choices=['manager', 'researcher', 'creative', 'fact-checker', 'producer', 'reviewer', 'analyst', 'ads'])
    x.add_argument('brand'); x.add_argument('work', nargs='?'); x.add_argument('--ask', help='السؤال المطلوب، أو رقمه إذا كان من أسئلة الفريق'); x.add_argument('--list', action='store_true', help='اعرض ما يدخل وحجمه فقط')
    x = cmd('doc', c_doc, 'اقرأ فقرة من الدستور'); x.add_argument('part', nargs='?')
    x = cmd('calc', c_calc, 'معادلات الفقرة 8'); x.add_argument('name'); x.add_argument('args', nargs='*')
    return ap


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding='utf-8')
    a = parser().parse_args(argv)
    con = db()
    try:
        a.fn(con, a)
    except Stop as e:
        print(e, file=sys.stderr)
        sys.exit(2)
    except sqlite3.IntegrityError as e:
        print('موجود من قبل أو ناقص:', e, file=sys.stderr)
        sys.exit(2)
    finally:
        con.close()


if __name__ == '__main__':
    main()
