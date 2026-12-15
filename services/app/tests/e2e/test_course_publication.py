import json
import secrets
from uuid import uuid4

import allure
import pytest
from playwright.sync_api import Page, expect, sync_playwright


# Close the synchronous Playwright driver before pytest runs the next AnyIO test.
@pytest.fixture
def playwright():
    with sync_playwright() as driver:
        yield driver


@pytest.fixture
def browser(playwright, browser_name, browser_type_launch_args):
    with getattr(playwright, browser_name).launch(**browser_type_launch_args) as instance:
        yield instance


@pytest.fixture
def browser_context_args(pytestconfig, tmp_path):
    size = {"width": 1280, "height": 800}
    options = {"viewport": size}
    if pytestconfig.getoption("--video") != "off":
        options.update(record_video_dir=tmp_path, record_video_size=size)
    return options


def execute(page: Page, method, path, *, parameters=None, body=None, status=200):
    """Submit one Swagger UI form and read the server response shown below it."""
    operation = (
        page.locator(f".opblock-{method.lower()}")
        .filter(has=page.locator(f'.opblock-summary-path[data-path="/api/v1/{path}"]'))
        .first
    )
    summary = operation.locator(".opblock-summary-control")
    summary.click()
    operation.get_by_role("button", name="Try it out", exact=True).click()
    response = operation.locator(".live-responses-table")
    expect(response).to_be_hidden()
    for name, value in (parameters or {}).items():
        operation.locator(f'tr[data-param-name="{name}"] input').fill(str(value))
    if body is not None:
        operation.locator("textarea.body-param__text").fill(json.dumps(body, indent=2))
    operation.get_by_role("button", name="Execute", exact=True).click()
    expect(response.locator("tbody .response-col_status")).to_have_text(str(status))
    result = response.locator("tbody .response-col_description .highlight-code pre").first
    result.scroll_into_view_if_needed()
    data = json.loads(result.inner_text())
    operation.get_by_role("button", name="Clear", exact=True).click()
    operation.get_by_role("button", name="Cancel", exact=True).click()
    summary.click()
    return data


def authorize(page, token):
    page.get_by_role("button", name="Authorize", exact=True).click()
    dialog = page.locator(".dialog-ux")
    logout = dialog.get_by_role("button", name="Remove authorization", exact=True)
    expect(dialog.locator("input").or_(logout)).to_be_visible()
    if logout.is_visible():
        logout.click()
    dialog.locator("input").fill(token)
    dialog.get_by_role("button", name="Apply credentials", exact=True).click()
    dialog.get_by_role("button", name="Close", exact=True).click()


@allure.title("Publish a course and enroll a student through Swagger UI")
def test_draft_becomes_visible_and_enrollment_freezes_content(page, api_url, admin_credentials):
    page.goto(f"{api_url}docs")
    title = f"Python lists {uuid4().hex[:12]}"
    lesson = {"title": "Lists", "content": "A list is mutable.", "position": 1}
    account = {"username": f"student_{uuid4().hex}", "password": secrets.token_urlsafe(24)}

    with allure.step("Create a draft course and lesson as the administrator"):
        admin = execute(page, "POST", "auth/login", body=admin_credentials)["access_token"]
        authorize(page, admin)
        course = execute(page, "POST", "admin/courses", body={"title": title}, status=201)
        course_id = {"course_id": course["id"]}
        created = execute(
            page,
            "POST",
            "admin/courses/{course_id}/lessons",
            parameters=course_id,
            body=lesson,
            status=201,
        )
        lesson_id = {"lesson_id": created["id"]}

    with allure.step("Register a student and search for the unpublished course"):
        execute(
            page,
            "POST",
            "auth/register",
            status=201,
            body={**account, "first_name": "Python", "last_name": "Student"},
        )
        student = execute(page, "POST", "auth/login", body=account)["access_token"]
        authorize(page, student)
        assert execute(page, "GET", "courses", parameters={"search": title})["items"] == []

    with allure.step("Publish the course as the administrator"):
        authorize(page, admin)
        execute(
            page,
            "PUT",
            "admin/courses/{course_id}",
            parameters=course_id,
            body={"title": title, "published": True},
        )

    with allure.step("Find the published course, enroll, and check initial progress"):
        authorize(page, student)
        (match,) = execute(page, "GET", "courses", parameters={"search": title})["items"]
        assert match["id"] == course["id"]
        execute(page, "POST", "courses/{course_id}/enroll", parameters=course_id, status=201)
        (entry,) = execute(page, "GET", "me/courses")["items"]
        assert entry["course"]["id"] == course["id"]
        assert entry["progress_percent"] == 0

    with allure.step("Attempt to edit the enrolled lesson, then read its original content"):
        authorize(page, admin)
        execute(
            page,
            "PUT",
            "admin/lessons/{lesson_id}",
            parameters=lesson_id,
            body={**lesson, "content": "Revised text."},
            status=409,
        )
        authorize(page, student)
        saved = execute(page, "GET", "lessons/{lesson_id}", parameters=lesson_id)
        assert saved["content"] == lesson["content"]
