# 문제 기록 (초안) — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

`notes/gap.md`의 차이 분석을 「풀 문제」 단위로 묶은 초안이다. **무엇을 올릴지는 내가 고른다** — 올릴 문제는 제목 앞 `[ ]`를 `[x]`로 바꾼다.

- 참고: `notes/requests.md`(요청), `notes/gap.md`(차이 분석, `gap #N`은 그 표의 줄 번호), `notes/keep.md`(지킬 기능).
- 올린 기준: 올리기를 막는 줄(차단)과, 체크리스트의 기능을 깨뜨릴 수 있는 줄(위험)만 문제로 올렸다. 나머지는 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
- 상태 표기는 gap.md와 같다. **공식**은 공식 문서에서 확인, **로컬**은 이 저장소에서 확인, **추측**은 확인하지 못한 것이다.
- 각 문제의 「확인 방법」은 내가 직접 해 볼 수 있는 방법이다. 스냅샷은 올리기 전 상태의 API 응답 47개와 화면 HTML 36개이고 `C:\Users\t\AppData\Local\Temp\claude\s\021207000632\scratchpad\snapshot-before\`에 있다 (임시 폴더라 정리될 수 있음).
- 「완료 상태」는 풀렸다고 볼 기준이다. 올리기 전이라 아직 아무것도 풀리지 않았다.

## 한눈에 보기

| 문제 | 구분 | 한 줄 | 얽힘 |
|---|---|---|---|
| P1 | 차단 | 버전 핀과 업그레이드 단계 경로 | 전체의 바탕 |
| P2 | 차단 | `wagtailfontawesome`이 모든 화면 템플릿에서 로드됨 | P1 |
| P3 | 위험(기동) | 의존성 상한 · debug-toolbar · dotenv | P1, P10 |
| P4 | 차단 | 제거된 `wagtail.core` · `edit_handlers` import와 마이그레이션 import | P5, P6, P15, P16 |
| P5 | 차단 | `modeladmin` 제거 | P3, P4 |
| P6 | 차단 | StreamField JSON 이관 · 문의 제출 JSON | P4, P11, P15 |
| P7 | 차단 | `Query` 모델 이동과 검색어 기록 | P4, P8 |
| P8 | 위험 | 검색 설정 · 검색 결과 | P7, P9 |
| P9 | 차단(운영) | 운영 Elasticsearch 5 백엔드 | P8, P10 |
| P10 | 위험(운영) | 운영 패키지 핀 · 저장소 설정 | P3, P9 |
| P11 | 위험 | 문의 폼 · 메일 | P6 |
| P12 | 위험 | 외부 API 응답 | P13 |
| P13 | 위험 | 사이트맵 | P12 |
| P14 | 위험 | 이미지 렌디션 | P6, P15 |
| P15 | 위험 | 본문(StreamField) 렌더링 | P4, P6, P14 |
| P16 | 위험 | 초기 데이터 명령 · fixture | P4 |

---

## [ ] P1. 버전 핀과 업그레이드 단계 경로 — 차단 (gap #1 · #2 · #3)

- **현상:** Python 3.10(로컬)·3.9(Docker), Django 4.0, Wagtail 2.16에 묶여 있어 목표 조합을 설치할 수 없다. 메이저가 여러 단계 떨어져 한 번에 건너뛸 수도 없다.
- **근거:**
  - `runtime.txt:1`(3.10.2), `Dockerfile:1,33`(3.9), `requirements/base.txt:1`(Django 4.0대), `:3`(Wagtail 2.16대), 로컬 venv Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3 *(로컬)*
  - Django 6.0은 Python 3.12 이상, Wagtail 8.1은 Django 5.2 이상 · Python 3.11 이상 *(공식)*
  - Wagtail·Django 모두 「한 기능 릴리스씩」 올리라고 안내한다. Wagtail 호환표상 Python 3.12는 6.0부터 지원한다 *(공식)*
- **유지 조건:** keep.md 전체(A~J)
- **완료 상태:** Python 3.12 · Django 6.x · Wagtail 8.1 환경에서 `python manage.py check`가 오류 없이 끝난다. 단계 경로(어느 버전을 거쳐 갈지)가 정해져 있고, 단계마다 keep.md를 한 번씩 돌린다.
- **확인 방법:** `python --version` → 3.12.x. `pip list`에서 Django · Wagtail 버전 확인. `python manage.py check` 실행.
- **얽힘:** 모든 문제의 바탕이다. P4~P8은 같은 단계(Wagtail 3.0 · 5.0 · 6.0 …)에서 함께 풀리는 것이 많아 경로를 정한 뒤 묶어서 푼다. 경로 자체(어느 단계를 거칠지)는 내가 정한다.

## [ ] P2. `wagtailfontawesome`이 모든 화면 템플릿에서 로드된다 — 차단 (gap #4 · #23)

- **현상:** 패키지가 최신 1.2.1(2020-01)이고 Django · Python 3.12 지원 표기가 없다. 모든 화면의 `<head>`가 이 패키지를 로드하므로, 호환이 안 되면 모든 화면이 오류가 난다. 후속 패키지가 있는지는 PyPI 조회가 404라 확인하지 못했다.
- **근거:** `requirements/base.txt:4`, `settings/base.py:65`, `templates/includes/head.html:30-31`(`{% load wagtailfontawesome %}` `{% fontawesome_css %}`) *(로컬)*. 호환성은 *추측*, 지원 표기 없음은 *공식(PyPI)*.
- **유지 조건:** A~H 전부 (모든 화면이 열린다)
- **완료 상태:** 새 환경에서 홈 · 블로그 · 빵 · 매장 · 검색 · 문의 · About · Gallery가 모두 열리고, 아이콘 CSS가 지금처럼 로드된다. (패키지를 유지할지 대체할지는 내가 정한다.)
- **확인 방법:** 서버를 띄워 위 화면들을 열고 오류가 없는지 본다. 페이지 소스에서 아이콘(fontawesome) 링크가 있는지 찾는다. 스냅샷 `html\60_home.html`과 비교한다.
- **얽힘:** P1(Django 버전), P4·P5(앱이 뜨려면 함께 풀려야 이 템플릿까지 도달한다).

## [ ] P3. 의존성 상한 · debug-toolbar · dotenv — 위험(기동) (gap #5 · #6 · #7)

- **현상:** (a) Wagtail 8.1이 `django-taggit`을 7 미만, `django-treebeard`를 6 미만으로 제한하고 새 의존성(`django-ninja`, `pydantic`, `django-tasks`, `modelsearch`)이 생긴다. (b) `django-debug-toolbar` 핀이 `<4`이고 최신 9.0은 Django 5.2 이상을 요구하며, 라우트와 미들웨어가 모든 환경에 들어 있다. (c) `django-dotenv`는 2017년 이후 릴리스가 없고 Python 3.12 표기가 없다.
- **근거:** `requirements/base.txt:2,5`, `urls.py:5,24`, `settings/base.py:66,78`, `manage.py:5,9`, `wsgi.py:12,16` *(로컬)*. Wagtail v8.1 `pyproject.toml`의 의존성 목록 *(공식)*. 새 의존성이 설정이나 마이그레이션을 요구하는지, dotenv가 3.12에서 도는지는 *추측*.
- **유지 조건:** 전체(앱이 뜨는 것)
- **완료 상태:** `pip install -r requirements.txt`가 충돌 없이 끝나고, `python manage.py check`와 `runserver`가 오류 없이 뜬다.
- **확인 방법:** 새 가상환경에서 `pip install -r requirements.txt` 실행 → 오류 여부. `python manage.py runserver` 후 `/` 열기.
- **얽힘:** P1(핀을 바꾸는 일), P10(운영 핀과 같은 파일 묶음).

## [ ] P4. 제거된 import 경로와 마이그레이션 import — 차단 (gap #10 · #11 · #31)

- **현상:** `wagtail.core`와 `wagtail.admin.edit_handlers`, `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`이 5.0에서 제거됐다. 소스 코드와 마이그레이션 16개 파일이 이를 임포트하므로 앱이 뜨지 않는다.
- **근거:**
  - 코드: `base/models.py:8-17,19,60,129,130,253,261,265,320,321,356,357`, `blog/models.py:13,15,18,38,82,83,156`, `breads/models.py:7,11,14,127,128,174`, `locations/models.py:10,11,13,123,169,170`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/blocks.py:3`, `urls.py:9`, `settings/base.py:60` *(로컬)*
  - 마이그레이션: `base/migrations/0001_initial.py:8-9`, `blog/migrations/0001_initial.py:10-11`, `breads/migrations/0001:8-9`, `locations/migrations/0001:9-10` 외 총 16개 파일 *(로컬 grep)*
  - 5.0에서 제거, 공식 이동 도구는 `wagtail updatemodulepaths --diff` *(공식)*. `wagtail.urls`로의 이름 변경과 앱 목록 항목의 영향은 문서에 이름이 없어 *추측*.
