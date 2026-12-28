"""추가·조회·변경·삭제 기능이 함께 쓰는 검사와 찾기 함수.

함수 약속(팀 공통)
- 입력이 잘못되면 TodoError를 낸다. 오류 문장은 그대로 사용자에게 보여줘도 된다.
- 번호로 찾는 할 일이 없으면 None을 돌려준다.
"""

from datetime import datetime


class TodoError(ValueError):
    """사용자 입력이 잘못됐을 때 내는 오류."""


def check_title(title):
    """제목 앞뒤 공백을 지워 돌려준다. 비어 있으면 TodoError."""
    title = title.strip()
    if not title:
        raise TodoError("제목을 입력해주세요.")
    return title


def check_description(description):
    """내용 앞뒤 공백을 지워 돌려준다. 비어 있어도 된다."""
    return description.strip()


def check_deadline(deadline):
    """마감일자를 YYYY-MM-DD로 맞춰 돌려준다. 비어 있으면 ""."""
    deadline = deadline.strip()
    if not deadline:
        return ""
    try:
        # 2027-1-5처럼 입력해도 2027-01-05로 맞춰 저장한다.
        return datetime.strptime(deadline, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise TodoError(
            "마감일자를 YYYY-MM-DD 형식의 올바른 날짜로 입력해주세요."
        ) from None


def find_todo(todos, todo_id):
    """번호로 할 일을 찾는다. 없으면 None."""
    return next((todo for todo in todos if todo["id"] == todo_id), None)
