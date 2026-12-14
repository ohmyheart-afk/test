"""화면(HTML)에서 「유저가 보는 글 · 순서 · 링크」만 뽑는다.

태그 구조나 class 이름이 바뀌어도 깨지지 않도록, 글 줄과 링크(글자, 주소)의 순서만 본다.
화면 뒤의 부품(class · data-* · 이미지 파일 이름 · 스크립트 내용)은 꼭 필요한 곳에서만 쓴다.
"""
import re
from html.parser import HTMLParser

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
        'meta', 'param', 'source', 'track', 'wbr'}
BLOCK = {'p', 'div', 'li', 'ul', 'ol', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'tr',
         'table', 'figcaption', 'figure', 'blockquote', 'footer', 'header',
         'address', 'form', 'label', 'section', 'nav', 'br', 'main', 'article',
         'time', 'select', 'option', 'textarea', 'input', 'button', 'hr'}
SKIP = {'script', 'style', 'head', 'noscript', 'svg'}


class Node:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.children = []
        self.parent = parent

    def classes(self):
        return (self.attrs.get('class') or '').split()


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('#root')
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse(html):
    p = _Parser()
    p.feed(html)
    p.close()
    return p.root


def walk(node):
    for c in node.children:
        if isinstance(c, Node):
            yield c
            yield from walk(c)


def find_all(node, tag=None, cls=None, id=None, attr=None):
    out = []
    for n in walk(node):
        if tag and n.tag != tag:
            continue
        if cls and cls not in n.classes():
            continue
        if id and n.attrs.get('id') != id:
            continue
        if attr and attr not in n.attrs:
            continue
        out.append(n)
    return out


def find(node, **kw):
    r = find_all(node, **kw)
    return r[0] if r else None


def norm(s):
    return ' '.join(s.split())


def lines(node):
    """블록 단위로 줄을 나눈 보이는 글(빈 줄 제외, 공백 정리)."""
    out, buf = [], []

    def flush():
        t = norm(' '.join(buf))
        if t:
            out.append(t)
        buf.clear()

    def rec(n):
        for c in n.children:
            if isinstance(c, str):
                buf.append(c)
            elif c.tag in SKIP:
                continue
            else:
                if c.tag in BLOCK:
                    flush()
                rec(c)
                if c.tag in BLOCK:
                    flush()

    rec(node)
    flush()
    return out


def text(node):
    return norm(' '.join(lines(node)))


def links(node):
    """[글자, 주소] — 글자가 없는 링크(이미지만 있는 링크)는 뺀다."""
    out = []
    for a in find_all(node, tag='a', attr='href'):
        t = text(a)
        if t:
            out.append([t, a.attrs['href']])
    return out


def page_view(resp):
    out = {'status': resp.status_code}
    if 300 <= resp.status_code < 400:
        out['location'] = resp['Location']
        return out
    root = parse(resp.content.decode('utf-8'))
    title = find(root, tag='title')
    out['title'] = text(title) if title else None
    main = find(root, tag='main')
    if main is not None:
        out['text'] = lines(main)
        out['links'] = links(main)
    return out


def root_of(resp):
    return parse(resp.content.decode('utf-8'))


def main_of(resp):
    return find(root_of(resp), tag='main')


def nav_items(resp):
    """위 메뉴: [{글자, 주소, 강조, 하위[[글자, 주소]]}] (화면에 보이는 순서)."""
    nav = find(root_of(resp), tag='nav', id='main-navigation')
    out = []
    ul = find(nav, tag='ul')
    for li in [c for c in ul.children if isinstance(c, Node) and c.tag == 'li']:
        a = find(li, tag='a')
        sub = []
        dd = find(li, tag='ul', cls='dropdown-menu')
        if dd is not None:
            sub = links(dd)
        out.append({
            'text': text(a), 'href': a.attrs.get('href'),
            'active': 'active' in li.classes(), 'sub': sub,
        })
    return out


def footer(resp):
    f = find(root_of(resp), tag='footer')
    return {'text': lines(f), 'links': [[text(a), a.attrs['href']]
                                         for a in find_all(f, tag='a', attr='href')]}


def breadcrumbs(resp):
    for nav in find_all(root_of(resp), tag='nav'):
        if nav.attrs.get('aria-label') == 'breadcrumb':
            return {'text': lines(nav), 'links': [[text(a), a.attrs['href']]
                                                  for a in find_all(nav, tag='a', attr='href')]}
    return None


def headings(node, tag):
    return [text(h) for h in find_all(node, tag=tag)]


def image_urls(resp):
    """화면에 나오는 이미지 주소(img src + style의 url())."""
    html = resp.content.decode('utf-8')
    root = parse(html)
    urls = [n.attrs['src'] for n in find_all(root, tag='img', attr='src')]
    urls += re.findall(r"url\('?([^')]+)'?\)", html)
    return urls


def messages(resp):
    """화면 위쪽 안내 메시지(<main> 밖)."""
    ul = find(root_of(resp), tag='ul', cls='messages')
    return [text(li) for li in find_all(ul, tag='li')] if ul is not None else []
