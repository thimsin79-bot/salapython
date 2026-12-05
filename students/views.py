from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.paginator import Paginator
from django.db.models import Avg, Count, F, Q, Window
from django.db.models.functions import Rank
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import SignupForm
from .models import Student, Subject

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

MENTION_ORDER = [label for label, _low, _high in MENTION_RANGES]

MENTION_COLORS = {
    "Excellent": "#059669",
    "Very Good": "#2563eb",
    "Good": "#6366f1",
    "Fair": "#d97706",
    "Pass": "#ea580c",
    "Fail": "#dc2626",
}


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


@login_required
def dashboard(request):
    students = Student.objects.all()
    total = students.count()
    average = students.aggregate(avg=Avg("average"))["avg"] or 0
    passed = students.filter(average__gte=50).count()
    pass_rate = round(passed * 100 / total) if total else 0
    top_student = students.order_by("-average", "name").first()

    class_rows = (
        students.values("class_name")
        .annotate(avg=Avg("average"), count=Count("id"))
        .order_by("-avg")
    )
    classes = [
        {
            "name": row["class_name"],
            "avg": round(row["avg"] or 0, 1),
            "count": row["count"],
            "pct": max(0, min(round(row["avg"] or 0), 100)),
        }
        for row in class_rows
    ]

    counts = {label: 0 for label in MENTION_ORDER}
    for student in students:
        counts[student.mention] = counts.get(student.mention, 0) + 1

    mention_legend = []
    segments = []
    cursor = 0.0
    for label in MENTION_ORDER:
        count = counts[label]
        pct = (count * 100 / total) if total else 0
        color = MENTION_COLORS[label]
        mention_legend.append(
            {"label": label, "count": count, "pct": round(pct), "color": color}
        )
        if count:
            segments.append(f"{color} {cursor:.2f}% {cursor + pct:.2f}%")
            cursor += pct
    mention_gradient = (
        f"conic-gradient({', '.join(segments)})"
        if segments
        else "conic-gradient(#e5e9f2 0% 100%)"
    )

    context = {
        "title": "Dashboard",
        "total": total,
        "average": average,
        "pass_rate": pass_rate,
        "top_student": top_student,
        "classes": classes,
        "mention_legend": mention_legend,
        "mention_gradient": mention_gradient,
        "recent": students.order_by("-created_at", "-id")[:5],
        "top_students": students.order_by("-average", "name")[:5],
        "today": timezone.localdate(),
    }
    return render(request, "students/dashboard.html", context)


@login_required
def subject_list(request):
    error = ""
    if request.method == "POST":
        name = (request.POST.get("name") or "").strip()
        code = (request.POST.get("code") or "").strip()
        if not name:
            error = "Subject name is required."
        elif Subject.objects.filter(name__iexact=name).exists():
            error = f'"{name}" already exists.'
        else:
            Subject.objects.create(name=name, code=code)
            messages.success(request, f'Subject "{name}" added.')
            return redirect("students:subject_list")

    subjects = (
        Subject.objects.annotate(student_count=Count("students"))
        .prefetch_related("students")
        .order_by("name")
    )
    context = {"title": "Subjects", "subjects": subjects, "error": error}
    return render(request, "students/subject_list.html", context)


@login_required
def subject_detail(request, subject_id):
    subject = get_object_or_404(Subject, id=subject_id)

    if request.method == "POST":
        selected = Student.objects.filter(id__in=request.POST.getlist("students"))
        subject.students.set(selected)
        messages.success(request, f"Updated students for {subject.name}.")
        return redirect("students:subject_detail", subject_id=subject.id)

    context = {
        "title": subject.name,
        "subject": subject,
        "all_students": Student.objects.order_by("name"),
        "assigned_ids": set(subject.students.values_list("id", flat=True)),
    }
    return render(request, "students/subject_detail.html", context)


@login_required
def student_subjects(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    if request.method == "POST":
        student.subjects.set(Subject.objects.filter(id__in=request.POST.getlist("subjects")))
        messages.success(request, f"Subjects updated for {student.name}.")
        return redirect("students:student_detail", student_id=student.id)

    context = {
        "title": f"Subjects · {student.name}",
        "student": student,
        "all_subjects": Subject.objects.annotate(
            student_count=Count("students")
        ).order_by("name"),
        "assigned_ids": set(student.subjects.values_list("id", flat=True)),
    }
    return render(request, "students/student_subjects.html", context)


@login_required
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


@login_required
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


@login_required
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


@login_required
def student_delete(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    if request.method == "POST":
        student.delete()
        return redirect("students:student_list")

    return render(request, "students/student_delete.html", {"title": "Delete Student", "student": student})


@login_required
def student_detail(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    return render(request, "students/student_detail.html", {"student": student})


def _safe_next_url(request):
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return None


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        messages.success(request, f"Welcome back, {form.get_user().get_username()}!")
        return redirect(_safe_next_url(request) or "dashboard")

    return render(request, "students/login.html", {"form": form, "next": request.GET.get("next", "")})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your account has been created.")
        return redirect("dashboard")

    return render(request, "students/signup.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.success(request, "You have been signed out.")
    return redirect("login")
