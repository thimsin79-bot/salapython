
from django.urls import path

from . import views

app_name = "students"

urlpatterns = [
    path("", views.student_list, name="student_list"),
    path("add/", views.student_add, name="student_add"),
    path("subjects/", views.subject_list, name="subject_list"),
    path("subjects/<int:subject_id>/", views.subject_detail, name="subject_detail"),
    path("<int:student_id>/subjects/", views.student_subjects, name="student_subjects"),
    path("<int:student_id>/", views.student_detail, name="student_detail"),
    path("<int:student_id>/edit/", views.student_edit, name="student_edit"),
    path("<int:student_id>/delete/", views.student_delete, name="student_delete"),
]
