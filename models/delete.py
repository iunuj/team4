from models.todo_utils import find_todo


def delete_todo(todos, todo_id):
    """번호로 할 일을 찾아 지우고, 지운 할 일을 돌려준다.

    그 번호가 없으면 None을 돌려준다.
    """
    todo = find_todo(todos, todo_id)
    if todo is not None:
        todos.remove(todo)
    return todo
