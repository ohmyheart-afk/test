# bakerydemo 업그레이드 — 지킬 기능 체크리스트 (Wagtail 8.1 · Django 6 · Python 3.12)

올린 뒤에도 그대로여야 하는 기능을 한 줄에 하나씩, 내 말로 적는다. 이 한 줄이 테스트가 되고 검사 출력의 한 줄이 된다.

- 범위는 유저가 보는 화면, 외부 연동 API, 화면에 바로 안 보이는 결과(보낸 문의 · 메일 · 검색어 기록)다. 어드민은 제외한다.
- 업그레이드로 깨질 위험이 큰 기능은 앞에 ★를 붙인다 (근거는 `notes/gap.md`).
- 입력에 따라 결과가 달라지는 기능은 그 아래에 「정답 데이터셋」을 `입력 → 정답`으로 적는다.
- 경계가 있는 기능은 경계의 양쪽을 다 적는다 (12개/13개, 10개/11개, 17:00/17:01).
- 정답은 레거시 앱(Wagtail 2.16 · Django 4.0 · Python 3.10)을 2026-12-14에 실제로 띄워 확인한 값이다. 「*(테스트 데이터 필요)*」는 초기 데이터에 없어 만들어야 확인되는 값이고, 「*(브라우저로 확인)*」은 화면을 직접 열어야 하는 값이다.
- API 응답과 화면 HTML 원본은 올리기 전 상태로 저장해 두었다 (스냅샷). 올린 뒤 같은 요청으로 비교한다.
  - 위치: `C:\Users\t\AppData\Local\Temp\claude\s\021207000632\scratchpad\snapshot-before\` (임시 폴더라 정리될 수 있어 옮겨 두는 것을 권한다)

## A. 메뉴 · 공통
- ★ 로고(The Wagtail Bakery)를 누르면 홈(`/`)으로 간다
- ★ 위 메뉴는 「메뉴에 표시」를 켠 최상위 페이지만, 이 순서로 나온다
  - 정답 (초기 데이터): Breads → Locations → Blog → Gallery → Contact Us → About (6개)
- ★ 지금 보는 섹션의 메뉴 항목이 강조된다
  - 정답: 블로그 글을 보면 Blog가 강조
- ★ 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열리고, 다시 누르면 닫힌다 *(브라우저로 확인)*
- 하위 메뉴가 있는 항목은 드롭다운으로 열린다 (초기 데이터에는 하위 메뉴가 없다 *(테스트 데이터 필요)*)
- 홈이 아닌 화면에는 빵부스러기가 보이고, 홈에는 없다
- 푸터가 모든 화면에 보인다 (「Copyright …」와 링크들)
- 없는 주소는 404 화면이 뜬다
- 머리글 검색창에서 `/search`(끝에 `/` 없음)로 보내면 `/search/?q=…`로 이동해 결과가 나온다 (301)

## B. 홈
- 히어로 제목 · 문구 · CTA가 보이고, CTA(「Learn more about Wagtail」)를 누르면 `/about/`로 간다
- ★ 추천 구역은 하위 페이지를 구역별 상한까지만 보여 준다
  - 정답 (초기 데이터): 구역 1 Breads(11개 중 4개) · 구역 2 Locations(6개 중 3개) · 구역 3 Blog(6개 중 6개)
  - 구역 3의 6개 상한 경계(7개째부터 빠짐)는 *(테스트 데이터 필요)*
- 프로모 영역(이미지 · 제목 · 문구)이 보인다

## C. 블로그
- ★ 글 목록은 발행일 내림차순이다
  - 정답 (초기 데이터, 글 6개): The Great Icelandic Baking Show(Mar 21) → Desserts with Benefits(Feb 24) → Bread and Circuses(Feb 14) → The Joy of (Baking) Soda(Feb 8) → The Greatest Thing Since Sliced Bread(Feb 2) → Tracking Wild Yeast(Jan 12)
  - 발행일이 같거나 비어 있는 글의 위치 *(테스트 데이터 필요)*
- ★ 목록 위 태그는 글들의 태그를 중복 없이 이름순으로 보여 준다
  - 정답: 8개 — baking, dessert, fermentation, fire, grain, sandwich, soda, yeast
- ★ 태그를 누르면(`/blog/tags/<태그>/`) 그 태그의 글만 남고 「Viewing all blog posts by 태그」가 뜬다
  - 정답: yeast → 3개(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda) / fermentation → 2개 / grain → 2개 / baking · dessert · fire · sandwich · soda → 각 1개
- ★ 없는 태그 주소는 블로그 목록(`/blog/`)으로 이동하고 「There are no blog posts tagged with "nope"」 안내가 뜬다
- ★ `/blog/tags/`(태그 없음)는 `/blog/`로 이동한다
- 목록 카드에 제목 · 소개(15단어까지) · 발행일 · 저자(여러 명은 쉼표로)가 보인다
- 글 상세에 소개 · 저자(아바타와 이름) · 발행일 · 본문 · 태그 버튼이 보이고, 태그 버튼을 누르면 그 태그의 글 목록으로 간다
  - 정답: Tracking Wild Yeast 상세의 태그 버튼은 yeast, fermentation
- 글이 하나도 없으면 「Oh, snap…」 문구가 뜬다 *(테스트 데이터 필요)*

## D. 빵
- ★ 목록은 첫 발행이 최근인 순이고 12개씩 나눈다
  - 정답 (초기 데이터, 11개 → 1쪽): Bolani, Black bread, Bhakri, Bazin, Bammy, Baguette, Bagel, Arepa, Appam, Anpan, Anadama
  - 경계: 12개 → 1쪽, 13개 → 2쪽(12 + 1) *(테스트 데이터 필요)*
- ★ `?page=abc`, `?page=2`, `?page=99`는 모두 1쪽(11개)과 같은 화면이다 (쪽이 하나뿐이라 마지막 쪽 = 1쪽)
- ★ 목록 카드에 빵 이름 · 원산지(Origin) · 종류(Type)가 보이고, 값이 없으면 그 줄이 빠진다
  - 정답: Anadama = United States (New England) / Yeast bread
- ★ 상세에 원산지 · 종류 · 재료가 보이고, 재료가 없으면 재료 칸이 빠진다
  - 정답: 초기 데이터에는 재료가 달린 빵이 없어 재료 칸이 안 보인다. 재료가 있을 때 표시 *(테스트 데이터 필요)*
- 빵 이름을 누르면 그 빵의 상세 화면으로 간다
- 쪽 이동 링크는 목록에 빵이 2개 이상일 때 보인다 (현재 코드 동작 그대로)

## E. 매장
- ★ 목록은 매장 이름순이고 주소와 「Map」 링크(`google.com/maps/?q=위도,경도`)가 보인다
  - 정답 (초기 데이터, 6곳): Akranes, Hof, Höfn, Reykjavik, Selfoss, Vik
- ★ 상세에 요일별 영업시간이 보이고, 휴무일은 「Closed」로 나온다
  - 정답: Akranes = 월 09–18, 화 09–20, 수 06–18, 목 09–22, 금 09–18, 토 09–13, 일 휴무
- ★ 영업 상태 문구는 영업 중이면 「This location is currently open」, 아니면 「Sorry, this location is currently closed」이다
  - 정답 데이터셋 (Akranes, 서버 시각을 고정해서 확인):
    - 월요일 12:00 · 09:00 정각 · 18:00 정각 → 「open」 (경계 포함)
    - 월요일 08:59 · 18:01 → 「closed」
    - 수요일 12:00 · 금요일 12:00 · 토요일 12:00 → 「open」
    - 일요일 12:00(휴무) → 「closed」
    - 화요일 12:00 → 「closed」, 목요일 12:00 → 「closed」 ← **기존 버그**: 저장된 요일 값이 `TUES`/`THUR`인데 코드가 `TUE`/`THU`와 비교해 화·목은 영업 중이어도 항상 closed가 나온다. **지금 동작을 유지할지, 고쳐서 올릴지 아직 정해지지 않았다** (임시로 「지금 동작 유지」로 적음)
- 주소(줄바꿈 유지)와 지도 영역(Google 지도 스크립트 + 위도/경도)이 보인다 *(지도 표시는 브라우저로 확인)*

## F. 검색
- ★ 머리글 검색창에 입력해 보내면 `/search/?q=…`로 가서 결과가 나온다
- ★ 맞는 글 · 빵 · 매장이 나오고, 종류가 글 「Blog post:」, 매장 「Location:」, 빵 「Bread」로 구분된다
  - 정답 데이터셋 (입력 → 정답, 나오는 항목의 집합만 비교하고 순서는 비교하지 않는다):
    - `yeast` → 글 1건(Tracking Wild Yeast)
    - `Icelandic` → 글 1건(The Great Icelandic Baking Show)
    - `Reykjavik` → 매장 1건
    - `Anadama` → 빵 1건
    - `bread` → 6건 (빵 Bagel · Black bread + 글 4건: Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread)
- ★ 결과가 0개면 「No results found」, 검색어가 비어 있으면 「You didn't search for anything!」가 뜬다
  - 정답: `zzzz` · `street` → 「No results found」 / `?q=` → 「You didn't search for anything!」
- ★ 비공개로 바꾼 페이지는 검색에 나오지 않는다
  - 정답: 빵 Anpan을 비공개로 바꾼 뒤 `Anpan` 검색 → 0건
- ★ 한 쪽에 10개씩 보여 준다. 잘못된 쪽은 1쪽, 범위 밖은 마지막 쪽이다
  - 경계: 10건 → 1쪽, 11건 → 2쪽 *(테스트 데이터 필요)*

## G. 문의
- ★ 문의 화면(`/contact-us/`)에 Subject · Your Name · Your Email · Purpose · Body 5칸이 필수(*)로 보인다
  - 정답: Purpose는 Comment / Question / Feedback 중에서 고른다
- ★ 모두 채워 보내면 「Thanks! We've received your message and will get back to you shortly.」가 뜬다
- ★ 한 칸이라도 비었거나, Purpose가 목록 밖의 값이거나, 이메일 형식이 틀리면 감사 화면이 뜨지 않는다
  - 정답 데이터셋 (정상 입력에서 한 칸씩 바꿈): Subject 빈칸 · Your Name 빈칸 · Your Email 빈칸 · Purpose 빈칸 · Body 빈칸 · Your Email `not-email` · Purpose `Bogus` → 각각 감사 화면 없음, 저장 0건
- CSRF 토큰 없이 보내면 403이 뜬다

## G-2. 화면에 안 보이는 결과 (문의 · 검색어)
- ★ 정상으로 보낸 문의는 DB에 1건 저장된다
  - 정답: subject · your_name · your_email · purpose · body와 제출 시각이 저장 (예: `Hi` / `Kim` / `kim@example.com` / `Question` / `Hello there`)
- ★ 정상으로 보낸 문의는 메일이 1통 나간다 (개발 설정은 콘솔 출력)
  - 정답: 받는 사람 `us@example.com`, 보내는 사람 `you@example.com`, 제목 「Contact message from Wagtail Demo site」, 본문은 5줄(`Subject: Hi` · `Your Name: Kim` · `Your Email: kim@example.com` · `Purpose: Question` · `Body: Hello there`)
- ★ 실패한 제출(빈 칸 · 이메일 형식 오류 · Purpose 오류)은 저장도 메일도 없다
- ★ 검색어는 검색할 때마다 기록되고, 같은 검색어는 횟수가 늘어난다
  - 정답 (올리기 전 기존 기록): chocolate 2 · london 1 · circus 1 — 올린 뒤에도 이 기록이 남아 있어야 한다
- 비공개 페이지는 사이트맵과 API에도 나오지 않는다

## H. 기타 화면
- About(`/about/`)과 Gallery(`/gallery/`)가 열리고 소개 · 본문 · 갤러리 이미지가 보인다 (Gallery 이미지 11장)
- Contact Us가 열린다
- 본문 블록(제목 · 문단 · 인용 · 이미지 · 임베드)이 글 · 빵 · 매장 본문에서 같은 모양으로 나온다
- ★ 이미지가 모든 화면에서 깨지지 않고 나온다

## I. 외부 연동 API
- ★ `/api/v2/pages/`는 200이고 `meta.total_count`가 30이며, 한 번에 20개를 준다 (`?offset=20`으로 나머지 10개)
- ★ 항목의 키는 `id` · `meta` · `title`이고, `meta`는 `type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`이다
  - 정답 (첫 항목): `id` 60, `type` `base.HomePage`, `html_url` `http://127.0.0.1:8000/`, `slug` `home`, `locale` `en`, `title` 「Welcome to the Wagtail Bakery!」