- **유지 조건:** 전체(A~J)
- **완료 상태:** 소스와 마이그레이션 어디에도 제거된 경로가 없고, `python manage.py check`가 통과한다.
- **확인 방법:** PowerShell에서 `Select-String -Path bakerydemo\*\*.py,bakerydemo\*\migrations\*.py -Pattern "wagtail\.core|edit_handlers|StreamFieldPanel|ChooserPanel" -Recurse`처럼 검색해 0건인지 본다. `python manage.py check`.
- **얽힘:** P6(같은 마이그레이션 파일을 건드림), P5·P16(같은 import 정리), P15(`blocks.py`). 단계 경로에서 5.0 단계에 함께 풀린다.

## [ ] P5. `modeladmin` 제거 — 차단 (gap #12)

- **현상:** `wagtail.contrib.modeladmin`이 6.0에서 제거됐다(외부 패키지 `wagtail-modeladmin`으로 분리). 어드민 자동 로드 파일이 임포트에서 실패해 앱 전체가 뜨지 않는다.
- **근거:** `settings/base.py:57`, `base/wagtail_hooks.py:1` *(로컬)*, 6.0 릴리스 노트 *(공식)*
- **유지 조건:** 전체(앱이 뜨는 것). 어드민 화면 자체는 범위 밖이다.
- **완료 상태:** 앱이 오류 없이 뜬다. 외부 패키지를 쓸지 스니펫으로 옮길지 내가 정해 적용한다.
- **확인 방법:** `python manage.py check` → 통과. `/` 열기.
- **얽힘:** P3(새 패키지를 쓰면 의존성이 늘어남), P4(import 정리와 같은 단계).

