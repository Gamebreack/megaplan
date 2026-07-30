"""Simple Todo API sample application."""


class TodoApp:

    def __init__(self):
        self.todos = []
        self._next_id = 1

    def add_todo(self, title: str) -> dict:
        if not title or not title.strip():
            raise ValueError("Title cannot be empty")
        todo = {"id": self._next_id, "title": title.strip(), "completed": False}
        self.todos.append(todo)
        self._next_id += 1
        return todo

    def list_todos(self) -> list[dict]:
        return list(self.todos)

    def complete_todo(self, todo_id: int) -> dict:
        for todo in self.todos:
            if todo["id"] == todo_id:
                todo["completed"] = True
                return todo
        raise KeyError(f"Todo with id {todo_id} not found")
