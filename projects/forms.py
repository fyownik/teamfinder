from django import forms
from .models import Project
from users.models import Skill

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ('title', 'description', 'github_repo', 'skills')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'status': forms.Select(choices=Project.STATUS_CHOICES),
            'skills': forms.CheckboxSelectMultiple(),
        }
