import shutil

from base import Base
import core


class Guard2(Base):
    def test_the_guard_judges_each_copy_by_its_own_books(self):
        import shutil
        self.work(); self.look(); folder = core.work_dir(core.need_post(core.db(), 'قهوة نهر', 'w')).name
        film = lambda home, name: f'ffmpeg -i "{home.as_posix()}/brands/قهوة نهر/content/{name}/out/a.mp4" x.png'
        self.assertIsNone(self.judge('Bash', command=film(self.h, folder)))
        self.assertIsNone(self.judge('Bash', command=film(self.h, '*-w')))   # a star that finds it
        self.assertIn('غير مسجّل', self.judge('Bash', command=film(self.h, '*-لا-يوجد')))
        other = self.h.parent / 'نسخة'; (other / 'tools').mkdir(parents=True); shutil.copy2(self.h / 'tools/agency.py', other / 'tools/agency.py')
        con = core.db(other); core.put(con, 'brands', name='قهوة نهر', kind='مقهى'); con.close()
        (other / 'brands/قهوة نهر').mkdir(parents=True)
        self.assertIn('غير مسجّل', self.judge('Bash', command=film(other, folder)))   # known here, unknown there
        self.run_('work', 'new', 'قهوة نهر', 'closed', '--kind', 'reel', '--style', 'قصة')
        self.assertIn('لا يبدأ الإنتاج', self.judge('Bash', command=film(self.h, '*-closed')))

    def test_reading_the_numbers_is_free_and_writing_them_is_not(self):
        db = 'data/agency' + '.db'
        self.assertIsNone(self.judge('Bash', command=f"python -c \"print(open('{db}', 'rb').read(9).replace(b'x', b''))\""))
        for c in (f'sqlite3 {db} "UPDATE posts SET url=1"', f'sqlite3 {db} "DELETE FROM approvals"', f'rm {db}', f'Remove-Item {db}'):
            self.assertTrue(self.judge('Bash', command=c), c)