## [ ] P6. StreamField JSON 이관과 문의 제출 JSON — 차단 (gap #32 · #33)

- **현상:** StreamField 본문을 JSON 컬럼으로 옮기는 마이그레이션이 필요하다(3.0에서 안내, 5.0에서 필수, 6.0에서 옵션 무효). 모델 7곳에 옵션이 없다. 문의 제출 데이터(`form_data`)도 3.0에서 JSON 필드로 바뀐다. 이 DB로 실제 이관은 실행해 보지 않았다.
- **근거:** `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, 기존 문의 제출 1건 *(로컬)*. 3.0 · 5.0 · 6.0 릴리스 노트 *(공식)*. 이관 결과는 *추측*(미실행).
- **유지 조건:** keep B · C · D · E · G · H · J — 본문 렌더링, 문의 저장
- **완료 상태:** DB 사본에서 이관 후 모든 페이지 본문이 이전과 같고, 기존 문의 제출 1건이 같은 내용으로 읽힌다.
- **확인 방법:** DB 파일을 복사해 사본에서 `python manage.py migrate` 실행. 블로그 글 · 빵 상세 · About을 열어 스냅샷 `html\*.html`의 본문 영역과 비교. 어드민 문의 제출 목록(또는 `manage.py shell`)에서 1건을 확인.
- **얽힘:** P4(같은 마이그레이션 파일), P11(문의 저장), P15(본문 렌더링). 5.0 단계에서 함께 풀린다.

## [ ] P7. `Query` 모델 이동과 검색어 기록 — 차단 (gap #13 · #34)

- **현상:** `Query`가 `wagtail.search.models`에서 `wagtail.contrib.search_promotions.models`로 이동했다. 검색 화면이 이전 경로를 임포트하므로 오류가 나고, 기존 검색어 기록은 자동으로 옮겨지지 않는다.
- **근거:** `search/views.py:6,38,41`, `settings/base.py:44`(앱은 이미 켜져 있음), 기존 기록 chocolate 2 · london 1 · circus 1 *(로컬)*. 5.0 노트가 새 경로와 `copy_daily_hits_from_wagtailsearch` 명령을 안내 *(공식)*.
- **유지 조건:** keep F(검색이 열린다), G-2(검색어는 검색할 때마다 기록되고 횟수가 늘어난다, 기존 기록 유지)
- **완료 상태:** 검색이 오류 없이 동작하고, 검색어가 기록되며, 기존 3건의 횟수가 그대로 남는다.
- **확인 방법:** 서버를 띄워 `/search/?q=yeast`를 연 뒤, `manage.py shell`에서 새 경로의 `Query`를 조회해 chocolate · london · circus와 yeast의 횟수를 본다.
- **얽힘:** P4(import 정리), P8(검색 설정과 같은 화면).

## [ ] P8. 검색 설정과 검색 결과 — 위험 (gap #14 · #15)

- **현상:** 검색 설정의 `INDEX` 옵션이 8.0에서 제거됐다. 8.1이 새 의존성 `modelsearch`를 쓰고, 이 저장소는 모델 이름을 직접 나열해 검색하므로 결과 집합이나 `wagtail.search.index` 경로가 달라질 수 있다.
- **근거:** `settings/base.py:182`, `search/views.py:26-36`, `blog/models.py:91-93`, `breads/models.py:143-145`, `locations/models.py:160-163` *(로컬)*. `INDEX` 제거와 `modelsearch` 의존성은 *공식*, 결과 변화는 *추측*.
- **유지 조건:** keep F 전체 (정답 데이터셋: `yeast` 1건 · `Icelandic` 1건 · `Reykjavik` 1건 · `Anadama` 1건 · `bread` 6건 · `zzzz` 0건 · 비공개 페이지 제외)
- **완료 상태:** keep.md F의 입력들이 같은 항목 집합을 낸다 (순서는 비교하지 않는다).
- **확인 방법:** 검색창에 keep.md F의 입력을 하나씩 넣어 결과 건수와 종류 표시(Blog post: / Location: / Bread)를 본다. 스냅샷 `html\_search_bread.html` · `_search_none.html` · `_search_empty.html`과 비교.
- **얽힘:** P7(같은 화면), P9(운영 백엔드 선택에 따라 결과가 달라짐).

## [ ] P9. 운영 Elasticsearch 5 백엔드 — 차단(운영) (gap #8)

- **현상:** 운영 설정이 `elasticsearch5` 백엔드를 쓴다. 6.0에서 ES 5·6 백엔드가 제거됐다. 현재 지원은 Elasticsearch 7/8/9, OpenSearch 2/3이다. 운영 환경이 이 백엔드를 실제로 쓰는지는 확인하지 못했다.
- **근거:** `requirements/production.txt:2`(`elasticsearch==5.5.3`), `settings/production.py:51,54` *(로컬)*. 6.0 노트와 검색 백엔드 문서 *(공식)*. 새 클라이언트에서 `RequestsHttpConnection` import가 되는지는 *추측*.
- **유지 조건:** keep F (운영에서도 검색이 동작)
- **완료 상태:** 운영에서 쓸 검색 백엔드를 정해 적용하고(데이터베이스 유지 · ES 7/8/9 · OpenSearch 중 선택), 그 환경에서 keep F가 통과한다.
- **확인 방법:** `ELASTICSEARCH_ENDPOINT`가 설정된 환경에서 `/search/?q=yeast`를 열고 결과를 본다. 엔드포인트가 없는 환경(로컬)이면 이 문제는 해당 없음.
- **얽힘:** P8(결과 비교), P10(운영 설정). 제외 범위: 로컬 개발의 데이터베이스 검색은 P8.

## [ ] P10. 운영 패키지 핀과 저장소 설정 — 위험(운영) (gap #9 · #22의 저장소 부분)

- **현상:** 운영 패키지 핀이 모두 옛 버전이다(whitenoise 5.0대, django-redis 5.2.0, boto3 1.9.189, django-storages 1.8대 등). Django 5.1에서 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` 설정이 제거되어 운영 정적 파일(CSS · JS)과 이미지 저장 설정이 그대로는 먹지 않는다.
- **근거:** `requirements/production.txt:4,5,6,7,8,9,10,12,13,14,15`, `settings/production.py:91-92,99-101,109-110` *(로컬)*. 최신 버전과 지원 범위는 PyPI *(공식)*, 옛 핀이 Python 3.12 · Django 6에서 동작하는지는 *추측*. 5.1 설정 제거는 *공식*.
- **유지 조건:** keep A(☰ 메뉴 JS와 CSS가 로드됨), H(이미지가 깨지지 않음) — 운영 환경 기준
- **완료 상태:** 운영 설정으로 `collectstatic`이 성공하고, 화면에서 CSS · JS · 이미지가 정상으로 나온다.
- **확인 방법:** `DJANGO_SETTINGS_MODULE=bakerydemo.settings.production`으로 `python manage.py collectstatic --noinput` 실행 → 오류 여부. 서버에서 ☰ 메뉴와 이미지를 확인.
- **얽힘:** P3(같은 의존성 묶음), P9(운영 설정). 운영 환경이 따로 없다면 이 문제는 보류할 수 있다.

