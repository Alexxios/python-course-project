def add_question(admin, lesson, prompt, options):
    admin(
        "POST",
        f"admin/lessons/{lesson['id']}/questions",
        status=201,
        json={"prompt": prompt, "options": options, "correct_option": 0, "position": 1},
    )


def publish(admin, course):
    admin(
        "PUT", f"admin/courses/{course['id']}", json={"title": course["title"], "published": True}
    )


def enroll(student, course):
    student("POST", f"courses/{course['id']}/enroll", status=201)


def progress(student, course):
    return student("GET", f"me/courses/{course['id']}/progress")


def attempts(student, course):
    return student("GET", "me/attempts", params={"course_id": course["id"]})["items"]


def submission(question, answer):
    option = question["options"].index(answer)
    return {"answers": [{"question_id": question["id"], "option": option}]}


def answer_lesson(student, lesson, answer):
    path = f"lessons/{lesson['id']}"
    (question,) = student("GET", path)["questions"]
    return student("POST", f"{path}/attempts", status=201, json=submission(question, answer))
