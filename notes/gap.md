# 올리기 전 점검 — Wagtail 8.1 · Django 6 · Python 3.12 (작성 2026-12-14)

현재: Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3 (로컬 venv 확인). 이 문서는 점검 결과만 담고, 코드는 고치지 않았다.

**결론:** 목표 조합(Wagtail 8.1 · Django 6 · Python 3.12)은 공식 지원 범위 안에 있다. 문제는 현재 버전과의 거리다. 메이저 버전이 여러 단계 떨어져 한 번에 올릴 수 없다.

## 상태 표기
- **공식:** 공식 사이트(Wagtail·Django 문서, PyPI, Wagtail v8.1 `pyproject.toml`) 내용. 하위 에이전트가 읽어 온 것이며 원문 전체를 직접 읽지는 않았다. 일부 페이지는 요약본이다.
- **로컬:** 이 저장소에서 직접 확인한 것.
- **추측:** 확인하지 못한 것.

## 공식 지원 범위
- Wagtail 8.1: Django 5.2 / 6.0 / 6.1, Python 3.11~3.15
- Django 6.0: Python 3.12~3.14, Django 6.1: Python 3.12~3.15

## 구분·영향 기능 표기
- **차단:** 올리면 앱이 안 뜨거나 설치가 안 된다. **위험:** 뜨더라도 동작·결과가 달라질 수 있다.
- 영향 기능 A~J는 체크리스트 묶음: A 메뉴·공통, B 홈, C 블로그, D 빵, E 매장, F 검색, G 문의, G-2 문의·검색어의 숨은 결과, H 기타 화면, I 외부 API, J 데이터.

## 표

