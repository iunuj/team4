"""기능 함수(add, read, update, delete, todo_utils) 테스트."""

import unittest

from models.add import add_todo
from models.delete import delete_todo
from models.read import find_todos
from models.todo_utils import TodoError, check_deadline, find_todo
from models.update import update_todo


def sample():
    return [
        {"id": 1, "title": "과제 제출", "description": "보고서 PDF로 내기",
         "deadline": "2027-01-10", "completed": False},
        {"id": 2, "title": "Git 공부", "description": "",
         "deadline": "", "completed": True},
        {"id": 3, "title": "발표 준비", "description": "슬라이드 만들고 연습",
         "deadline": "2027-01-05", "completed": False},
    ]


class TodoUtilsTest(unittest.TestCase):
    def test_check_deadline_normalizes(self):
        self.assertEqual(check_deadline(" 2027-1-5 "), "2027-01-05")
        self.assertEqual(check_deadline(""), "")

    def test_check_deadline_rejects_bad_date(self):
        for bad in ("내일", "2027-13-01", "2027/01/05"):
            with self.assertRaises(TodoError):
                check_deadline(bad)

    def test_find_todo(self):
        self.assertEqual(find_todo(sample(), 2)["title"], "Git 공부")
        self.assertIsNone(find_todo(sample(), 99))


class AddTest(unittest.TestCase):
    def test_add_returns_new_todo(self):
        todos = sample()
        todo = add_todo(todos, "  장보기 ", " 우유 ", "2027-2-1")
        self.assertEqual(todo, {"id": 4, "title": "장보기", "description": "우유",
                                "deadline": "2027-02-01", "completed": False})
        self.assertIs(todos[-1], todo)

    def test_first_id_is_1(self):
        self.assertEqual(add_todo([], "처음")["id"], 1)

    def test_id_not_reused_after_delete(self):
        todos = sample()
        delete_todo(todos, 2)
        self.assertEqual(add_todo(todos, "새 할 일")["id"], 4)

    def test_bad_input_changes_nothing(self):
        todos = sample()
        for title, deadline in (("  ", ""), ("제목", "내일")):
            with self.assertRaises(TodoError):
                add_todo(todos, title, "", deadline)
        self.assertEqual(todos, sample())


class ReadTest(unittest.TestCase):
    def ids(self, **kwargs):
        return [t["id"] for t in find_todos(sample(), **kwargs)]

    def test_status(self):
        self.assertEqual(self.ids(), [1, 2, 3])
        self.assertEqual(self.ids(status="active"), [1, 3])
        self.assertEqual(self.ids(status="done"), [2])

    def test_keyword_all_words_case_insensitive(self):
        self.assertEqual(self.ids(keyword="보고서"), [1])
        self.assertEqual(self.ids(keyword="과제 pdf"), [1])
        self.assertEqual(self.ids(keyword="git"), [2])
        self.assertEqual(self.ids(keyword="git", status="active"), [])

    def test_bad_status(self):
        with self.assertRaises(TodoError):
            find_todos(sample(), status="weird")

    def test_survives_old_null_description(self):
        todos = [{"id": 1, "title": "옛 데이터", "description": None,
                  "deadline": "", "completed": False}]
        self.assertEqual(len(find_todos(todos, "옛")), 1)


class UpdateTest(unittest.TestCase):
    def test_update_only_given_fields(self):
        todos = sample()
        todo = update_todo(todos, 1, title=" 과제 ", completed=True)
        self.assertEqual(todo["title"], "과제")
        self.assertTrue(todo["completed"])
        self.assertEqual(todo["description"], "보고서 PDF로 내기")

    def test_clear_deadline(self):
        self.assertEqual(update_todo(sample(), 1, deadline="")["deadline"], "")

    def test_missing_id(self):
        self.assertIsNone(update_todo(sample(), 99, title="x"))

    def test_bad_input_changes_nothing(self):
        todos = sample()
        with self.assertRaises(TodoError):
            update_todo(todos, 1, title="새 제목", deadline="내일")
        self.assertEqual(todos, sample())


class DeleteTest(unittest.TestCase):
    def test_delete_returns_removed(self):
        todos = sample()
        self.assertEqual(delete_todo(todos, 2)["title"], "Git 공부")
        self.assertEqual([t["id"] for t in todos], [1, 3])

    def test_missing_id(self):
        todos = sample()
        self.assertIsNone(delete_todo(todos, 99))
        self.assertEqual(todos, sample())


if __name__ == "__main__":
    unittest.main()
