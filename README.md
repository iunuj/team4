# team4
부트캠프 팀 4


## 투두리스트 웹사이트 실행

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

브라우저에서 http://localhost:8000 접속. 할 일은 `todos.json`에 저장됩니다.

## 콘솔에서 쓰기

```bash
python cli.py
```

웹사이트와 같은 `todos.json`을 쓰므로, 콘솔에서 바꾼 내용이 사이트에도 보입니다.

## 테스트

```bash
python -m unittest -v
```

## 파일 구조 (MVC)

| 역할 | 파일 | 하는 일 |
|---|---|---|
| Model (데이터) | `models/add.py` | 추가: `add_todo(todos, title, description, deadline)` → 만든 할 일 |
| | `models/read.py` | 조회: `find_todos(todos, keyword, status)` → 할 일 목록 |
| | `models/update.py` | 변경: `update_todo(todos, todo_id, ...)` → 수정한 할 일 / 없으면 `None` |
| | `models/delete.py` | 삭제: `delete_todo(todos, todo_id)` → 지운 할 일 / 없으면 `None` |
| | `models/todo_utils.py` | 기능들이 함께 쓰는 검사(제목·마감일)와 번호로 찾기, `TodoError` |
| | `models/storage.py` | `todos.json`에 저장하고 불러오기, 할 일 형태 설명 |
| View (화면) | `templates/index.html` | 화면의 뼈대 |
| | `static/` | 디자인(CSS)과 동작(JS) |
| Controller (연결) | `app.py` | 사이트 서버. 요청을 받아 Model에 맡기고 결과를 돌려주기 |

`cli.py`는 사이트 대신 콘솔에서 쓰는 메뉴로, 같은 Model과 같은 파일을 쓴다. `tests/`에는 기능 함수와 사이트 API 테스트가 있다.

```
templates, static (View) ──> app.py (Controller) ─┐
                                                  ├─> models (Model) ──> todos.json
                             cli.py (콘솔 메뉴) ──┘
```

### 기능 함수 약속

- 모두 할 일 목록 `todos`를 첫 번째로 받고, 그 목록을 직접 고친다. 파일 저장은 `app.py`·`cli.py`가 `storage.py`로 한다.
- 입력이 잘못되면 `TodoError`를 낸다. 오류 문장은 그대로 사용자에게 보여줘도 된다.
- 번호로 찾는 할 일이 없으면 `None`을 돌려준다.
