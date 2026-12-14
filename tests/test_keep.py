"""notes/keep.md 의 한 줄 = 테스트 하나. 지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다.

- 테스트 이름의 키(A01 …)는 keep.md 의 묶음 글자와 줄 순서다. 줄 안의 「테스트 데이터 필요」는 b · c 로 이어 붙였다.
- 확인은 유저가 보는 글 · 순서 · 링크로 한다(tests/htmlview.py). 집합만 비교한다고 적힌 곳(검색)은 순서를 보지 않는다.
- 원본의 버그는 고치지 않고 지키며, 테스트 위에 「원본 버그 유지」로 표시했다. 목록:
    E03  화·목은 영업 중이어도 closed (저장된 요일 TUES/THUR 와 코드의 TUE/THU 가 어긋남)
    C03  태그 링크 끝에 `/`가 없어 한 번 이동(301)한다
    D06  빵이 2개 이상이면 쪽이 1개뿐이어도 쪽 이동 링크가 나온다
    D06  쪽 이동 링크 주소가 `?page=&page=2`처럼 이상하다
    G03  입력 오류는 Subject 칸의 오류만 화면에 나온다(나머지 칸의 오류는 안 보임)
    H01  Gallery 화면에 이미지 제목 아래 빈 글이 끼어 있다
    F00  검색은 결과 쪽 이동 링크가 없다(쪽은 주소로만 바뀐다)
- 임베드 블록(H03)은 초기 데이터에 없고 만들려면 외부 네트워크가 필요해서 제외했다.
- 지도가 그려지는지 · ☰ 단추가 열리고 닫히는지(A04, E04)는 브라우저로만 확인된다. 여기서는 필요한 부품이 있는지만 본다.
- 시각은 bakerydemo.locations.models 의 datetime 을 고정해서 본다(원본 코드가 거기서 now()를 부른다).
"""
import datetime as dt
import re
from unittest import mock

from django.apps import apps
from django.contrib.staticfiles import finders
from django.core import mail
from django.conf import settings
from django.test import Client

from . import htmlview as hv
from .base_case import KeepCase
from .compat import Collection, Image, Page, Query

VALID = {'subject': 'Hi', 'your_name': 'Kim', 'your_email': 'kim@example.com',
         'purpose': 'Question', 'body': 'Hello there'}
BAD_FORMS = {
    'Subject 빈칸': dict(VALID, subject=''),
    'Your Name 빈칸': dict(VALID, your_name=''),
    'Your Email 빈칸': dict(VALID, your_email=''),
    'Purpose 빈칸': dict(VALID, purpose=''),
    'Body 빈칸': dict(VALID, body=''),
    'Your Email not-email': dict(VALID, your_email='not-email'),
    'Purpose Bogus': dict(VALID, purpose='Bogus'),
}
TAGS = ['baking', 'dessert', 'fermentation', 'fire', 'grain', 'sandwich', 'soda', 'yeast']
MENU_PAGES = ['/', '/blog/', '/blog/wild-yeast/', '/breads/anadama-bread/',
              '/about/', '/locations/akranes/']
DAYS = {'MON': (2026, 12, 14), 'TUE': (2026, 12, 15), 'WED': (2026, 12, 16),
        'THU': (2026, 12, 17), 'FRI': (2026, 12, 18), 'SAT': (2026, 12, 19),
        'SUN': (2026, 12, 20)}


def section_after(lines, start, end=None):
    i = lines.index(start)
    j = lines.index(end, i + 1) if end else len(lines)
    return lines[i + 1:j]


