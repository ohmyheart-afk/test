# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능과, 「됐다」고 볼 조건, 고쳐도 되는 파일의 범위를 적은 문서다.
- 요청: `notes/requests.md` · 지킬 기능: `notes/keep.md` · 풀 문제와 근거: `notes/problems.md` · 차이 분석: `notes/gap.md` · 규칙: `CLAUDE.md`
- 기대값은 업무 규칙으로 계산한 값이 아니라 **2022년 원본(`e6ce35a`의 코드)이 실제로 낸 출력**이다. 원본이 버그처럼 보여도 바로잡지 않는다.
- 기대값 파일(`tests/expected/`)은 고치지 않는다. 테스트가 실패하면 테스트와 기대값은 두고 멈춘다(CLAUDE.md 「공통 규칙」).
- 확인하지 못한 것은 「추측」이라고 쓴다.

## 목표

| 항목 | 값 | 지금(레거시) |
|---|---|---|
| Python | 3.12 | 3.10.22 |
| Django | 6.x | 4.0.10 |
| Wagtail | 8.1 | 2.16.3 |

- 목표 판으로 한 번에 올린다(CLAUDE.md 「공통 규칙」).
- 지킬 것은 `notes/requests.md`의 「유지할 기능」이다. 유지할 기능의 세부는 `notes/keep.md`에 있다.

## 유지할 기능

한 묶음의 모든 줄이 대상이다. ★ 줄은 올리기로 깨질 위험이 커서 먼저 본다. 줄마다의 정답 데이터셋은 `notes/keep.md`에 있다(여기에 다시 적지 않는다).

| 묶음 | 유지할 기능 (`notes/keep.md`의 절) | 기대값의 출처 | 올리기 전 값(원본이 낸 것) |
|---|---|---|---|
| A | 메뉴 · 공통: 로고, 위 메뉴 6개, 강조, ☰ 메뉴, 빵부스러기, 푸터, 404 | `notes/keep.md` A | 메뉴: Breads · Locations · Blog · Gallery · Contact Us · About |
| B | 홈: 히어로 · CTA, 추천 구역 4 · 3 · 6개 상한, 프로모 | `notes/keep.md` B | 구역 1은 4개, 구역 2는 3개, 구역 3은 6개 |
| C | 블로그: 발행일 내림차순, 태그 8개, 태그별 글 수, 없는 태그 이동 | `notes/keep.md` C | 글 6개, 태그 8개 |
| D | 빵: 12개씩 쪽 나누기, 원산지 · 종류, 상세 | `notes/keep.md` D | 11개 · 1쪽 |
| E | 매장: 목록, 영업시간, 영업 상태 문구 | `notes/keep.md` E | 6곳. 화 · 목은 영업 중이어도 closed(원본 동작 그대로) |
| F | 검색: 글 · 빵 · 매장, 0건 · 빈 검색어, 비공개 제외, 10개씩 | `notes/keep.md` F | `bread` → 6건, `yeast` → 1건 |
| G | 문의: 5칸, 감사 화면, 실패 시 감사 화면 없음, CSRF | `notes/keep.md` G | 정상 제출 → 「Thanks!」 |
| G-2 | 화면에 안 보이는 결과: 제출 저장 1건, 메일 1통(받는 사람 · 제목 · 본문 5줄), 검색어 기록 | `notes/keep.md` G-2 | 검색어 기록 chocolate 2 · london 1 · circus 1 |
| H | 기타 화면: About · Gallery · Contact Us, 본문 블록, 이미지 | `notes/keep.md` H | Gallery 이미지 11장 |
| I | 외부 API: `/api/v2/pages/` 응답의 키와 값, 필터, 오류 응답, images · documents, 사이트맵 | `notes/keep.md` I | 총 30건, 한 번에 20개, 사이트맵 `<url>` 30개 |
| J | 데이터: 페이지 · 이미지 · 관계 수, 기존 제출 · 검색어 기록, 본문 열림, 마이그레이션 | `notes/keep.md` J | 페이지 31 · 이미지 37 |

- 기대값 파일(`tests/expected/`)이 아직 없다(폴더 자체가 없음). 올리기 전 원본의 API 응답 47개와 화면 HTML 36개는 임시 폴더의 스냅샷에만 있다. 기대값 파일의 형식과 채우는 사람은 정해지지 않았다.
- 묶음 E의 화 · 목 영업 상태를 「지금 동작 유지」로 둘지 「고쳐서 올린다」로 둘지는 열려 있다. 정해질 때까지 원본 출력(closed)이 기대값이다.

## 완료 기준

모든 행이 통과해야 「됐다」다. 한 행이라도 실패하면 완료가 아니다. 「지금」 열은 올리기 전 레거시에서 직접 돌려 본 값이다.

