from models.todo_utils import check_deadline, check_description, check_title


def add_todo(todos, title, description="", deadline=""):
    """할 일을 목록 끝에 추가하고, 만든 할 일을 돌려준다.

    제목이 비었거나 마감일자가 잘못되면 TodoError가 난다.
    """
    todo = {
        "id": max((todo["id"] for todo in todos), default=0) + 1,
        "title": check_title(title),
        "description": check_description(description),
        "deadline": check_deadline(deadline),
        "completed": False,
    }
    todos.append(todo)
    return todo
