# bakerydemo — 현행 판으로 올리기

레거시 bakerydemo(Wagtail 2.16 · Django 4.0 · Python 3.10)를 올린다. 대화마다 읽히므로 늘 지킬 규칙만 둔다.

## 목표

- **Wagtail 8.1 · Django 6 · Python 3.12**
- 올린 뒤에도 지킬 기능은 `notes/requests.md`의 「유지할 기능」대로다.

## 폴더

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 메모: 요청 · 차이 분석 · 지킬 기능 · 문제 기록 | 묻지 않고 쓴다 |
| `tests/expected/` | 기대값 | 고치지 않는다 |
| `requirements/` | 패키지 목록 | 묻고 고친다 |
| `.claude/` | 스킬 · 권한 설정 | 묻고 고친다 |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 저장소 루트에서 실행한다.

| 하는 일 | 명령 (Windows PowerShell) |
|---|---|
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |

- Git Bash에서는 `.venv/Scripts/python.exe`로 바꾼다.

## 공통 규칙

- 목표 판으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다. 멈춘 이유를 사람에게 알린다.
- 커밋과 태그는 사람이 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 내가 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