- ★ 주소는 `http://127.0.0.1:8000/...` 형식이다 (사이트 설정의 호스트와 포트가 들어간다)
- ★ 목록 조건이 지금처럼 동작한다
  - 정답 데이터셋 (입력 → 정답): `?type=blog.BlogPage` → 6건 / `?type=breads.BreadPage` → 11건 / `?search=yeast` → 1건(id 62) / `?slug=reykjavik` → 1건(id 65) / `?child_of=3` → 11건 / `?limit=5&offset=28` → 2건(Contact Us · About)
- ★ 상세 `/api/v2/pages/62/`는 목록보다 `meta`에 `show_in_menus` · `seo_title` · `search_description` 등이 더 들어간다
- ★ 오류 응답도 그대로다 (JSON `message` 문구까지)
  - 정답: `?limit=500` → 400 「limit cannot be higher than 20」 / `?nonsense=1` → 400 「query parameter is not an operation or a recognised field: nonsense」 / `?fields=zzz&type=blog.BlogPage` → 400 「unknown fields: zzz」 / `/api/v2/pages/99999/` → 404 「No Page matches the given query.」
  - 참고: `?fields=date_published,tags` 같은 필드 지정은 지금도 400 오류다 (이 앱은 API 필드를 따로 내보내지 않는다). 이 오류가 유지돼야 한다
- `/api/v2/images/`는 37건, `/api/v2/documents/`는 0건이다
- `/sitemap.xml`이 열리고 `<url>`이 30개다 (공개 페이지 주소)

## J. 데이터
- ★ 페이지 31개(루트 포함)의 부모 · 순서 · slug · URL이 그대로다
- ★ 이미지 37장과 컬렉션이 그대로이고 원본 파일이 열린다
- 글 6 · 태그 연결 12 · 빵 11 · 매장 6 · 영업시간 42 · 사람 4 · 문의 칸 5개가 그대로다
- 기존 문의 제출 1건과 검색어 기록 3건이 남아 있다
- 본문(StreamField)이 새 버전에서 에러 없이 열리고 같은 화면을 만든다
- 기존 마이그레이션이 새 버전에서 이어서 적용된다 (DB 사본으로 확인)
