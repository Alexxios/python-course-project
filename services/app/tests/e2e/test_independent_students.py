from .learning import answer_lesson, attempts, enroll, progress


def test_two_students_have_independent_progress_and_grades(published, register_student, login):
    course, first, second = published
    alice = login(register_student())
    bob = login(register_student())
    enroll(alice, course)
    enroll(bob, course)

    earned = answer_lesson(alice, first, "list")
    assert earned["passed"] is True
    assert progress(alice, course)["progress_percent"] == 50
    assert attempts(alice, course) == [earned]
    assert alice("GET", f"lessons/{second['id']}")["id"] == second["id"]

    assert progress(bob, course)["progress_percent"] == 0
    assert attempts(bob, course) == []
    bob("GET", f"lessons/{second['id']}", status=403)
