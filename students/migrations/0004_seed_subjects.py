from django.db import migrations


def seed_subjects(apps, schema_editor):
    Student = apps.get_model("students", "Student")
    Subject = apps.get_model("students", "Subject")

    names = (
        Student.objects.exclude(subject="")
        .values_list("subject", flat=True)
        .distinct()
    )

    lookup = {}
    for name in names:
        subject, _ = Subject.objects.get_or_create(name=name)
        lookup[name] = subject

    for student in Student.objects.exclude(subject=""):
        subject = lookup.get(student.subject)
        if subject is not None:
            student.subjects.add(subject)


def unseed_subjects(apps, schema_editor):
    Subject = apps.get_model("students", "Subject")
    Subject.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0003_subject_student_subjects"),
    ]

    operations = [
        migrations.RunPython(seed_subjects, unseed_subjects),
    ]
