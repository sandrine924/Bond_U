import uuid
from django.conf import settings
from django.db import models


class Course(models.Model):
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=20, default="ring")   # maps to icon keys in the UI
    title = models.CharField(max_length=200)
    description = models.TextField()
    published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class Module(models.Model):
    course = models.ForeignKey(Course, related_name="modules", on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)
    title = models.CharField(max_length=200)
    body = models.TextField()

    class Meta:
        ordering = ["order"]
        unique_together = [("course", "order")]

    def __str__(self):
        return f"{self.course.title} – {self.order + 1}. {self.title}"


class Question(models.Model):
    course = models.ForeignKey(Course, related_name="questions", on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)
    text = models.CharField(max_length=500)

    class Meta:
        ordering = ["order"]
        unique_together = [("course", "order")]

    def __str__(self):
        return f"{self.course.title} – Q{self.order + 1}"


class Choice(models.Model):
    question = models.ForeignKey(Question, related_name="choices", on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)
    text = models.CharField(max_length=300)
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.text


class Enrollment(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="enrollments", on_delete=models.CASCADE
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("user", "course")]

    def __str__(self):
        return f"{self.user.username} → {self.course.slug}"


class ModuleProgress(models.Model):
    enrollment = models.ForeignKey(
        Enrollment, related_name="module_progress", on_delete=models.CASCADE
    )
    module = models.ForeignKey(Module, on_delete=models.CASCADE)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("enrollment", "module")]


class ExamAttempt(models.Model):
    enrollment = models.ForeignKey(
        Enrollment, related_name="attempts", on_delete=models.CASCADE
    )
    score = models.PositiveSmallIntegerField()   # 0–100
    passed = models.BooleanField()
    taken_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-taken_at"]


class Certificate(models.Model):
    enrollment = models.OneToOneField(
        Enrollment, related_name="certificate", on_delete=models.CASCADE
    )
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    issued_at = models.DateTimeField(auto_now_add=True)
    final_score = models.PositiveSmallIntegerField()

    def __str__(self):
        return f"Certificate {self.public_id}"