## [ ] P11. 문의 폼 · 메일 — 위험 (gap #16)

- **현상:** (a) 문의 제출이 3.0에서 JSON 필드로 바뀌었고, 보내는 · 받는 주소가 폼 빌더에서 검증된다. (b) Django 6.0에서 메일이 새 이메일 API로 바뀌었고, 6.1에서 `EMAIL_*` 설정이 deprecated(경고)다. 메일 본문 · 헤더 형식이 그대로인지는 확인하지 못했다.
- **근거:** `base/models.py:342-367`, `settings/dev.py:5`, `settings/production.py:31` *(로컬)*. 변경 사실은 *공식*, 영향은 *추측*.
- **유지 조건:** keep G · G-2 전체 (5칸 · 감사 화면 · 빈 칸이면 감사 화면 없음 · 저장 1건 · 메일 1통(받는 사람 `us@example.com`, 보내는 사람 `you@example.com`, 제목 「Contact message from Wagtail Demo site」, 본문 5줄) · 실패 시 저장·메일 없음)
- **완료 상태:** keep.md G, G-2의 모든 줄이 통과한다.
- **확인 방법:** `/contact-us/`에서 정상 입력(`Hi` / `Kim` / `kim@example.com` / `Question` / `Hello there`)과 칸을 비우거나 이메일을 `not-email`로 한 입력을 각각 보낸다. 서버 콘솔에 나온 메일의 수신자 · 제목 · 본문을 본다. 어드민 문의 제출 목록에서 저장 건수를 본다.
- **얽힘:** P6(제출 데이터 JSON).

