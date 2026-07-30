"""Unit tests for Simple Todo API sample application."""

import pytest
from app import TodoApp


def test_add_todo():
    app = TodoApp()
    todo = app.add_todo("Buy milk")
    assert todo["id"] == 1
    assert todo["title"] == "Buy milk"
    assert todo["completed"] is False


def test_list_todos():
    app = TodoApp()
    app.add_todo("Buy milk")
    app.add_todo("Write docs")
    todos = app.list_todos()
    assert len(todos) == 2


def test_complete_todo():
    app = TodoApp()
    todo = app.add_todo("Buy milk")
    updated = app.complete_todo(todo["id"])
    assert updated["completed"] is True


def test_add_empty_todo_raises():
    app = TodoApp()
    with pytest.raises(ValueError):
        app.add_todo("   ")
