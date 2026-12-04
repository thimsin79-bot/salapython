from django.db import migrations

STUDENTS = [
    {"name": "Thim Sin", "gender": "Male", "class_name": "Class A", "subject": "Mathematics", "score": 92.5, "average": 91.2},
    {"name": "Chan Dara", "gender": "Male", "class_name": "Class A", "subject": "Physics", "score": 85.0, "average": 86.4},
    {"name": "ICT", "gender": "Female", "class_name": "Class B", "subject": "ICT", "score": 78.25, "average": 77.8},
    {"name": "Sok Dara", "gender": "Male", "class_name": "Class A", "subject": "Mathematics", "score": 88.0, "average": 88.9},
    {"name": "Chan Sreyneang", "gender": "Female", "class_name": "Class B", "subject": "Chemistry", "score": 95.0, "average": 94.6},
    {"name": "Kim Vuthy", "gender": "Male", "class_name": "Class C", "subject": "Physics", "score": 72.0, "average": 71.5},
    {"name": "Ly Sopheak", "gender": "Female", "class_name": "Class A", "subject": "Biology", "score": 81.0, "average": 82.3},
    {"name": "Meas Pisey", "gender": "Female", "class_name": "Class B", "subject": "English", "score": 90.0, "average": 90.4},
    {"name": "Nhem Chanthy", "gender": "Female", "class_name": "Class C", "subject": "History", "score": 67.5, "average": 66.9},
    {"name": "Prak Vanna", "gender": "Male", "class_name": "Class A", "subject": "Mathematics", "score": 99.0, "average": 98.7},
    {"name": "Roth Sithy", "gender": "Male", "class_name": "Class B", "subject": "ICT", "score": 84.25, "average": 83.6},
    {"name": "Sam Nang", "gender": "Male", "class_name": "Class C", "subject": "Physics", "score": 76.0, "average": 75.2},
    {"name": "Vong Sovan", "gender": "Female", "class_name": "Class B", "subject": "English", "score": 89.5, "average": 89.8},
]


def seed_students(apps, schema_editor):
    Student = apps.get_model("students", "Student")
    if Student.objects.exists():
        return
    Student.objects.bulk_create(Student(**row) for row in STUDENTS)


def unseed_students(apps, schema_editor):
    Student = apps.get_model("students", "Student")
    Student.objects.filter(name__in=[row["name"] for row in STUDENTS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_students, unseed_students),
    ]
