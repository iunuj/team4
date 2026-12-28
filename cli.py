"""콘솔에서 쓰는 할 일 관리 메뉴.

웹사이트(app.py)와 같은 기능 함수와 같은 todos.json을 쓰므로,
여기서 바꾼 내용이 사이트에도 그대로 보인다.
"""

from models.add import add_todo
from models.delete import delete_todo
from models.read import find_todos
from models.storage import load_todos, save_todos
from models.todo_utils import TodoError, find_todo
from models.update import update_todo


def show_todos(todos):
    """할 일 목록을 화면에 출력한다."""
    if not todos:
        print("보여줄 할 일이 없습니다.")
        return

    for todo in todos:
        mark = "완료" if todo["completed"] else "진행중"
        deadline = todo["deadline"] or "없음"
        print(f'{todo["id"]}. {todo["title"]} [{mark}] 마감일자: {deadline}')
        if todo["description"]:
            print(f'   {todo["description"]}')

    print(f"총 {len(todos)}개")


def ask_id(todos):
    """번호를 입력받아 해당하는 할 일의 번호를 돌려준다. 없으면 None."""
    show_todos(todos)
    if not todos:
        return None
    try:
        todo_id = int(input("번호: "))
    except ValueError:
        print("번호는 숫자로 입력해주세요.")
        return None
    if find_todo(todos, todo_id) is None:
        print("그 번호의 할 일이 없습니다.")
        return None
    return todo_id


def add_menu(todos):
    todo = add_todo(
        todos,
        input("제목: "),
        input("내용: "),
        input("마감일자 (예: 2027-01-10): "),
    )
    print(f'{todo["id"]}번 할 일을 추가했습니다.')


def read_menu(todos):
    statuses = {"1": "all", "2": "active", "3": "done"}
    choice = input("1.전체 2.진행중 3.완료: ").strip()
    keyword = input("검색어 (없으면 Enter): ")
    print()
    show_todos(find_todos(todos, keyword, statuses.get(choice, "all")))


def update_menu(todos):
    todo_id = ask_id(todos)
    if todo_id is None:
        return
    todo = find_todo(todos, todo_id)

    # 그냥 Enter를 누르면 None이 되어 원래 값이 그대로 남는다.
    print("바꾸지 않을 항목은 그냥 Enter를 누르세요.")
    title = input(f'제목 [{todo["title"]}]: ') or None
    description = input(f'내용 [{todo["description"]}]: ') or None
    deadline = input(f'마감일자 [{todo["deadline"] or "없음"}]: ') or None
    answer = input("완료했나요? (y/n): ").strip().lower()
    completed = {"y": True, "n": False}.get(answer)

    update_todo(todos, todo_id, title, description, deadline, completed)
    print(f"{todo_id}번 할 일을 수정했습니다.")


def delete_menu(todos):
    todo_id = ask_id(todos)
    if todo_id is None:
        return
    todo = delete_todo(todos, todo_id)
    print(f'"{todo["title"]}"을(를) 삭제했습니다.')


MENUS = {"1": add_menu, "2": read_menu, "3": update_menu, "4": delete_menu}


def main():
    while True:
        print("\n===== 할 일 관리 =====")
        choice = input("1.추가 2.조회 3.변경 4.삭제 0.종료: ").strip()

        if choice == "0":
            print("종료합니다.")
            break
        if choice not in MENUS:
            print("메뉴에 있는 번호를 입력해주세요.")
            continue

        # 메뉴마다 파일을 새로 읽어서, 그사이 사이트에서 바뀐 내용도 반영한다.
        todos = load_todos()
        try:
            MENUS[choice](todos)
        except TodoError as error:
            print(error)
            continue
        save_todos(todos)


if __name__ == "__main__":
    main()
