from models.todo_utils import TodoError

STATUSES = ("all", "active", "done")


def find_todos(todos, keyword="", status="all"):
    """검색어와 완료 여부에 맞는 할 일만 골라 새 리스트로 돌려준다.

    status: "all"(전체), "active"(진행중), "done"(완료). 그 밖의 값이면 TodoError.
    """
    if status not in STATUSES:
        raise TodoError("상태는 all, active, done 중 하나여야 합니다.")

    words = keyword.lower().split()  # "과제 보고서" -> ["과제", "보고서"]
    result = []

    for todo in todos:
        if status == "active" and todo["completed"]:
            continue
        if status == "done" and not todo["completed"]:
            continue

        # 제목과 내용을 합친 글에 검색 단어가 모두 있으면 보여준다.
        text = (todo["title"] + "\n" + (todo.get("description") or "")).lower()
        if all(word in text for word in words):
            result.append(todo)

    return result
