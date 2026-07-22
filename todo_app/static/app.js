const form = document.querySelector("#todo-form");
const titleInput = document.querySelector("#new-todo");
const list = document.querySelector("#todo-list");
const emptyState = document.querySelector("#empty-state");
const feedback = document.querySelector("#feedback");

function showFeedback(message) {
  feedback.textContent = message;
  feedback.hidden = !message;
}

async function request(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) {
    throw new Error(data.error || "The request could not be completed.");
  }
  return data;
}

function createButton(label, handler) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = label;
  button.addEventListener("click", handler);
  return button;
}

function renderTodo(todo) {
  const item = document.createElement("li");
  item.className = "todo";
  item.dataset.todoId = todo.id;

  const toggle = document.createElement("input");
  toggle.type = "checkbox";
  toggle.checked = todo.completed;
  toggle.setAttribute("aria-label", `Mark ${todo.title} ${todo.completed ? "active" : "complete"}`);
  toggle.addEventListener("change", async () => {
    try {
      await request(`/api/todos/${todo.id}`, {
        method: "PATCH",
        body: JSON.stringify({ completed: toggle.checked }),
      });
      await loadTodos();
    } catch (error) {
      showFeedback(error.message);
      toggle.checked = !toggle.checked;
    }
  });

  const title = document.createElement("span");
  title.className = "todo-title";
  title.textContent = todo.title;
  if (todo.completed) {
    title.classList.add("is-completed");
  }

  const actions = document.createElement("div");
  actions.className = "actions";
  actions.append(
    createButton("Edit", () => startEditing(item, todo)),
    createButton("Delete", async () => {
      try {
        await request(`/api/todos/${todo.id}`, { method: "DELETE" });
        await loadTodos();
      } catch (error) {
        showFeedback(error.message);
      }
    }),
  );

  item.append(toggle, title, actions);
  return item;
}

function startEditing(item, todo) {
  const input = document.createElement("input");
  input.type = "text";
  input.value = todo.title;
  input.maxLength = 200;
  input.setAttribute("aria-label", "Edit task title");

  const save = createButton("Save", async () => {
    try {
      await request(`/api/todos/${todo.id}`, {
        method: "PATCH",
        body: JSON.stringify({ title: input.value }),
      });
      await loadTodos();
    } catch (error) {
      showFeedback(error.message);
      input.focus();
    }
  });
  const cancel = createButton("Cancel", () => loadTodos());

  item.replaceChildren(input, save, cancel);
  input.focus();
}

function renderTodos(todos) {
  list.replaceChildren(...todos.map(renderTodo));
  emptyState.hidden = todos.length > 0;
}

async function loadTodos() {
  try {
    const data = await request("/api/todos");
    renderTodos(data.todos);
  } catch (error) {
    showFeedback(error.message);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  showFeedback("");
  try {
    await request("/api/todos", {
      method: "POST",
      body: JSON.stringify({ title: titleInput.value }),
    });
    form.reset();
    titleInput.focus();
    await loadTodos();
  } catch (error) {
    showFeedback(error.message);
  }
});

loadTodos();