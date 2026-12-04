from django.core.paginator import Paginator
from django.db.models import F, Q, Window
from django.db.models.functions import Rank
from django.shortcuts import get_object_or_404, redirect, render

from .models import Student

FIELDS = ("name", "gender", "class_name", "subject", "score", "average", "photo")

# Average range for each mention label, used to support searching by mention.
MENTION_RANGES = (
    ("Excellent", 90, None),
    ("Very Good", 80, 90),
    ("Good", 70, 80),
    ("Fair", 60, 70),
    ("Pass", 50, 60),
    ("Fail", 0, 50),
)


def _search_filter(query):
    condition = (
        Q(name__icontains=query)
        | Q(class_name__icontains=query)
        | Q(subject__icontains=query)
        | Q(gender__icontains=query)
    )
    needle = query.lower()
    for label, low, high in MENTION_RANGES:
        if needle in label.lower():
            range_condition = Q(average__gte=low)
            if high is not None:
                range_condition &= Q(average__lt=high)
            condition |= range_condition
    return condition


def _form_data(request, student=None):
    """Values to prefill the form: from POST, an existing student, or blanks."""
    if request.method == "POST":
        return {field: request.POST.get(field, "") for field in FIELDS}
    if student:
        return {field: getattr(student, field, "") or "" for field in FIELDS}
    return {"name": "", "gender": "Male", "class_name": "Class A", "subject": "", "score": "", "average": "", "photo": ""}


def _apply_form(data, student):
    def _number(field, default=0.0):
        try:
            return float(data.get(field) or default)
        except (TypeError, ValueError):
            return default

    score = _number("score")
    average = _number("average", score) or score
    student.name = data["name"].strip()
    student.gender = (data.get("gender") or "Male").strip() or "Male"
    student.class_name = (data.get("class_name") or "").strip() or "Class A"
    student.subject = (data.get("subject") or "").strip() or "General"
    student.score = score
    student.average = average
    student.photo = (data.get("photo") or "").strip()


def student_list(request):
    query = request.GET.get("q", "").strip()
    students = Student.objects.annotate(
        db_rank=Window(expression=Rank(), order_by=F("average").desc())
    )
    if query:
        students = students.filter(_search_filter(query))

    paginator = Paginator(students, 5)
    page_obj = paginator.get_page(request.GET.get("page"))
    context = {"title": "Student List", "page_obj": page_obj, "query": query}
    return render(request, "students/student_list.html", context)


def student_add(request):
    error = ""
    data = _form_data(request)
    if request.method == "POST":
        if data["name"].strip():
            student = Student()
            _apply_form(data, student)
            student.save()
            return redirect("students:student_detail", student_id=student.id)
        error = "Name is required."

    context = {"title": "Add New Student", "data": data, "student": None, "is_edit": False, "error": error}
    return render(request, "students/student_form.html", context)


def student_edit(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    error = ""
    data = _form_data(request, student)
    if request.method == "POST":
        if data["name"].strip():
            _apply_form(data, student)
            student.save()
            return redirect("students:student_detail", student_id=student.id)
        error = "Name is required."

    context = {"title": "Edit Student", "data": data, "student": student, "is_edit": True, "error": error}
    return render(request, "students/student_form.html", context)


def student_delete(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    if request.method == "POST":
        student.delete()
        return redirect("students:student_list")

    return render(request, "students/student_delete.html", {"title": "Delete Student", "student": student})


def student_detail(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    return render(request, "students/student_detail.html", {"student": student})