## [ ] P12. 외부 API 응답 — 위험 (gap #17)

- **현상:** 새 버전에서 `/api/v2/` 응답의 키나 값이 달라질 수 있다. 8.0에서 비공개 컬렉션의 이미지 · 문서가 API에 노출되던 문제가 수정됐다. 이 사이트에 비공개 컬렉션이 있는지, 새 버전의 응답이 지금과 같은지는 확인하지 못했다.
- **근거:** `bakerydemo/api.py:1-15`, `urls.py:23`, `settings/base.py:55` *(로컬)*. 8.0 노트 *(공식)*, 응답 동일 여부는 *추측*.
- **유지 조건:** keep I 전체 (총 30건 · 한 번에 20개 · 항목 키 `id`/`meta`/`title`와 `meta`의 `locale` 포함 · 주소 형식 · `type`/`search`/`slug`/`child_of`/`limit`/`offset` 조건 · 상세 응답 · 오류 응답 문구 · images 37건 · documents 0건)
- **완료 상태:** 같은 요청 47개의 응답이 스냅샷(`snapshot-before\api`)과 키와 값이 같다. 차이가 있으면 원인을 기록한다.
- **확인 방법:** 올린 뒤 같은 요청(`/api/v2/pages/`, `?type=blog.BlogPage`, `?limit=500` 등)을 보내 스냅샷 파일과 비교한다. 스냅샷을 만든 스크립트가 `...\scratchpad\snap.py`에 있다(다른 폴더로 저장하면 비교 가능).
- **얽힘:** P13(같은 스냅샷). 참고: v2 API는 Wagtail 8.2부터 deprecation 경고, 9.0에서 별도 패키지로 분리되지만 이번 범위(8.1) 밖이다.

