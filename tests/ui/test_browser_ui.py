import re

import pytest
from playwright.sync_api import expect


@pytest.mark.ui
def test_browser_user_can_create_edit_complete_reopen_and_delete_todos(page, base_url):
    page.goto(base_url)
    expect(page.get_by_text("Nothing here yet. Add the first task.")).to_be_visible()

    page.get_by_label("Add a task").fill("Book dentist")
    page.get_by_role("button", name="Add").click()
    expect(page.get_by_text("Book dentist")).to_be_visible()

    page.get_by_role("button", name="Edit").click()
    page.get_by_label("Edit task title").fill("Book annual dentist visit")
    page.get_by_role("button", name="Save").click()
    expect(page.get_by_text("Book annual dentist visit")).to_be_visible()

    toggle = page.get_by_role("checkbox", name="Mark Book annual dentist visit complete")
    toggle.check()
    expect(page.locator(".todo-title")).to_have_class(re.compile(r"\bis-completed\b"))

    page.get_by_role("checkbox", name="Mark Book annual dentist visit active").uncheck()
    expect(page.locator(".todo-title")).not_to_have_class(re.compile(r"\bis-completed\b"))

    page.get_by_role("button", name="Delete").click()
    expect(page.get_by_text("Nothing here yet. Add the first task.")).to_be_visible()


@pytest.mark.ui
def test_browser_shows_invalid_feedback_and_a_new_context_has_an_empty_list(browser, page, base_url):
    page.goto(base_url)
    page.get_by_role("button", name="Add").click()
    expect(page.get_by_role("alert")).to_be_visible()

    page.get_by_label("Add a task").fill("Session-only task")
    page.get_by_role("button", name="Add").click()
    expect(page.get_by_text("Session-only task")).to_be_visible()

    new_context = browser.new_context()
    try:
        new_page = new_context.new_page()
        new_page.goto(base_url)
        expect(new_page.get_by_text("Nothing here yet. Add the first task.")).to_be_visible()
        expect(new_page.get_by_text("Session-only task")).not_to_be_visible()
    finally:
        new_context.close()