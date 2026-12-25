import json
from datetime import datetime, timedelta

from base import Base
import core


class Instagram(Base):
    """A pretend Instagram on this computer, answering in the documented shapes."""
    def setUp(self):
        super().setUp()
        import http.server, threading
        seen = self.seen = []
        self.status = ['IN_PROGRESS', 'FINISHED']

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def reply(s, o, code=200):
                b = json.dumps(o).encode(); s.send_response(code); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
            def do_GET(s):
                seen.append(('GET', s.path, ''))
                if 'publishing_limit' in s.path: s.reply({'data': [{'quota_usage': 0, 'config': {'quota_total': 50}}]})
                elif 'status_code' in s.path: s.reply({'status_code': self.status.pop(0) if len(self.status) > 1 else self.status[0]})
                elif 'insights' in s.path: s.reply({'data': [{'name': k, 'values': [{'value': v}]} for k, v in {'views': 5000, 'viewers': 4000, 'shares': 80, 'ig_reels_avg_watch_time': 6500, 'reels_skip_rate': 35}.items()]})
                else: s.reply({'permalink': 'https://www.instagram.com/reel/ABC/'})
            def do_POST(s):
                body = s.rfile.read(int(s.headers['Content-Length'])); seen.append(('POST', s.path, body, dict(s.headers)))
                s.reply({'success': True} if 'upload' in s.path else {'id': 'M1' if 'media_publish' in s.path else 'BOX'})
        self.srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        u = f'http://127.0.0.1:{self.srv.server_port}'
        (self.h / 'data/secrets.env').write_text(f'[قهوة نهر]\nIG_USER_ID=77\nIG_TOKEN=pretend\nIG_HOST={u}\nIG_UPLOAD_HOST={u}\n', encoding='utf-8')

    def tearDown(self):
        self.srv.shutdown(); self.srv.server_close(); super().tearDown()

    def ready(self):
        d = self.work(); self.look()
        (d / 'out').mkdir(); (d / 'out/a.mp4').write_bytes(b'film')
        (d / 'post.json').write_text(json.dumps({'caption': 'أرسله', 'hashtags': ['بغداد'], 'ai_label': True}, ensure_ascii=False), encoding='utf-8')
        con = core.db(); p = core.need_post(con, 'قهوة نهر', 'w'); v = core.version(p)
        for k in ('check', 'facts', 'review'):
            core.put(con, 'verdicts', brand='قهوة نهر', post_id=p['id'], kind=k, passed=1, why='', version=v, at=core.now())
        core.put(con, 'predictions', brand='قهوة نهر', post_id=p['id'], metric='views', at_least=1, chance=50, made_at=core.now())
        return con

    def test_nothing_leaves_without_a_yes(self):
        import instagram as I
        con = self.ready()
        with self.assertRaises(core.Stop):
            I.publish(con, 'قهوة نهر', 'w', every=0)
        self.assertEqual(self.seen, [])

    def test_publish_once_then_read_numbers(self):
        import instagram as I
        con = self.ready(); self.says('انشره الآن')
        self.run_('approve', 'publish', 'قهوة نهر', '--work', 'w', '--words', 'انشره الآن')
        self.assertEqual(I.publish(con, 'قهوة نهر', 'w', every=0), 'https://www.instagram.com/reel/ABC/')
        posts = [x for x in self.seen if x[0] == 'POST']
        self.assertEqual([x[1].split('v27.0/')[1] for x in posts], ['77/media', 'BOX', '77/media_publish'])
        from urllib.parse import parse_qs
        q = parse_qs(posts[0][2].decode())
        self.assertEqual((q['media_type'], q['upload_type'], q['is_ai_generated']), (['REELS'], ['resumable'], ['true']))
        self.assertEqual((posts[1][2], posts[1][3]['Offset'] if 'Offset' in posts[1][3] else posts[1][3]['offset']), (b'film', '0'))
        with self.assertRaises(core.Stop):
            I.publish(con, 'قهوة نهر', 'w', every=0)
        self.assertEqual(I.numbers(con, 'قهوة نهر'), 1)
        m = core.one(con, 'SELECT * FROM metrics')
        self.assertEqual((m['views'], m['avg_watch_s'], m['skip_rate']), (5000, 6.5, .35))

    def test_a_login_without_viewers_still_gives_numbers(self):
        import instagram as I
        con = core.db(); at = core.now()
        core.put(con, 'posts', brand='قهوة نهر', slug='x', folder='x', kind='reel', ig_id='M1', posted_at=at, created=at)
        real = I.Link.call
        def call(link, method, path, **q):
            if 'viewers' in str(q.get('metric')).split(','):
                raise core.Stop('رفض')
            return {'followers_count': 812} if q.get('fields') == 'followers_count' else real(link, method, path, **q)
        I.Link.call = call
        try:
            self.assertEqual((I.numbers(con, 'قهوة نهر'), I.numbers(con, 'قهوة نهر')), (1, 1))
        finally:
            I.Link.call = real
        self.assertEqual([r['followers'] for r in con.execute('SELECT * FROM account')], [812])

    def test_each_goes_out_at_its_hour_and_never_twice(self):
        import instagram as I
        con = self.ready(); self.says('انشره الآن')
        self.run_('approve', 'publish', 'قهوة نهر', '--work', 'w', '--words', 'انشره الآن')
        due = lambda h: (con.execute('UPDATE posts SET due=?', ((datetime.now() + timedelta(hours=h)).isoformat(timespec='seconds'),)), con.commit())
        go = lambda: ' '.join(I.due(con, 'قهوة نهر', every=0))
        due(1); self.assertEqual(go(), '')
        due(-5); self.assertIn('فات موعده', go()); self.assertEqual(self.seen, [])
        due(-1); real = I.Link.call
        def cut(link, method, path, **q):
            if 'media_publish' in path: raise core.Stop('انقطع')
            return real(link, method, path, **q)
        I.Link.call = cut
        try: self.assertIn('انقطع', go())
        finally: I.Link.call = real
        self.assertIn('حتى لا يُنشر مرتين', go()); self.assertIn('لم نعرف النتيجة', self.run_('status'))
        self.run_('plan', 'add', 'قهوة نهر', 'w', '--at', (datetime.now() + timedelta(hours=2)).isoformat(timespec='seconds')); con.commit()
        due(-1); self.status[:] = ['FINISHED']; self.assertIn('instagram.com/reel/ABC', go()); self.assertEqual(go(), '')

    def test_a_refused_file_is_not_published(self):
        import instagram as I
        con = self.ready(); self.status[:] = ['ERROR']; self.says('انشره الآن')
        self.run_('approve', 'publish', 'قهوة نهر', '--work', 'w', '--words', 'انشره الآن')
        with self.assertRaises(core.Stop):
            I.publish(con, 'قهوة نهر', 'w', every=0)
        self.assertFalse(any('media_publish' in x[1] for x in self.seen))
        self.assertIsNone(core.need_post(con, 'قهوة نهر', 'w')['posted_at'])
