from .learning import answer_lesson, attempts, enroll, progress


def test_student_retries_finishes_and_returns_to_saved_results(published, register_student, login):
    course, first, second = published
    credentials = register_student()
    student = login(credentials)
    enroll(student, course)
    second_path = f"lessons/{second['id']}"

    failed = answer_lesson(student, first, "tuple")
    assert failed["passed"] is False
    assert progress(student, course)["progress_percent"] == 0
    student("GET", second_path, status=403)

    passed = answer_lesson(student, first, "list")
    assert passed["passed"] is True
    assert progress(student, course)["progress_percent"] == 50
    assert student("GET", second_path)["content"] == second["content"]
    student("POST", f"{second_path}/complete")
    student("POST", "auth/logout", status=204)

    returning = login(credentials)
    final = progress(returning, course)
    assert final["progress_percent"] == 100
    assert final["next_lesson_id"] is None
    history = attempts(returning, course)
    assert [(a["id"], a["passed"], a["score"]) for a in history] == [
        (passed["id"], True, 100),
        (failed["id"], False, 0),
    ]
