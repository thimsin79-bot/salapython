from django.contrib import admin

from .models import Student, Subject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "created_at")
    search_fields = ("name", "code")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("name", "gender", "class_name", "subject", "score", "average")
    list_filter = ("gender", "class_name")
    search_fields = ("name", "class_name", "subject")
    filter_horizontal = ("subjects",)