## [ ] P13. 사이트맵 — 위험 (gap #18)

- **현상:** 8.1에서 다국어 설정이 켜져 있으면 사이트맵에 모든 로캘의 페이지 트리와 대체 링크가 들어간다. 지금의 `<url>` 30개가 그대로일지 확인하지 못했다.
- **근거:** `settings/base.py:189`(`WAGTAIL_I18N_ENABLED = True`), `urls.py:8,22` *(로컬)*, 8.1 노트 *(공식)*, 영향은 *추측*
- **유지 조건:** keep I (사이트맵이 열리고 `<url>`이 30개)
- **완료 상태:** `/sitemap.xml`의 `<url>`이 30개이고 주소가 스냅샷과 같다. 다르면 달라진 이유를 기록한다.
- **확인 방법:** `/sitemap.xml`을 열어 `<url>` 개수를 세고 스냅샷 `api\sitemap.xml`과 비교.
- **얽힘:** P12(같은 스냅샷 비교).

## [ ] P14. 이미지 렌디션 — 위험 (gap #24)

- **현상:** 8.0부터 AVIF · WebP를 PNG로 자동 변환하지 않는다. `fill-…` 같은 이미지 크기 지정이 새 버전에서도 같은 결과를 내는지 확인하지 못했다.
- **근거:** `blog_index_page.html:30-31`, `breads_index_page.html:20-22`, `locations_index_page.html:21-22`, `bread_page.html:13,29`, `home_page.html:7,31`, `blog_page.html:6,20` *(로컬)*. 8.0 노트 *(공식)*, 필터 동작은 *추측*.
- **유지 조건:** keep H(이미지가 모든 화면에서 깨지지 않는다), 목록 카드와 상세의 이미지
- **완료 상태:** 홈 · 블로그 · 빵 · 매장 · Gallery에서 깨진 이미지가 없고, 스냅샷 HTML과 `<img>` 개수가 같다.
- **확인 방법:** 해당 화면을 열어 이미지가 모두 보이는지 육안으로 확인하고, 브라우저 개발자도구 Network 탭에서 이미지 404가 없는지 본다.
- **얽힘:** P6(본문 이미지 블록), P15(본문 렌더링).

## [ ] P15. 본문(StreamField) 렌더링 — 위험 (gap #25)

- **현상:** 7.0에서 블록의 `get_template`이 `value`를 첫 인자로 받도록 바뀌었다. 이 저장소가 이를 오버라이드하는지는 확인하지 않았다. 본문 블록(제목 · 문단 · 인용 · 이미지 · 임베드)의 출력이 달라질 수 있다.
- **근거:** `{{ page.body }}`: `bread_page.html:22`, `blog_page.html:33`, `location_page.html:82`, `home_page.html:70`. 블록 템플릿 `templates/blocks/*.html`, 블록 정의 `base/blocks.py` *(로컬)*. 변경은 *공식*, 영향은 *추측*.
- **유지 조건:** keep H(본문 블록이 같은 모양으로 나온다), B · C · D · E의 본문 영역
- **완료 상태:** 홈 · 블로그 글 · 빵 상세 · 매장 상세 · About의 본문 영역 HTML이 스냅샷과 같다.
- **확인 방법:** 같은 페이지를 열어 스냅샷 `html\<id>_<slug>.html`의 본문 부분과 나란히 비교.
- **얽힘:** P4(`blocks.py` import), P6(본문 이관), P14.

## [ ] P16. 초기 데이터 명령과 fixture — 위험 (gap #35)