| 번호 | 기준 | 확인 방법 | 통과 조건 | 지금(레거시) |
|---|---|---|---|---|
| K1 | 목표 판으로 떴다 | `python --version` · `manage.py --version` · Wagtail 버전 조회 | Python 3.12.x · Django 6.x · Wagtail 8.1.x | 3.10.22 · 4.0.10 · 2.16.3 |
| K2 | 앱이 오류 없이 뜬다 | `manage.py check` | `System check identified no issues` | 통과(이슈 없음) |
| K3 | 테스트가 실제로 돈다 | `manage.py test` | `Found N test(s)`에서 **N ≥ 1**이고 `OK`. 테스트 0개는 통과가 아니다 | **`Found 0 test(s)` · `Ran 0 tests` · `OK`** (테스트가 없어도 통과로 나온다) |
| K4 | 마이그레이션이 밀려 있지 않다 | `manage.py makemigrations --check --dry-run` | 종료 코드 0(바뀔 것 없음) | **종료 코드 1** — 레거시에 이미 `blog`의 `0004_alter_blogpagetag_tag`(필드 `tag` 변경)가 밀려 있다. 올릴 때 이 보류분을 어떻게 할지는 사람이 정한다 |
| K5 | 유지할 기능이 원본과 같다 | 기대값 파일(`tests/expected/`)과 `notes/keep.md`의 정답 데이터셋을 쓰는 테스트 | ★ 줄 전부와 나머지 줄 전부 통과. ★ 줄마다 테스트가 1개 이상 | 테스트 0개 → 확인 불가 |
| K6 | 외부 API 응답이 같다 | 올리기 전 응답 스냅샷과 같은 요청 47개의 응답 비교 | 키와 값이 같다. 달라진 것은 이유를 적고 사람이 받는다 | 스냅샷은 임시 폴더에만 있음 |
| K7 | 데이터가 그대로다 | DB 사본에서 `migrate` 후 개수 · 기존 제출 · 검색어 기록 확인 | `notes/keep.md` J와 같다 | 페이지 31 · 이미지 37 · 제출 1건 · 검색어 3건 |
| K8 | 기대값 파일을 안 건드렸다 | `git status` · `git diff --stat -- tests/expected` | `tests/expected/` 변경 0건 | 폴더 없음 |
| K9 | 변경이 범위 안에만 있다 | `git status` · `git diff` | 바뀐 파일이 아래 「고칠 파일」 안에만 있다 | 변경 없음(`notes/` · `CLAUDE.md` · `.claude/` · `harness/`만 새 파일) |
| K10 | 커밋에 셋업이 만든 것이 끼지 않았다 | 커밋하기 전 `git status --short`와 `git diff --cached --name-only` | `.venv*` · `bakerydemodb*` · `bakerydemo/media/` · `bakerydemo/collect_static/` · `.claude/settings.local.json`이 없다 | 지금 추적되는 것 중에는 없음 |

## 변경 범위

고칠 파일은 `notes/problems.md`에서 내가 고른 문제의 것만이다. 아래는 후보이고, 고른 문제에 해당하지 않는 파일은 고치지 않는다.

### 고칠 파일 (후보 — 문제 번호는 `notes/problems.md`)

| 구분 | 파일 | 문제 |
|---|---|---|
| 패키지 | `requirements/base.txt` · `requirements/production.txt` · `runtime.txt` · `Dockerfile` | P1 · P2 · P3 · P10 |
| 설정 | `bakerydemo/settings/base.py` · `bakerydemo/settings/production.py` | P4 · P5 · P8 · P9 · P10 |
| 기동 | `manage.py` · `bakerydemo/wsgi.py` · `bakerydemo/urls.py` | P3 · P4 |
| 코드 | `bakerydemo/base/{models.py,blocks.py,wagtail_hooks.py,templatetags/navigation_tags.py,management/commands/load_initial_data.py}` · `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` · `bakerydemo/search/views.py` | P4 · P5 · P6 · P7 · P8 · P16 |
| 마이그레이션 | `bakerydemo/*/migrations/*.py`(기존 import 정리와 새 마이그레이션) | P4 · P6 |
| 템플릿 | `bakerydemo/templates/includes/head.html`(아이콘 패키지를 바꿀 때만) | P2 |

- 템플릿 · 정적 파일은 스냅샷 비교(K6 · K5)에서 차이가 나올 때만 고친다(P14 · P15).
- `requirements/`와 `.claude/`는 묻고 고친다(CLAUDE.md 「폴더」). `notes/`는 묻지 않고 쓴다.

### 고치지 않을 파일

| 파일 | 이유 |
|---|---|
| `tests/expected/**` | 기대값. 어떤 방법으로도 고치지 않는다 |
| `.venv/` (원본 가상환경) | 2022년 원본 환경. 올릴 환경은 따로 만든다 |
| `bakerydemodb` (원본 DB) · `bakerydemo/media/**` | 원본 데이터. 확인은 복사본에서 한다 |
| `bakerydemo/base/fixtures/bakerydemo.json` | 원본 초기 데이터 |
| `bakerydemo/static/**` | 화면의 정적 파일(jQuery · Bootstrap 등). 패키지 업그레이드의 직접 영향이 없다 |
| `bakerydemo/api.py` | 공식 8.1 노트에서 v2 API 변경이 없다(변경이 나타나면 이 줄을 다시 본다) |
| `.gitignore` · `.gitattributes` · `.git/` | 커밋과 태그는 사람이 한다 |
| `../setup/**` | 저장소 밖 셋업 도구 |

## 하지 말 것

- 기대값 수정, 테스트가 실패해서 테스트를 고치는 일
- 원본 `.venv`와 원본 DB를 바꾸는 일(설치 · 삭제 · 마이그레이션 · 서버 실행으로 쓰기 포함)
- 테스트 0개를 통과로 보고하는 일
- 커밋 · 태그 · 푸시(사람이 한다)
