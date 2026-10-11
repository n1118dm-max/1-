from django.db import models

# Create your models here.

class Goal(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    is_active = models.BooleanField(default=False)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    memo = models.TextField(blank=True, default='')

class Step(models.Model):
    goal = models.ForeignKey(Goal, on_delete=models.CASCADE)
    content = models.CharField(max_length=200)
    difficulty = models.IntegerField(default=1)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)


