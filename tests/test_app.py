"""웹 서버(app.py) API 테스트. 실제 todos.json 대신 임시 파일을 쓴다."""

import tempfile
import unittest
from pathlib import Path

import app
from models import storage


class AppTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.real_file = storage.TODO_FILE
        storage.TODO_FILE = Path(self.tmp.name) / "todos.json"
        self.client = app.app.test_client()

    def tearDown(self):
        storage.TODO_FILE = self.real_file
        self.tmp.cleanup()

    def add(self, **body):
        return self.client.post("/api/todos", json=body)

    def test_add_and_list(self):
        res = self.add(title="과제", description="보고서", deadline="2027-1-5")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.get_json()["deadline"], "2027-01-05")
        self.assertEqual(len(self.client.get("/api/todos").get_json()), 1)

    def test_saved_to_file(self):
        self.add(title="저장 확인")
        self.assertEqual(storage.load_todos()[0]["title"], "저장 확인")

    def test_search_and_filter(self):
        self.add(title="과제", description="보고서")
        self.add(title="운동")
        self.client.patch("/api/todos/2", json={"completed": True})
        titles = lambda q: [t["title"] for t in self.client.get("/api/todos" + q).get_json()]
        self.assertEqual(titles("?q=보고서"), ["과제"])
        self.assertEqual(titles("?status=done"), ["운동"])
        self.assertEqual(self.client.get("/api/todos?status=weird").status_code, 400)

    def test_bad_add_input(self):
        cases = [
            {"title": ""},
            {"title": None},
            {"title": 123},
            {"title": "x", "deadline": "내일"},
            {"title": "x", "description": 5},
        ]
        for body in cases:
            with self.subTest(body=body):
                res = self.add(**body)
                self.assertEqual(res.status_code, 400)
                self.assertIn("error", res.get_json())
        self.assertEqual(self.client.post("/api/todos", json=[1]).status_code, 400)
        self.assertEqual(storage.load_todos(), [])

    def test_null_description_is_empty(self):
        self.assertEqual(self.add(title="x", description=None).get_json()["description"], "")

    def test_update(self):
        self.add(title="과제")
        res = self.client.patch("/api/todos/1", json={"title": "과제2", "completed": True})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["title"], "과제2")
        self.assertTrue(storage.load_todos()[0]["completed"])

    def test_bad_update(self):
        self.add(title="과제")
        for body in ({"title": " "}, {"completed": "false"}, {"deadline": "내일"}):
            with self.subTest(body=body):
                self.assertEqual(self.client.patch("/api/todos/1", json=body).status_code, 400)
        self.assertEqual(self.client.patch("/api/todos/99", json={"title": "x"}).status_code, 404)
        self.assertEqual(storage.load_todos()[0]["title"], "과제")

    def test_delete(self):
        self.add(title="과제")
        self.assertEqual(self.client.delete("/api/todos/1").status_code, 204)
        self.assertEqual(self.client.delete("/api/todos/1").status_code, 404)
        self.assertEqual(storage.load_todos(), [])


if __name__ == "__main__":
    unittest.main()
