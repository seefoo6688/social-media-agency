
from base import Base


class Brands(Base):
    def setUp(self):
        super().setUp()
        self.run_('brand', 'new', 'تطبيق دواء', '--kind', 'تطبيق')

    def test_one_brand_never_opens_the_other(self):
        a, b = self.h / 'brands/قهوة نهر/brand.md', self.h / 'brands/تطبيق دواء/brand.md'
        self.assertIsNone(self.judge('Read', file_path=str(a)))
        self.assertIn('محادثة', self.judge('Read', file_path=str(b)))
        self.assertIn('محادثة', self.judge('Bash', command='cat "brands/تطبيق دواء/brand.md"'))
        self.assertIn('محادثة', self.judge('Bash', command='python tools/agency.py advise "تطبيق دواء"'))
        self.assertIsNone(self.judge('Read', who='a2', file_path=str(b)))
        self.assertIn('محادثة', self.judge('Read', who='a2', file_path=str(a)))

    def test_all_brands_at_once_is_stopped(self):
        self.assertIn('كل البراندات', self.judge('Grep', pattern='سعر', path=str(self.h / 'brands')))
        self.assertIn('كل البراندات', self.judge('Bash', command='cat brands/*/brand.md'))
        self.assertIn('براندان', self.judge('Bash', command='cp "brands/قهوة نهر/brand.md" "brands/تطبيق دواء/brand.md"'))
        self.assertIsNone(self.judge('Bash', command='ls brands'))

    def test_numbers_stay_apart(self):
        self.work('x')
        self.assertIn('لا يوجد عمل', self.run_('gate', 'تطبيق دواء', 'x', 'produce', ok=False))

    def test_general_lessons_carry_no_secrets(self):
        self.run_('lesson', 'add', '--brand', 'general', '--text', 'قهوة نهر تربح من الصباح', ok=False)
        self.run_('lesson', 'add', '--brand', 'general', '--text', 'وصل 45000 شخص', ok=False)
        self.run_('lesson', 'add', '--brand', 'general', '--text', 'السؤال المحرج يوقف الناس')
        self.assertIn('احتمال', (self.h / 'lessons/general.md').read_text(encoding='utf-8'))

    def test_keys_and_database_are_out_of_reach(self):
        self.assertTrue(self.judge('Read', file_path=str(self.h / 'data/secrets.env')))
        self.assertTrue(self.judge('Bash', command='cat data/secrets.env'))
        self.assertTrue(self.judge('Bash', command='sqlite3 data/agency.db "INSERT INTO approvals VALUES(1)"'))