class KeepTests(KeepCase):
    # ------------------------------------------------------------------ A
    def test_A01_logo_goes_home(self):
        resp = self.get('/about/')
        logo = hv.find(hv.root_of(resp), tag='a', cls='logo')
        href = logo.attrs['href']
        home = self.get(href)
        self.check('A01', {'logo': [hv.text(logo), href], 'home': {
            'status': home.status_code,
            'h1': hv.headings(hv.main_of(home), 'h1')}})

    def test_A02_top_menu(self):
        self.check('A02', [[i['text'], i['href']] for i in hv.nav_items(self.get('/'))])

    def test_A03_active_menu(self):
        self.check('A03', {u: [i['text'] for i in hv.nav_items(self.get(u)) if i['active']]
                           for u in MENU_PAGES})

    def test_A04_menu_toggle_parts(self):
        # ☰ 단추가 열리고 닫히는 동작은 브라우저로 확인한다. 여기서는 필요한 부품만 본다.
        resp = self.get('/')
        root = hv.root_of(resp)
        btn = hv.find(root, tag='button', cls='navbar-toggle')
        target = btn.attrs.get('data-target', '').lstrip('#')
        scripts = [n.attrs['src'] for n in hv.find_all(root, tag='script', attr='src')]
        local = [s for s in scripts if s.startswith(settings.STATIC_URL)]
        self.check('A04', {
            'label': btn.attrs.get('aria-label'),
            'target_exists': hv.find(root, id=target) is not None,
            'scripts': local,
            'script_files_exist': [bool(finders.find(s[len(settings.STATIC_URL):])) for s in local]})

    def test_A05_dropdown_menu(self):
        # 초기 데이터에는 하위 메뉴가 없어 테스트 데이터를 만든다
        before = [i['sub'] for i in hv.nav_items(self.get('/'))]
        child = self.add_bread('Menu child bread')
        child.show_in_menus = True
        child.save()
        after = hv.nav_items(self.get('/'))
        self.check('A05', {'before': before, 'after': [[i['text'], i['sub']] for i in after]})

    def test_A06_breadcrumbs(self):
        self.check('A06', {u: hv.breadcrumbs(self.get(u)) for u in MENU_PAGES})

    def test_A07_footer(self):
        self.check('A07', {u: hv.footer(self.get(u)) for u in ['/', '/about/', '/blog/']})

    def test_A08_not_found(self):
        self.check('A08', {u: hv.page_view(self.get(u)) for u in ['/nope/', '/blog/nope/']})

    def test_A09_search_box(self):
        root = hv.root_of(self.get('/'))
        form = hv.find(root, tag='form', cls='search')
        box = hv.find(form, tag='input')
        sent = self.get('/search', {'q': 'yeast'})
        done = self.get('/search', {'q': 'yeast'}, follow=True)
        self.check('A09', {
            'form': [form.attrs.get('action'), form.attrs.get('method'), box.attrs.get('name')],
            'redirect': hv.page_view(sent),
            'result': self.search_hits(done)})

    # ------------------------------------------------------------------ B
    def home_parts(self):
        main = hv.main_of(self.get('/'))
        ls = hv.lines(main)
        first_h2 = hv.text(hv.find(main, tag='h2'))
        pre = ls[:ls.index(first_h2)]
        cta = pre.index('Learn more about Wagtail')
        sections, cur = [], None
        for n in [main] + list(hv.walk(main)):
            if n is main:
                continue
            if n.tag == 'h2':
                cur = {'title': hv.text(n), 'links': []}
                sections.append(cur)
            elif (n.tag == 'a' and cur is not None and n.attrs.get('href', '').startswith('/')
                  and hv.text(n)):
                cur['links'].append([hv.text(n), n.attrs['href']])
        return pre, cta, sections

    def test_B01_hero_and_cta(self):
        pre, cta, _ = self.home_parts()
        link = [l for l in hv.links(hv.main_of(self.get('/'))) if l[0] == 'Learn more about Wagtail']
        landed = self.get(link[0][1])
        self.check('B01', {'hero': pre[:cta + 1], 'cta': link,
                           'cta_opens': [landed.status_code, hv.headings(hv.main_of(landed), 'h1')]})

    def test_B02_featured_sections(self):
        _, _, sections = self.home_parts()
        self.check('B02', [[s['title'], len(s['links']), s['links']] for s in sections])

    def test_B02b_section3_cap(self):
        # 구역 3(Blog)은 6개까지만: 7번째 글을 더해도 6개
        self.add_blog('Seventh post', dt.date(2019, 4, 1), ['baking'])
        _, _, sections = self.home_parts()
        self.check('B02b', [[s['title'], len(s['links'])] for s in sections])

    def test_B03_promo(self):
        pre, cta, _ = self.home_parts()
        self.check('B03', pre[cta + 1:])

    # ------------------------------------------------------------------ C
    def blog_titles(self, resp):
        return hv.headings(hv.main_of(resp), 'h2')

    def test_C01_list_order(self):
        resp = self.get('/blog/')
        self.check('C01', {'titles': self.blog_titles(resp),
                           'links': [l[1] for l in hv.links(hv.main_of(resp))
                                     if l[1].startswith('/blog/') and 'tags' not in l[1]]})

    def test_C01b_same_or_missing_date(self):
        self.add_blog('Tie A', dt.date(2019, 3, 21))
        self.add_blog('Tie B', dt.date(2019, 3, 21))
        self.add_blog('No date', None)
        self.check('C01b', self.blog_titles(self.get('/blog/')))

    def test_C02_tag_list(self):
        main = hv.main_of(self.get('/blog/'))
        self.check('C02', [l for l in hv.links(main) if '/tags/' in l[1]])

    # 원본 버그 유지(C03): 태그 링크 끝에 `/`가 없어 301을 한 번 거쳐 목록이 열린다
    def test_C03_tag_click(self):
        out = {}
        for t in TAGS:
            resp = self.get('/blog/tags/%s' % t, follow=True)
            out[t] = {'chain': resp.redirect_chain, 'status': resp.status_code,
                      'viewing': [l for l in hv.lines(hv.main_of(resp)) if l.startswith('Viewing')],
                      'titles': self.blog_titles(resp)}
        # 링크가 실제로 가리키는 주소
        out['hrefs'] = [l[1] for l in hv.links(hv.main_of(self.get('/blog/'))) if '/tags/' in l[1]]
        self.check('C03', out)

    def test_C04_unknown_tag(self):
        resp = self.get('/blog/tags/nope/', follow=True)
        self.check('C04', {'chain': resp.redirect_chain, 'status': resp.status_code,
                           'messages': hv.messages(resp)})

    def test_C05_no_tag_redirects(self):
        resp = self.get('/blog/tags/')
        self.check('C05', hv.page_view(resp))

    def test_C06_card_text(self):
        self.check('C06', hv.lines(hv.main_of(self.get('/blog/'))))

    def test_C07_detail(self):
        slugs = ['wild-yeast', 'bread-circuses', 'icelandic-baking', 'joy-baking-soda',
                 'sliced-bread', 'desserts-benefits']
        out = {s: hv.page_view(self.get('/blog/%s/' % s)) for s in slugs}
        btn = [l for l in out['wild-yeast']['links'] if '/tags/' in l[1]]
        out['wild-yeast tag buttons open'] = [
            [l[0], self.get(l[1], follow=True).status_code] for l in btn]
        self.check('C07', out)

    def test_C08_no_posts(self):
        for p in list(Page.objects.filter(slug__in=[
                'wild-yeast', 'bread-circuses', 'icelandic-baking',
                'joy-baking-soda', 'sliced-bread', 'desserts-benefits'])):
            p.delete()
        self.check('C08', hv.page_view(self.get('/blog/')))

    # ------------------------------------------------------------------ D
    def bread_titles(self, resp):
        return hv.headings(hv.main_of(resp), 'h2')

    def test_D01_list_order(self):
        resp = self.get('/breads/')
        self.check('D01', {'titles': self.bread_titles(resp),
                           'links': [l[1] for l in hv.links(hv.main_of(resp)) if l[1].startswith('/breads/')]})

    def test_D01b_page_size_boundary(self):
        out = {}
        for total in (12, 13):
            while len(Page.objects.filter(slug__startswith='extra-bread')) < total - 11:
                self.add_bread('Extra bread %d' % len(Page.objects.filter(slug__startswith='extra-bread')),
                               n=len(Page.objects.filter(slug__startswith='extra-bread')))
            out[total] = {str(p): self.bread_titles(self.get('/breads/', {'page': p})) for p in (1, 2)}
        self.check('D01b', out)

    def test_D02_bad_page_numbers(self):
        self.check('D02', {p: self.bread_titles(self.get('/breads/', {'page': p}))
                           for p in ('1', 'abc', '2', '99')})

    def test_D03_card_text(self):
        self.check('D03', hv.lines(hv.main_of(self.get('/breads/'))))

    def test_D04_detail(self):
        out = {s: hv.page_view(self.get('/breads/%s/' % s))
               for s in ('anadama-bread', 'anpan', 'bolani')}
        self.check('D04', out)

    def test_D04b_detail_with_ingredients(self):
        from bakerydemo.breads.models import BreadIngredient, BreadPage
        names = list(BreadIngredient.objects.order_by('name').values_list('name', flat=True))[:2]
        page = BreadPage.objects.get(slug='anadama-bread')
        for ing in BreadIngredient.objects.filter(name__in=names):
            page.ingredients.add(ing)
        page.save()
        bare = self.add_bread('Bare bread')
        self.check('D04b', {
            'ingredient_names': names,
            'with': hv.lines(hv.main_of(self.get('/breads/anadama-bread/'))),
            'without_origin_type_ingredients': hv.lines(hv.main_of(self.get(bare.url)))})

    def test_D05_open_detail(self):
        out = {}
        for title, href in [(l[0], l[1]) for l in hv.links(hv.main_of(self.get('/breads/')))
                            if l[1].startswith('/breads/')]:
            resp = self.get(href)
            out[href] = [resp.status_code, hv.headings(hv.main_of(resp), 'h1')]
        self.check('D05', out)

    # 원본 버그 유지(D06): 쪽이 1개뿐이어도 빵이 2개 이상이면 쪽 이동이 나오고, 링크 주소도 이상하다
    def test_D06_pagination_links(self):
        out = {'11': self.pagination(self.get('/breads/'))}
        self.add_bread('Extra bread A', n=1)
        self.add_bread('Extra bread B', n=2)
        out['13'] = self.pagination(self.get('/breads/'))
        out['13 page 2'] = self.pagination(self.get('/breads/', {'page': 2}))
        for keep in (2, 1):
            rows = Page.objects.filter(depth=4, url_path__startswith='/home/breads/').order_by('path')
            for p in list(rows)[keep:]:
                p.delete()
            out[str(keep)] = self.pagination(self.get('/breads/'))
        self.check('D06', out)

    def pagination(self, resp):
        nav = [n for n in hv.find_all(hv.root_of(resp), tag='nav') if n.attrs.get('role') == 'pagination']
        return [{'text': hv.lines(n), 'hrefs': [a.attrs.get('href') for a in hv.find_all(n, tag='a')]}
                for n in nav]

    # ------------------------------------------------------------------ E
    def test_E01_location_list(self):
        main = hv.main_of(self.get('/locations/'))
        self.check('E01', {'text': hv.lines(main), 'links': hv.links(main)})

    def test_E02_opening_hours(self):
        out = {}
        for slug in ('akranes', 'reykjavik', 'hofn', 'new-york', 'london', 'wellington'):
            ls = hv.lines(hv.main_of(self.get('/locations/%s/' % slug)))
            out[slug] = section_after(ls, 'Opening hours', 'Address')
        self.check('E02', out)

    def status_at(self, day, hh, mm, slug='akranes'):
        y, m, d = DAYS[day]

        class Fake(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return dt.datetime(y, m, d, hh, mm)

        with mock.patch('bakerydemo.locations.models.datetime', Fake):
            ls = hv.lines(hv.main_of(self.get('/locations/%s/' % slug)))
        return [l for l in ls if 'currently' in l]

    # 원본 버그 유지(E03): 화·목은 영업 중이어도 closed
    def test_E03_open_status(self):
        cases = [('MON', 12, 0), ('MON', 9, 0), ('MON', 18, 0), ('MON', 8, 59), ('MON', 18, 1),
                 ('TUE', 12, 0), ('WED', 12, 0), ('THU', 12, 0), ('FRI', 12, 0),
                 ('SAT', 12, 0), ('SUN', 12, 0)]
        self.check('E03', {'%s %02d:%02d' % c: self.status_at(*c) for c in cases})

    def test_E04_address_and_map_parts(self):
        resp = self.get('/locations/akranes/')
        root = hv.root_of(resp)
        html = resp.content.decode('utf-8')
        addr = hv.find(root, tag='address')
        self.check('E04', {
            'address': hv.lines(addr),
            'map_script_hosts': sorted(set(re.findall(r'src="https://([^/"]+)', html))),
            'lat_lng_in_script': re.findall(r'(lat|lng):\s*([-\d.]+)', html)[:2],
            'map_box': hv.find(root, id='map') is not None})

    # ------------------------------------------------------------------ F
    def search_hits(self, resp):
        """[[「Blog post:」 · 「Location:」 · 「Bread」 + 제목, 주소]] — 순서는 비교하지 않으려고 정렬한다."""
        main = hv.main_of(resp)
        return sorted([hv.text(h), hv.find(h, tag='a').attrs['href']]
                      for h in hv.find_all(main, tag='h4'))

    def search(self, q, **kw):
        data = {'q': q}
        data.update(kw)
        return self.get('/search/', data)

    def test_F01_search_box_to_results(self):
        resp = self.search('yeast')
        self.check('F01', {'status': resp.status_code,
                           'lines': hv.lines(hv.main_of(resp))[:2],
                           'hits': self.search_hits(resp)})

    def test_F02_result_kinds(self):
        self.check('F02', {q: self.search_hits(self.search(q))
                           for q in ('yeast', 'Icelandic', 'Reykjavik', 'Anadama', 'bread')})

    def test_F03_no_results(self):
        self.check('F03', {q: hv.lines(hv.main_of(self.search(q)))
                           for q in ('zzzz', 'street', '')})

    def test_F04_unpublished_hidden(self):
        before = self.search_hits(self.search('Anpan'))
        page = Page.objects.get(slug='anpan')
        page.live = False
        page.save()
        self.check('F04', {'before': before, 'after': self.search_hits(self.search('Anpan'))})

    # 원본 버그 유지(F00): 결과 쪽 이동 링크가 없어 쪽은 주소(?page=)로만 바꾼다
    def test_F05_page_size(self):
        out = {}
        for total in (10, 11):
            # 'Zucchini'는 원래 글 한 편(Sliced Bread)에도 걸려서, 빵은 total-1개를 만든다
            while Page.objects.filter(slug__startswith='zucchini').count() < total - 1:
                n = Page.objects.filter(slug__startswith='zucchini').count()
                self.add_bread('Zucchini loaf %02d' % n, n=n)
            per_page, titles = {}, set()
            for p in ('1', '2', 'abc', '99'):
                hits = self.search_hits(self.search('Zucchini', page=p))
                per_page[p] = len(hits)
                titles |= {h[0] for h in hits}
            out[total] = {'per_page': per_page, 'all_titles': sorted(titles)}
        self.check('F05', out)

    # ------------------------------------------------------------------ G
    def contact(self, data=None, client=None, **kw):
        c = client or self.client
        return c.post('/contact-us/', data, **kw) if data is not None else c.get('/contact-us/')

    def test_G01_form_fields(self):
        resp = self.contact()
        form = hv.find(hv.root_of(resp), tag='form', attr='method')
        fields = []
        for w in hv.find_all(form, attr='aria-required'):
            ctl = [n for n in hv.walk(w) if n.tag in ('input', 'select', 'textarea')]
            fields.append({'lines': hv.lines(w), 'required': w.attrs['aria-required'],
                           'control': [(c.tag, c.attrs.get('name'), c.attrs.get('type')) for c in ctl],
                           'options': [hv.text(o) for o in hv.find_all(w, tag='option')]})
        self.check('G01', {'status': resp.status_code, 'method': form.attrs['method'], 'fields': fields})

    def test_G02_thanks(self):
        resp = self.contact(VALID)
        self.check('G02', hv.page_view(resp))

    # 원본 버그 유지(G03): 오류는 Subject 칸의 것만 화면에 나온다
    def test_G03_bad_input_no_thanks(self):
        out = {}
        for name, data in BAD_FORMS.items():
            resp = self.contact(data)
            ls = hv.lines(hv.main_of(resp))
            out[name] = {'status': resp.status_code,
                         'thanks': any(l.startswith('Thanks') for l in ls), 'lines': ls}
        self.check('G03', out)

    def test_G04_csrf(self):
        strict = Client(enforce_csrf_checks=True)
        self.check('G04', {'no_token': self.contact(VALID, client=strict).status_code,
                           'saved': self.submissions().count()})

    def submissions(self):
        form_page = Page.objects.get(slug='contact-us').specific
        return form_page.get_submission_class().objects.filter(page=form_page)

    # ------------------------------------------------------------------ G-2
    def test_G2_01_submission_saved(self):
        import json as _json
        before = self.submissions().count()
        self.contact(VALID)
        rows = self.submissions().order_by('-pk')
        data = rows[0].form_data
        if isinstance(data, str):
            data = _json.loads(data)
        self.check('G2_01', {'before': before, 'after': rows.count(), 'new': data,
                             'has_time': rows[0].submit_time is not None})

    def test_G2_02_mail(self):
        self.contact(VALID)
        self.check('G2_02', [{'to': m.to, 'from': m.from_email, 'subject': m.subject,
                              'body': m.body.splitlines()} for m in mail.outbox])

    def test_G2_03_failed_no_save_no_mail(self):
        before = self.submissions().count()
        for data in BAD_FORMS.values():
            self.contact(data)
        self.check('G2_03', {'saved': self.submissions().count() - before, 'mails': len(mail.outbox)})

    def test_G2_04_search_hits_recorded(self):
        def hits():
            return {q.query_string: q.hits for q in Query.objects.order_by('query_string')}
        before = hits()
        for q in ('yeast', 'yeast', 'chocolate'):
            self.search(q)
        self.check('G2_04', {'before': before, 'after': hits()})

    def test_G2_05_unpublished_not_in_sitemap_or_api(self):
        page = Page.objects.get(slug='anpan')
        page.live = False
        page.save()
        sitemap = self.get('/sitemap.xml').content.decode('utf-8')
        api = self.get('/api/v2/pages/', {'limit': 20, 'offset': 20}).json()
        first = self.get('/api/v2/pages/').json()
        ids = [i['id'] for i in first['items'] + api['items']]
        self.check('G2_05', {'in_sitemap': 'anpan' in sitemap, 'in_api': page.id in ids,
                             'api_total': first['meta']['total_count']})

    # ------------------------------------------------------------------ H
    # 원본 버그 유지(H01): Gallery 화면에 이미지 제목 아래 빈 글이 끼어 있다
    def test_H01_about_and_gallery(self):
        self.check('H01', {u: hv.page_view(self.get(u)) for u in ('/about/', '/gallery/')})

    def test_H02_contact_us_opens(self):
        self.check('H02', hv.page_view(self.contact()))

    def test_H03_body_blocks(self):
        # 제목 블록: 매장 두 곳 / 인용 블록: 글 한 편 / 이미지 블록: 글 한 편 / 문단: About
        urls = ['/locations/new-york/', '/locations/london/', '/blog/sliced-bread/',
                '/blog/wild-yeast/', '/about/']
        self.check('H03', {u: hv.lines(hv.main_of(self.get(u))) for u in urls})

    def test_H04_images_not_broken(self):
        import os
        from urllib.parse import urlparse
        out = {}
        for p in Page.objects.live().exclude(depth=1).order_by('path'):
            resp = self.get(p.url)
            urls = hv.image_urls(resp)
            missing = []
            for u in urls:
                path = urlparse(u).path
                if path.startswith(settings.MEDIA_URL):
                    f = os.path.join(settings.MEDIA_ROOT, path[len(settings.MEDIA_URL):])
                    if not (os.path.exists(f) and os.path.getsize(f) > 0):
                        missing.append(path)
            out[p.url] = {'status': resp.status_code, 'images': len(urls), 'missing': missing}
        self.check('H04', out)

    # ------------------------------------------------------------------ I
    def api(self, url, **params):
        resp = self.get(url, params)
        return {'status': resp.status_code, 'json': resp.json()}

    def test_I01_pages_list(self):
        self.check('I01', {'first': self.api('/api/v2/pages/'),
                           'rest': self.api('/api/v2/pages/', offset=20)})

    def test_I02_item_keys(self):
        data = self.api('/api/v2/pages/')['json']
        self.check('I02', {'item_keys': sorted({tuple(sorted(i)) for i in data['items']}),
                           'meta_keys': sorted({tuple(sorted(i['meta'])) for i in data['items']}),
                           'first': data['items'][0]})

    def test_I03_address_format(self):
        items = []
        for off in (0, 20):
            items += self.api('/api/v2/pages/', offset=off)['json']['items']
        self.check('I03', [[i['id'], i['meta']['detail_url'], i['meta']['html_url']] for i in items])

    def test_I04_filters(self):
        cases = [dict(type='blog.BlogPage'), dict(type='breads.BreadPage'), dict(search='yeast'),
                 dict(slug='reykjavik'), dict(child_of=3), dict(limit=5, offset=28)]
        out = {}
        for c in cases:
            data = self.api('/api/v2/pages/', **c)
            out[str(sorted(c.items()))] = {'status': data['status'],
                                           'total': data['json']['meta']['total_count'],
                                           'ids': [i['id'] for i in data['json']['items']]}
        self.check('I04', out)

    def test_I05_detail(self):
        self.check('I05', self.api('/api/v2/pages/62/'))

    def test_I06_errors(self):
        self.check('I06', {
            'limit=500': self.api('/api/v2/pages/', limit=500),
            'nonsense': self.api('/api/v2/pages/', nonsense=1),
            'fields=zzz': self.api('/api/v2/pages/', fields='zzz', type='blog.BlogPage'),
            'fields=date_published,tags': self.api('/api/v2/pages/', fields='date_published,tags',
                                                   type='blog.BlogPage'),
            '99999': self.api('/api/v2/pages/99999/')})

    def test_I07_images_and_documents(self):
        self.check('I07', {'images': self.api('/api/v2/images/'),
                           'images_rest': self.api('/api/v2/images/', offset=20),
                           'documents': self.api('/api/v2/documents/')})

    def test_I08_sitemap(self):
        resp = self.get('/sitemap.xml')
        locs = re.findall(r'<loc>([^<]+)</loc>', resp.content.decode('utf-8'))
        self.check('I08', {'status': resp.status_code, 'count': len(locs), 'locs': locs})

    # ------------------------------------------------------------------ J
    def test_J01_page_tree(self):
        rows = []
        for p in Page.objects.order_by('path'):
            rows.append([p.id, p.path, p.depth, p.slug, p.url_path, p.title, p.live,
                         p.show_in_menus, p.url, p.content_type.model])
        self.check('J01', rows)

    def test_J02_images(self):
        import os
        rows = []
        for im in Image.objects.order_by('id'):
            rows.append([im.id, im.title, im.collection.name, im.file.name, im.width, im.height,
                         os.path.exists(os.path.join(settings.MEDIA_ROOT, im.file.name))])
        cols = [[c.depth, c.name] for c in Collection.objects.order_by('path')]
        self.check('J02', {'images': rows, 'collections': cols})

    def test_J03_counts(self):
        names = ['blog.BlogPage', 'blog.BlogPageTag', 'breads.BreadPage', 'locations.LocationPage',
                 'locations.LocationOperatingHours', 'base.People', 'base.FormField']
        self.check('J03', {n: apps.get_model(n).objects.count() for n in names})

    def test_J04_existing_records(self):
        import json as _json
        rows = []
        for s in self.submissions():
            d = s.form_data
            rows.append(_json.loads(d) if isinstance(d, str) else d)
        self.check('J04', {'submissions': rows,
                           'queries': {q.query_string: q.hits for q in Query.objects.order_by('query_string')}})

    def test_J05_every_page_opens(self):
        out = {}
        for p in Page.objects.live().exclude(depth=1).order_by('path'):
            out[p.url] = hv.page_view(self.get(p.url))
        self.check('J05', out)

    def test_J06_original_migrations_applied(self):
        from django.db.migrations.recorder import MigrationRecorder
        rows = MigrationRecorder.Migration.objects.filter(
            app__in=['base', 'blog', 'breads', 'locations']).values_list('app', 'name')
        self.check_subset('J06', ['%s.%s' % r for r in rows])
