const form = document.getElementById("todo-form");
const titleInput = document.getElementById("title");
const descInput = document.getElementById("description");
const deadlineInput = document.getElementById("deadline");
const errorEl = document.getElementById("error");
const listEl = document.getElementById("todo-list");
const emptyEl = document.getElementById("empty");
const summaryEl = document.getElementById("summary");
const searchInput = document.getElementById("search");
const filterButtons = document.querySelectorAll(".filters button");

let todos = [];
let filter = "all";
let renderCount = 0;
let editingId = null; // 지금 수정 중인 할 일 번호

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.error || "요청에 실패했습니다.");
  }
  return res.status === 204 ? null : res.json();
}

function showError(msg) {
  errorEl.textContent = msg;
  errorEl.hidden = !msg;
}

function isOverdue(todo) {
  if (!todo.deadline || todo.completed) return false;
  return todo.deadline < toDateText(new Date());
}

// 검색과 필터는 서버의 models/read.py(find_todos)가 처리하고, 여기서는 결과만 그린다.
async function render() {
  const current = ++renderCount;
  const params = new URLSearchParams({ q: searchInput.value, status: filter });
  const visible = await api(`/api/todos?${params}`);
  if (current !== renderCount) return; // 더 최근 검색이 있으면 늦게 온 결과는 버린다.

  // 달력 보기에서는 달력을 그리고, 목록에는 고른 날짜의 할 일만 보여준다.
  let shown = visible;
  if (isCalendarView) {
    drawCalendar(visible);
    shown = visible.filter((t) => t.deadline === selectedDate);
  }

  listEl.innerHTML = "";
  for (const todo of shown) {
    const li = document.createElement("li");
    li.className = "todo" + (todo.completed ? " done" : "");

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = todo.completed;
    checkbox.addEventListener("change", () => toggleTodo(todo));

    if (todo.id === editingId) {
      li.append(checkbox, buildEditForm(todo));
      listEl.appendChild(li);
      continue;
    }

    const body = document.createElement("div");
    body.className = "body";

    const title = document.createElement("div");
    title.className = "title";
    title.textContent = todo.title;
    body.appendChild(title);

    if (todo.description) {
      const desc = document.createElement("div");
      desc.className = "desc";
      desc.textContent = todo.description;
      body.appendChild(desc);
    }

    if (todo.deadline) {
      const dl = document.createElement("div");
      dl.className = "deadline" + (isOverdue(todo) ? " overdue" : "");
      dl.textContent = "마감: " + todo.deadline + (isOverdue(todo) ? " (지남)" : "");
      body.appendChild(dl);
    }

    const edit = document.createElement("button");
    edit.className = "ghost";
    edit.textContent = "수정";
    edit.addEventListener("click", () => {
      editingId = todo.id;
      render();
    });

    const del = document.createElement("button");
    del.className = "ghost delete";
    del.textContent = "삭제";
    del.addEventListener("click", () => deleteTodo(todo));

    li.append(checkbox, body, edit, del);
    listEl.appendChild(li);
  }

  emptyEl.hidden = shown.length > 0;
  emptyEl.textContent =
    todos.length === 0 || isCalendarView
      ? "할 일이 없습니다."
      : "조건에 맞는 할 일이 없습니다.";
  const remaining = todos.filter((t) => !t.completed).length;
  summaryEl.textContent = `남은 할 일 ${remaining}개 / 전체 ${todos.length}개`;
}

function buildEditForm(todo) {
  const editForm = document.createElement("form");
  editForm.className = "body edit-form";

  const title = document.createElement("input");
  title.type = "text";
  title.value = todo.title;
  title.maxLength = 100;

  const desc = document.createElement("textarea");
  desc.rows = 2;
  desc.value = todo.description;
  desc.placeholder = "내용 (선택)";

  const deadline = document.createElement("input");
  deadline.type = "date";
  deadline.value = todo.deadline;

  const error = document.createElement("p");
  error.className = "error";
  error.hidden = true;

  const save = document.createElement("button");
  save.type = "submit";
  save.textContent = "저장";

  const cancel = document.createElement("button");
  cancel.type = "button";
  cancel.className = "secondary";
  cancel.textContent = "취소";
  cancel.addEventListener("click", () => {
    editingId = null;
    render();
  });

  const row = document.createElement("div");
  row.className = "row";
  const buttons = document.createElement("div");
  buttons.className = "buttons";
  buttons.append(cancel, save);
  row.append(deadline, buttons);

  editForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await saveTodo(todo.id, {
        title: title.value,
        description: desc.value,
        deadline: deadline.value,
      });
    } catch (err) {
      error.textContent = err.message;
      error.hidden = false;
    }
  });

  editForm.append(title, desc, row, error);
  setTimeout(() => title.focus());
  return editForm;
}

// 수정은 서버의 models/update.py(update_todo)가 처리한다.
async function saveTodo(id, changes) {
  const updated = await api(`/api/todos/${id}`, {
    method: "PATCH",
    body: JSON.stringify(changes),
  });
  todos = todos.map((t) => (t.id === updated.id ? updated : t));
  editingId = null;
  render();
}

async function loadTodos() {
  todos = await api("/api/todos");
  render();
}

async function toggleTodo(todo) {
  const updated = await api(`/api/todos/${todo.id}`, {
    method: "PATCH",
    body: JSON.stringify({ completed: !todo.completed }),
  });
  todos = todos.map((t) => (t.id === updated.id ? updated : t));
  render();
}

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && editingId !== null) {
    editingId = null;
    render();
  }
});

async function deleteTodo(todo) {
  if (!confirm(`"${todo.title}"을(를) 삭제할까요?`)) return;
  await api(`/api/todos/${todo.id}`, { method: "DELETE" });
  todos = todos.filter((t) => t.id !== todo.id);
  render();
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const todo = await api("/api/todos", {
      method: "POST",
      body: JSON.stringify({
        title: titleInput.value,
        description: descInput.value,
        deadline: deadlineInput.value,
      }),
    });
    todos.push(todo);
    form.reset();
    showError("");
    render();
    titleInput.focus();
  } catch (err) {
    showError(err.message);
  }
});

searchInput.addEventListener("input", render);

filterButtons.forEach((btn) =>
  btn.addEventListener("click", () => {
    filter = btn.dataset.filter;
    filterButtons.forEach((b) => b.classList.toggle("active", b === btn));
    render();
  })
);

loadTodos();
