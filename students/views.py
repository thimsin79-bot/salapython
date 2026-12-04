from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import redirect, render

# ទិន្នន័យគំរូ (មិនទាន់ប្រើ database)
STUDENTS = [
    {"id": 1, "name": "Thim Sin", "gender": "Male", "class_name": "Class A", "subject": "Mathematics", "score": 92.5, "average": 91.2},
    {"id": 2, "name": "Chan Dara", "gender": "Male", "class_name": "Class A", "subject": "Physics", "score": 85, "average": 86.4},
    {"id": 3, "name": "ICT", "gender": "Female", "class_name": "Class B", "subject": "ICT", "score": 78.25, "average": 77.8},
    {"id": 4, "name": "Sok Dara", "gender": "Male", "class_name": "Class A", "subject": "Mathematics", "score": 88, "average": 88.9},
    {"id": 5, "name": "Chan Sreyneang", "gender": "Female", "class_name": "Class B", "subject": "Chemistry", "score": 95, "average": 94.6},
    {"id": 6, "name": "Kim Vuthy", "gender": "Male", "class_name": "Class C", "subject": "Physics", "score": 72, "average": 71.5},
    {"id": 7, "name": "Ly Sopheak", "gender": "Female", "class_name": "Class A", "subject": "Biology", "score": 81, "average": 82.3},
    {"id": 8, "name": "Meas Pisey", "gender": "Female", "class_name": "Class B", "subject": "English", "score": 90, "average": 90.4},
    {"id": 9, "name": "Nhem Chanthy", "gender": "Female", "class_name": "Class C", "subject": "History", "score": 67.5, "average": 66.9},
    {"id": 10, "name": "Prak Vanna", "gender": "Male", "class_name": "Class A", "subject": "Mathematics", "score": 99, "average": 98.7},
    {"id": 11, "name": "Roth Sithy", "gender": "Male", "class_name": "Class B", "subject": "ICT", "score": 84.25, "average": 83.6},
    {"id": 12, "name": "Sam Nang", "gender": "Male", "class_name": "Class C", "subject": "Physics", "score": 76, "average": 75.2},
    {"id": 13, "name": "Vong Sovan", "gender": "Female", "class_name": "Class B", "subject": "English", "score": 89.5, "average": 89.8},
]

FIELDS = ("name", "gender", "class_name", "subject", "score", "average", "photo")


def _mention(average):
    if average >= 90:
        return "Excellent"
    if average >= 80:
        return "Very Good"
    if average >= 70:
        return "Good"
    if average >= 60:
        return "Fair"
    if average >= 50:
        return "Pass"
    return "Fail"


def _recompute_ranks():
    STUDENTS.sort(key=lambda s: s["average"], reverse=True)
    for rank, student in enumerate(STUDENTS, start=1):
        student["rank"] = rank
        student["mention"] = _mention(student["average"])


_recompute_ranks()


def _find_student(student_id):
    return next((s for s in STUDENTS if s["id"] == student_id), None)


def _form_data(request, student=None):
    """Values to prefill the form: from POST, an existing student, or blanks."""
    if request.method == "POST":
        return {field: request.POST.get(field, "") for field in FIELDS}
    if student:
        return {field: student.get(field, "") for field in FIELDS}
    return {"name": "", "gender": "Male", "class_name": "Class A", "subject": "", "score": "", "average": "", "photo": ""}


def _apply_form(data, student):
    def _number(field, default=0.0):
        try:
            return float(data.get(field) or default)
        except (TypeError, ValueError):
            return default

    score = _number("score")
    average = _number("average", score) or score
    student.update(
        {
            "name": data["name"].strip(),
            "gender": (data.get("gender") or "Male").strip() or "Male",
            "class_name": (data.get("class_name") or "").strip() or "Class A",
            "subject": (data.get("subject") or "").strip() or "General",
            "score": score,
            "average": average,
            "photo": (data.get("photo") or "").strip(),
        }
    )


def student_list(request):
    query = request.GET.get("q", "").strip()
    students = STUDENTS
    if query:
        needle = query.lower()
        students = [
            s
            for s in students
            if needle in s["name"].lower()
            or needle in s["class_name"].lower()
            or needle in s["subject"].lower()
            or needle in s["gender"].lower()
            or needle in s["mention"].lower()
        ]

    paginator = Paginator(students, 5)
    page_obj = paginator.get_page(request.GET.get("page"))
    context = {"title": "Student List", "page_obj": page_obj, "query": query}
    return render(request, "students/student_list.html", context)


def student_add(request):
    error = ""
    data = _form_data(request)
    if request.method == "POST":
        if data["name"].strip():
            student = {"id": max((s["id"] for s in STUDENTS), default=0) + 1}
            _apply_form(data, student)
            STUDENTS.append(student)
            _recompute_ranks()
            return redirect("students:student_detail", student_id=student["id"])
        error = "Name is required."

    context = {"title": "Add New Student", "data": data, "student": None, "is_edit": False, "error": error}
    return render(request, "students/student_form.html", context)


def student_edit(request, student_id):
    student = _find_student(student_id)
    if student is None:
        raise Http404("Student not found")

    error = ""
    data = _form_data(request, student)
    if request.method == "POST":
        if data["name"].strip():
            _apply_form(data, student)
            _recompute_ranks()
            return redirect("students:student_detail", student_id=student["id"])
        error = "Name is required."

    context = {"title": "Edit Student", "data": data, "student": student, "is_edit": True, "error": error}
    return render(request, "students/student_form.html", context)


def student_delete(request, student_id):
    student = _find_student(student_id)
    if student is None:
        raise Http404("Student not found")

    if request.method == "POST":
        STUDENTS.remove(student)
        _recompute_ranks()
        return redirect("students:student_list")

    return render(request, "students/student_delete.html", {"title": "Delete Student", "student": student})


def student_detail(request, student_id):
    student = _find_student(student_id)
    if student is None:
        raise Http404("Student not found")
    return render(request, "students/student_detail.html", {"student": student})
