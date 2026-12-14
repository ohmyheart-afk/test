"""지킬 기능 테스트의 바탕: 원본 서버와 같은 예제 데이터를 넣고, 기대값 파일을 읽고 쓴다.

기대값(tests/expected/*.json)은 2022년 원본(태그 legacy-start, 원본 .venv)이 실제로 낸 출력이다.
기대값을 새로 뽑는 일(KEEP_CAPTURE=1)은 원본(Django 4.0 · Wagtail 2.16)에서만 되고, 이번 한 번만 했다.
"""
import datetime as dt
import json
import os
import shutil
import tempfile
from pathlib import Path

import django
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone

from .compat import Page, Site

EXPECTED = Path(__file__).resolve().parent / 'expected'
FIXTURE_DIR = Path(settings.PROJECT_DIR) / 'base' / 'fixtures'


def _is_legacy():
    import wagtail
    return django.VERSION[:2] == (4, 0) and wagtail.VERSION[:2] == (2, 16)


class KeepCase(TestCase):
    @classmethod
    def setUpClass(cls):
        # 이미지 파일은 임시 폴더에 복사해서 쓴다(실제 media 폴더는 건드리지 않는다)
        cls._media = tempfile.mkdtemp(prefix='keep-media-')
        shutil.copytree(FIXTURE_DIR / 'media', cls._media, dirs_exist_ok=True)
        cls._override = override_settings(MEDIA_ROOT=cls._media)
        cls._override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        # load_initial_data 와 같은 순서: 기본 사이트·페이지를 지우고 예제 데이터를 넣는다
        Site.objects.filter(hostname='localhost').delete()
        for p in Page.objects.filter(title='Welcome to your new Wagtail site!'):
            p.delete()
        call_command('loaddata', str(FIXTURE_DIR / 'bakerydemo.json'), verbosity=0)
        call_command('update_index', verbosity=0)

    # ---- 기대값 ----
    def check(self, key, observed):
        observed = json.loads(json.dumps(observed, ensure_ascii=False))
        path = EXPECTED / ('%s.json' % key)
        if os.environ.get('KEEP_CAPTURE') == '1':
            if not _is_legacy():
                self.fail('기대값은 원본(Django 4.0 · Wagtail 2.16)에서만 뽑는다')
            path.write_text(json.dumps(observed, ensure_ascii=False, indent=1,
                                       sort_keys=True) + '\n', encoding='utf-8')
            return
        self.assertTrue(path.exists(), '기대값 파일이 없다: %s' % path.name)
        expected = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(expected, observed)

    def check_subset(self, key, observed_set):
        """기대값에 적힌 것이 전부 들어 있어야 한다(새로 늘어난 것은 허용)."""
        observed = sorted(set(observed_set))
        path = EXPECTED / ('%s.json' % key)
        if os.environ.get('KEEP_CAPTURE') == '1':
            if not _is_legacy():
                self.fail('기대값은 원본에서만 뽑는다')
            path.write_text(json.dumps(observed, ensure_ascii=False, indent=1) + '\n',
                            encoding='utf-8')
            return
        self.assertTrue(path.exists(), '기대값 파일이 없다: %s' % path.name)
        expected = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual([], [e for e in expected if e not in observed])

    # ---- 테스트 데이터 만들기 (원본 코드의 모델을 그대로 쓴다) ----
    @staticmethod
    def when(y, m=1, d=1, H=12, M=0):
        return timezone.make_aware(dt.datetime(y, m, d, H, M))

    def add_bread(self, title, n=0, **kw):
        from django.utils.text import slugify
        from bakerydemo.breads.models import BreadPage, BreadsIndexPage
        parent = BreadsIndexPage.objects.get()
        page = BreadPage(title=title, slug=slugify(title), live=True,
                         first_published_at=self.when(2030, 1, 1, 0, n), **kw)
        parent.add_child(instance=page)
        return page

    def add_blog(self, title, date_published=None, tags=(), **kw):
        from django.utils.text import slugify
        from bakerydemo.blog.models import BlogIndexPage, BlogPage
        parent = BlogIndexPage.objects.get()
        page = BlogPage(title=title, slug=slugify(title), live=True,
                        date_published=date_published, **kw)
        parent.add_child(instance=page)
        if tags:
            for t in tags:
                page.tags.add(t)
            page.save()
        return page

    def get(self, url, data=None, **kw):
        return self.client.get(url, data or {}, **kw)
