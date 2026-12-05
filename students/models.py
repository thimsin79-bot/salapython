from django.db import models


class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Student(models.Model):
    GENDER_CHOICES = [
        ("Male", "Male"),
        ("Female", "Female"),
    ]

    name = models.CharField(max_length=120)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default="Male")
    class_name = models.CharField(max_length=50, default="Class A")
    subject = models.CharField(max_length=100, blank=True, default="")
    score = models.FloatField(default=0)
    average = models.FloatField(default=0)
    photo = models.CharField(max_length=500, blank=True, default="")
    subjects = models.ManyToManyField(Subject, related_name="students", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name

    @property
    def mention(self):
        average = self.average or 0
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

    @property
    def rank(self):
        annotated = getattr(self, "db_rank", None)
        if annotated is not None:
            return annotated
        higher = Student.objects.filter(average__gt=self.average).count()
        return higher + 1