- **현상:** 초기 데이터를 채우는 명령이 `wagtail.core`를 임포트한다. fixture 안의 앱 라벨 `wagtailcore.page`가 새 버전에서도 그대로 통하는지는 확인하지 못했다.
- **근거:** `base/management/commands/load_initial_data.py:8,41-42`, `base/fixtures/bakerydemo.json` 안의 `wagtailcore.page`(로컬 확인). 라벨 유지는 *추측*.
- **유지 조건:** keep J (페이지 31 · 이미지 37 · 글 6 · 태그 연결 12 · 빵 11 · 매장 6 · 영업시간 42 · 사람 4 · 문의 칸 5)
- **완료 상태:** 빈 DB에서 `load_initial_data`를 실행하면 keep.md J의 숫자와 같아진다.
- **확인 방법:** 빈 DB 사본에서 `python manage.py load_initial_data` 실행 후 `manage.py shell`에서 페이지 · 이미지 수를 센다.
- **얽힘:** P4(import 정리).

---

## 얽힘 묶음 (같은 단계에서 함께 풀어야 하는 것)

- **P1 → 전부:** 경로를 정해야 나머지를 어느 단계에 풀지 정해진다.
- **P4 + P5 + P6 + P16 (+ P15):** 5.0 · 6.0 단계에서 함께 풀린다. P4와 P6은 같은 마이그레이션 파일을 건드리고, P5는 앱이 뜨는 조건이다.
- **P7 + P8 + P9:** 모두 검색. 5.0 · 6.0 · 8.0 단계에 걸쳐 있다.
- **P2 + P3 + P10:** 패키지 호환. 핀을 한꺼번에 정리해야 한다.
- **P12 + P13:** 같은 스냅샷으로 비교한다.

## 올리지 않은 줄 (gap.md 중 문제로 올리지 않은 것)

| gap # | 내용 | 올리지 않은 이유 |
|---|---|---|
| 19 | `classname="full"` 제거(4.0) | 어드민 편집 화면 모양만 바뀐다. 유저 화면 · API 범위 밖 |
| 20 | `get_context` · `Site.find_for_request` · `@route` · `serve_preview` · `register_snippet` · `img_tag()` | 공식 노트에서 변경을 찾지 못한 추측뿐이다. 근거가 없어 문제로 쓰기 어렵다. keep.md의 스냅샷 비교(P12 · P14 · P15)와 키워드 검사로 걸린다 |
| 21 | 영업 상태 버그(화 · 목은 항상 closed)와 시간대 | 업그레이드로 생기는 문제가 아니라 원래 있던 버그다. keep.md에는 「지금 동작 유지」로 적었고, 고칠지는 내가 따로 정한다 |
| 22 | `USE_L10N` 제거, `DEFAULT_AUTO_FIELD` | 설정이 남아도 동작에 영향이 없다고 본다(후자는 명시되어 있어 변경 없음). 저장소 설정 부분만 P10에 포함했다 |
| 26 | `pageurl` · `richtext` · `wagtailuserbar` 태그 | 공식 노트에서 변경을 찾지 못한 추측뿐이다 |
| 27 | 문의 폼 템플릿의 렌더링 방식 | 템플릿이 필드를 수동으로 그려 Django 6.0에서 제거된 렌더러를 쓰지 않는다 |
| 28 | ☰ 메뉴 (jQuery 1.12.4 + Bootstrap 3) | 파일이 저장소 안에 있어 패키지 업그레이드의 직접 영향이 없다. 정적 파일 서빙은 P10에서 다룬다 |
| 29 | Google 지도 키 · 외부 스크립트 | 이번 업그레이드와 무관한 외부 서비스 상태다 |
| 30 | 정적 파일이 DEBUG에서만 서빙됨 | 운영 정적 서빙은 P10에 포함됨 (중복) |
| 36 | SQLite 최소 버전 | 로컬 SQLite가 3.53.1로 충분하다. Python 3.12 빌드가 쓰는 SQLite만 확인하면 된다 |
| 37 | API 주소에 들어가는 사이트 호스트 | 업그레이드로 바뀌지 않는다. 같은 DB를 쓰면 그대로이고, 값 확인은 P12에서 한다 |

> 「17」의 일부(v2 API의 8.2 deprecation · 9.0 분리)는 이번 목표(8.1) 밖이라 P12의 참고로만 적었다.
