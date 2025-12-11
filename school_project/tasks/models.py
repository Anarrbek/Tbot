from django.db import models
from django.contrib.auth.models import User


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # User.username = логин студента
    photo = models.ImageField(upload_to='student_photos/', null=True, blank=True)

    def __str__(self):
        return self.user.username


class Task(models.Model):
    STATUS_CHOICES = [
        ('create', 'Создано'),
        ('assigned', 'Назначено'),
        ('done', 'Выполнено'),
        ('failed', 'Не выполнено'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='create')

    student = models.ForeignKey(Student, null=True, blank=True, on_delete=models.SET_NULL)

    created_by = models.ForeignKey(User, on_delete=models.CASCADE)  # учитель

    def __str__(self):
        return self.title

