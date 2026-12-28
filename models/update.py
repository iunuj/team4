from models.todo_utils import check_deadline, check_description, check_title, find_todo


def update_todo(todos, todo_id, title=None, description=None, deadline=None, completed=None):
    """번호로 할 일을 찾아 수정하고, 수정한 할 일을 돌려준다. 바꿀 값만 넘기면 된다.

    그 번호가 없으면 None을 돌려준다.
    제목이 비었거나 마감일자가 잘못되면 TodoError가 난다.
    """
    todo = find_todo(todos, todo_id)
    if todo is None:
        return None

    # 먼저 모두 검사한다. 하나라도 잘못되면 아무것도 바꾸지 않는다.
    changes = {}
    if title is not None:
        changes["title"] = check_title(title)
    if description is not None:
        changes["description"] = check_description(description)
    if deadline is not None:
        changes["deadline"] = check_deadline(deadline)
    if completed is not None:
        changes["completed"] = completed

    todo.update(changes)
    return todo