| # | 분류 | 구분 | 항목 | 근거 | 영향 기능 | 상태 |
|---|---|---|---|---|---|---|
| 1 | 패키지 | 차단 | 파이썬 버전이 낮다. Django 6.0은 3.12 이상이 필요하다. | `runtime.txt:1`(3.10.2), `Dockerfile:1,33`(3.9), 로컬 venv 3.10.22. Django 6.0은 3.12 미만 제거(공식) | 전체 | 공식+로컬 |
| 2 | 패키지 | 차단 | 버전 핀이 Django 4.0과 Wagtail 2.16에 묶여 있다. Wagtail 8.1은 Django 5.2 이상이 필요하다. | `requirements/base.txt:1`(Django 4.0대), `:3`(Wagtail 2.16대). Wagtail v8.1 `pyproject.toml`: `Django>=5.2` | 전체 | 공식+로컬 |
| 3 | 패키지 | 차단 | 한 번에 건너뛸 수 없다. 단계마다 Python·Django 지원 구간이 다르다. | Wagtail 공식 호환표: 3.0(Django 3.2/4.0, Py 3.7~3.10), 4.0, 5.0(Py 3.7~3.11), 6.0(Django 4.2/5.0, Py 3.8~3.12), 7.0(Django 4.2~5.2), 8.0, 8.1. Wagtail·Django 모두 「한 기능 릴리스씩」 권장 | 전체, J | 공식 |
| 4 | 패키지 | 차단 | `wagtailfontawesome`이 최신 1.2.1(2020-01)인데 Django·Python 3.12 지원 표기가 없다. 템플릿이 직접 로드하므로 호환이 안 되면 모든 화면이 실패한다. | `requirements/base.txt:4`, `settings/base.py:65`, `templates/includes/head.html:30-31`(`{% load wagtailfontawesome %}` `{% fontawesome_css %}`). 후속 패키지 존재 여부는 PyPI 조회가 404라 미확인 | A~H 전부 | 호환성은 추측 |
| 5 | 패키지 | 위험 | Wagtail 8.1이 의존성 범위를 고정한다. `django-taggit>=5,<7`, `django-treebeard>=4.8,<6`, `django-modelcluster>=6.5,<7`. 최신 taggit 7.0과 treebeard 7.0.3은 범위 밖이다. 신규 필수 의존성으로 `django-ninja`, `pydantic`, `django-tasks`, `modelsearch`가 있다. | Wagtail v8.1 `pyproject.toml`. 신규 의존성의 설정·마이그레이션 필요 여부는 미확인 | C(태그), F, I | 목록은 공식, 필요 여부는 추측 |
| 6 | 패키지 | 위험 | `django-debug-toolbar` 핀이 `<4`이다. 최신 9.0.0은 Django 5.2 이상을 요구한다. 라우트와 미들웨어가 환경 구분 없이 들어 있다. | `requirements/base.txt:5`, `urls.py:5,24`, `base.py:66,78` | 전 화면(미들웨어) | 공식+로컬 |
| 7 | 패키지 | 위험 | `django-dotenv` 1.4.1은 2017년 이후 릴리스가 없고 Python 3.12 표기가 없다. | `requirements/base.txt:2`, `manage.py:5,9`, `wsgi.py:12,16`(`dotenv.read_dotenv`). 대체 패키지의 함수 이름이 다를 수 있음 | 전체(기동) | 공식+로컬, 동작은 추측 |
| 8 | 패키지 | 차단(운영 검색) | 운영 검색 백엔드가 Elasticsearch 5다. 6.0에서 ES5·6 백엔드가 제거됐다. 현재 지원은 ES 7/8/9, OpenSearch 2/3이다. | `requirements/production.txt:2`(`elasticsearch==5.5.3`), `settings/production.py:54,51`. `RequestsHttpConnection` import가 새 클라이언트에 있는지는 미확인 | F(운영) | 공식+로컬, import는 추측 |
| 9 | 패키지 | 위험 | 운영 핀이 낡았다. whitenoise 6.12(Django 6.0 표기 있음) 대비 핀은 5.0대. django-redis 7.0은 Django 5.2 이상 필요. boto3 최신은 Python 3.10 이상. django-storages 1.14.6은 Django 5.2/6 표기가 없음. | `requirements/production.txt:4,5,6,7,8,9,10,12,13,14,15`. 옛 핀이 Python 3.12·Django 6에서 설치·동작하는지는 미확인 | I, 정적·미디어 서빙(A, H) | 최신값은 공식, 동작은 추측 |
| 10 | 코드 | 차단 | `wagtail.core` 모듈이 5.0에서 제거됐다. 앱 목록 항목도 영향을 받는다(제거된 모듈이므로 임포트가 안 된다는 추론). | `base/models.py:17`, `blog/models.py:15`, `breads/models.py:11`, `locations/models.py:11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/blocks.py:3`, `load_initial_data.py:8`, `urls.py:9`, `settings/base.py:60`. 대체: `wagtail.models` 등. `wagtail.urls`는 문서에 이름이 없어 추측 | 전체 | 공식+로컬, 앱 목록·`wagtail.urls`는 추측 |
| 11 | 코드 | 차단 | `wagtail.admin.edit_handlers` 모듈과 `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel`이 5.0에서 제거됐다. `FieldPanel`로 대체한다. | `base/models.py:8-15,19,60,129,130,253,261,265,320,321,356,357`, `blog/models.py:13,18,38,82,83,156`, `breads/models.py:7,14,127,128,174`, `locations/models.py:10,13,123,169,170`. `images.edit_handlers` 모듈 경로 자체는 문서에 안 나옴(추측) | B, C, D, E, G, H | 공식+로컬 |
| 12 | 코드 | 차단 | `wagtail.contrib.modeladmin`이 6.0에서 제거됐다(외부 패키지 `wagtail-modeladmin`). 어드민 자동 로드 파일이 임포트에서 실패해 앱 전체가 못 뜬다. | `base.py:57`, `base/wagtail_hooks.py:1` | 전체(기동) | 공식+로컬 |
| 13 | 코드 | 차단 | `Query` 모델이 `wagtail.search.models`에서 `wagtail.contrib.search_promotions.models`로 이동했다. | `search/views.py:6,38,41`. `base.py:44`에는 이미 앱이 켜져 있음 | F, G-2(검색어 기록) | 공식+로컬 |
| 14 | 코드 | 위험 | 검색 설정의 `INDEX` 옵션이 8.0에서 제거됐다(`INDEX_PREFIX`로 대체). | `settings/base.py:182` | F | 공식+로컬 |
| 15 | 코드 | 위험 | 검색 결과가 달라질 수 있다. 8.1이 새 의존성 `modelsearch`를 쓰고, 이 저장소는 모델 이름을 직접 나열해 검색한다. | `search/views.py:26-36`, `blog/models.py:91-93`, `breads/models.py:143-145`, `locations/models.py:160-163`. 결과 집합·순서·`wagtail.search.index` 경로 변화는 직접 확인 안 함 | F | 의존성은 공식, 변화는 추측 |
| 16 | 코드 | 위험 | 문의 폼 영향이 있다. (a) 3.0에서 제출 데이터가 JSON 필드로 바뀌었고 이메일 폼의 보내는·받는 주소가 폼 빌더에서 검증된다. (b) Django 6.0에서 메일이 새 이메일 API로 바뀌었고, 6.1에서 `EMAIL_*` 설정이 deprecated(경고)다. | `base/models.py:342-367`, `settings/dev.py:5`, `production.py:31`. 메일 본문·헤더 형식이 그대로인지는 미확인 | G, G-2 | 변경 사실은 공식, 영향은 추측 |
| 17 | 코드 | 위험 | 외부 API: v2 API는 8.2부터 deprecation 경고, 9.0에서 별도 패키지로 분리된다. 8.0에서는 비공개 컬렉션의 이미지·문서가 API에 노출되던 문제가 수정됐다. | `bakerydemo/api.py:1-15`, `urls.py:23`, `base.py:55`. 이 사이트에 비공개 컬렉션이 있는지, 응답 키·값이 8.1에서도 같은지는 미확인 | I | 일정은 공식, 응답 동일 여부는 추측 |
| 18 | 코드 | 위험 | 사이트맵: 8.1에서 다국어 설정이 켜져 있으면 모든 로캘 트리와 대체 링크가 들어간다. | `base.py:189`(`WAGTAIL_I18N_ENABLED = True`), `urls.py:8,22`. 현재 `<url>` 30개가 유지되는지는 미확인 | I | 공식+로컬, 영향은 추측 |
| 19 | 코드 | 위험 | `classname="full"`이 4.0에서 제거됐다. 어드민 편집 화면 모양만 바뀔 것으로 본다. | `base/models.py:128,254,319,359`, `blog/models.py:80,81,155`, `breads/models.py:126,173`, `locations/models.py:122,167-171` | 어드민만 | 제거는 공식, 영향 범위는 추측 |
| 20 | 코드 | 위험 | 공식 노트에서 변경을 찾지 못했지만 직접 확인하지는 않은 항목: `get_context` 오버라이드, `Site.find_for_request`, `@route` 태그 경로(4.0은 「제거 계획 없음」), `serve_preview`(4.0에서 분리), `register_snippet`, `Image.get_rendition().img_tag()`(예외를 삼키는 코드). | `blog/models.py:170,181-198,200`, `breads/models.py:208`, `locations/models.py:114,201`, `navigation_tags.py:17`, `base/models.py:26,73-75,85` | A, B, C, D, E | 추측 |
| 21 | 코드 | 위험 | 영업 상태 기존 버그(화·목 항상 closed)는 업그레이드와 무관하게 남는다. 시간대는 Django 5.0에서 pytz가 제거되고 `USE_TZ=True`가 명시되어 있어 영향이 낮을 것으로 본다. | `locations/models.py:185-197`, `locations/choices.py`(`TUES`/`THUR`), `base.py:154` | E | 버그는 로컬, 영향은 추측 |
| 22 | 코드 | 위험 | `USE_L10N`이 5.0에서 제거됐다(설정만 남음). `DEFAULT_AUTO_FIELD`는 명시되어 있어 6.0 변경의 영향이 없다. `STATICFILES_STORAGE`·`DEFAULT_FILE_STORAGE`는 5.1에서 제거됐다. | `base.py:152`, `base.py:91`, `production.py:92,101,110` | A, H(정적·미디어) | 공식+로컬 |
| 23 | 템플릿 | 차단 | #4와 같은 근거로 모든 화면이 이 로드에 의존한다. | `templates/includes/head.html:30-31` | A~H | 호환성은 추측 |
| 24 | 템플릿 | 위험 | 이미지 렌디션: 8.0부터 AVIF·WebP를 PNG로 자동 변환하지 않는다. `fill-…` 필터 이름이 그대로 유효한지는 미확인이다. | `blog_index_page.html:30-31`, `breads_index_page.html:20-22`, `locations_index_page.html:21-22`, `bread_page.html:13,29`, `home_page.html:7,31`, `blog_page.html:6,20` | B, C, D, E, H | 변경은 공식, 필터는 추측 |
| 25 | 템플릿 | 위험 | StreamField 본문 렌더링: 7.0에서 블록의 `get_template`이 `value`를 첫 인자로 받도록 바뀌었다. 이 저장소가 오버라이드하는지는 확인하지 않았다. | `{{ page.body }}`: `bread_page.html:22`, `blog_page.html:33`, `location_page.html:82`, `home_page.html:70`. 블록 템플릿 `templates/blocks/*.html` | B, C, D, E, G, H | 변경은 공식, 영향은 추측 |
| 26 | 템플릿 | 위험 | `pageurl`·`richtext`·`wagtailuserbar` 태그는 공식 노트에서 변경을 찾지 못했다. | `base.html:1,8`, `form_page.html:11`, `form_page_landing.html:10`, `footer_text.html:4`, `tags/top_menu.html:7` | A, G, H | 추측 |
| 27 | 템플릿 | 위험 | 문의 폼은 수동 렌더링이고 CSRF 토큰이 있다. Django 6.0에서 div 폼 렌더러 일부가 제거됐지만 이 템플릿은 그걸 쓰지 않는다. | `form_page.html:27-50` | G | 추측 |
| 28 | 프런트 | 위험 | ☰ 메뉴는 jQuery 1.12.4와 Bootstrap 3 JS의 `data-toggle="collapse"`에 의존한다. 파일이 저장소 안에 있어 패키지 업그레이드의 직접 영향은 없고, 정적 파일 서빙(#9, #22)만 변수다. | `templates/base.html:42-43`, `static/js/jquery-1.12.4.min.js`, `templates/includes/header.html:8`, `base.py:160-170`, `urls.py:35` | A | 로컬 |
| 29 | 프런트 | 위험 | Google 지도: 키가 코드에 고정돼 있고 외부 스크립트에 의존한다. 이번 업그레이드와 무관하지만 지도 영역은 외부 서비스 상태에 좌우된다. | `base.py:176`, `locations/models.py:205`, `location_page.html:88-109` | E | 로컬, 외부 정책은 미확인 |
| 30 | 프런트 | 위험 | 정적 파일이 DEBUG에서만 개발 서버로 서빙된다. 운영은 whitenoise 설정에 달려 있다(#9, #22). | `urls.py:28-36`, `production.py:91-92` | A, H | 로컬 |
| 31 | 데이터 | 차단 | 마이그레이션 16개 파일이 `wagtail.core.blocks`·`wagtail.core.fields`를 임포트한다. `wagtail updatemodulepaths --diff`가 공식 도구다. | `base/migrations/0001_initial.py:8-9`, `blog/migrations/0001_initial.py:10-11`, `breads/…0001:8-9`, `locations/…0001:9-10` 외(grep으로 16개 확인) | 전체, J | 공식+로컬 |
| 32 | 데이터 | 차단 | StreamField 본문을 JSON 컬럼으로 옮기는 마이그레이션이 필요하다(3.0: 새 필드와 마이그레이션 생성, 5.0: 필수, 6.0: 옵션 무효). 모델 7곳에 옵션이 없다. 이 DB의 실제 변환은 실행하지 않았다. | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` | B, C, D, E, G, H, J | 공식+로컬, 결과는 미실행 |
| 33 | 데이터 | 위험 | 문의 제출 1건의 `form_data`가 JSON 필드로 바뀐다(3.0). | 현재 제출 1건(로컬 DB 확인), 모델 `base/models.py:330-339` | G-2, J | 공식+로컬 |
| 34 | 데이터 | 위험 | 검색어 기록(chocolate 2 · london 1 · circus 1)이 새 모델로 자동 이동하지 않는다. 5.0은 `copy_daily_hits_from_wagtailsearch` 명령을 안내한다. | 로컬 DB 확인, `search/views.py:38-41` | F, G-2 | 공식+로컬 |
| 35 | 데이터 | 위험 | 초기화 명령과 fixture: 명령은 `wagtail.core`를 임포트한다(#10). fixture 안의 앱 라벨 `wagtailcore.page`가 새 버전에서도 그대로인지는 미확인이다. | `load_initial_data.py:8,41-42`, `base/fixtures/bakerydemo.json`(`wagtailcore.page` 확인) | J | 라벨은 추측 |
| 36 | 데이터 | 위험 | SQLite: Django 6.0은 최소 3.31(6.0 노트에 변경 언급 없음, 추론), 6.1은 3.37로 올라간다. 현재 로컬 sqlite는 3.53.1이다. Python 3.12 빌드가 쓰는 SQLite는 별도로 확인해야 한다. | `settings/base.py:116-121`, 로컬 확인 | J | 공식+로컬, 3.12 빌드는 추측 |
| 37 | 데이터 | 위험 | API 응답 주소(`html_url`, `detail_url`)에는 사이트 행의 호스트와 포트가 들어간다. 현재는 `127.0.0.1:8000`이다. | 로컬 DB 사이트 행과 API 응답 스냅샷 | I | 로컬 |

## 기능별 요약 (표의 영향 열 기준)
위험이 없는 기능은 없다. 공통 차단(#1~4, 10~12, 23, 31)은 모든 기능이 받는다.
- **A** 메뉴: #4, 23, 28
- **B** 홈: #24, 25
- **C** 블로그: #5, 20, 24
- **D** 빵: #24, 25
- **E** 매장: #21, 24, 29
- **F** 검색: #8, 13~15, 34
- **G** 문의: #16, 27, 33
- **G-2** 숨은 결과: #13, 16, 33, 34
- **H** 기타: #24, 25, 30
- **I** 외부 API: #9, 17, 18, 37
- **J** 데이터: #31~37

## 열린 결정과 남은 한계
- 화·목 영업 상태 버그를 「지금 동작 유지」로 둘지 「고쳐서 올린다」로 둘지 미정.
- 업그레이드 경로(Wagtail 3.0 → 4.0 → 5.0 → 6.0 → 7.0 → 8.0 → 8.1, Django도 한 단계씩)에서 Python 3.12는 Wagtail 6.0부터 지원한다. 앞 구간은 현재 Python 3.10에서 진행해야 한다.
- Django 4.0 릴리스 노트(`ugettext`, `url()` 제거 확인용)는 읽지 못했다. 이 저장소에서는 해당 사용이 grep에 안 잡혔다.

## 출처
- Wagtail: [upgrading](https://docs.wagtail.org/en/latest/releases/upgrading.html), [8.1](https://docs.wagtail.org/en/latest/releases/8.1.html), [8.0](https://docs.wagtail.org/en/stable/releases/8.0.html), [7.0](https://docs.wagtail.org/en/stable/releases/7.0.html), [6.0](https://docs.wagtail.org/en/stable/releases/6.0.html), [5.0](https://docs.wagtail.org/en/stable/releases/5.0.html), [4.0](https://docs.wagtail.org/en/stable/releases/4.0.html), [3.0](https://docs.wagtail.org/en/stable/releases/3.0.html), [8.1 pyproject.toml](https://github.com/wagtail/wagtail/blob/v8.1/pyproject.toml), [search backends](https://docs.wagtail.org/en/latest/topics/search/backends.html)
- Django: [6.0](https://docs.djangoproject.com/en/6.0/releases/6.0/), [5.2](https://docs.djangoproject.com/en/6.0/releases/5.2/), [5.1](https://docs.djangoproject.com/en/6.0/releases/5.1/), [5.0](https://docs.djangoproject.com/en/6.0/releases/5.0/), [4.2](https://docs.djangoproject.com/en/6.0/releases/4.2/), [6.1](https://docs.djangoproject.com/en/6.1/releases/6.1/), [Python FAQ](https://docs.djangoproject.com/en/6.0/faq/install/), [upgrade guide](https://docs.djangoproject.com/en/6.0/howto/upgrade-version/)
- PyPI: [wagtailfontawesome](https://pypi.org/project/wagtailfontawesome/) 외 패키지별 `https://pypi.org/pypi/<이름>/json`
