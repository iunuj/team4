"""할 일을 todos.json 파일에 저장하고 불러온다.

할 일 형태(팀 공통)
{
    "id": 1,                     # 번호 (할 일을 구분하는 값, 수정 불가)
    "title": "장보기",            # 제목 (필수)
    "description": "우유, 계란",   # 내용 (비워도 됨)
    "deadline": "2027-01-05",    # 마감일자 (YYYY-MM-DD, 없으면 "")
    "completed": False           # 완료 여부
}
"""

import json
from pathlib import Path

# todos.json은 app.py와 같은 폴더에 둔다.
TODO_FILE = Path(__file__).resolve().parent.parent / "todos.json"


def load_todos():
    if not TODO_FILE.exists():
        return []
    return json.loads(TODO_FILE.read_text(encoding="utf-8"))


def save_todos(todos):
    text = json.dumps(todos, ensure_ascii=False, indent=2)
    TODO_FILE.write_text(text, encoding="utf-8")
