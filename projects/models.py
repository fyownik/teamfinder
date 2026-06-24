from django.db import models
from django.contrib.auth import get_user_model
from users.models import Skill
from django.utils import timezone

User = get_user_model()

class Project(models.Model):
    STATUS_CHOICES = (
        ('open', 'Открытый'),
        ('closed', 'Закрытый'),
    )
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='authored_projects')
    title = models.CharField(max_length=200)
    description = models.TextField()
    github_repo = models.URLField(max_length=200, blank=True, default='')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    skills = models.ManyToManyField(
        Skill, related_name='projects', blank=True, verbose_name="Необходимые навыки"
    )

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']


class Participation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='participations')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='participants')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'project')

    def __str__(self):
        return f"{self.user} участвует в {self.project}"


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='favorited_by')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'project')

    def __str__(self):
        return f"{self.user} избранное: {self.project}"
