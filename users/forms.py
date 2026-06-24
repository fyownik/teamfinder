import re
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import get_user_model
from .models import Skill

User = get_user_model()


class RegisterForm(UserCreationForm):
    username = forms.CharField(
        max_length=150,
        required=True,
        label="Имя пользователя (логин)",
        widget=forms.TextInput(attrs={'placeholder': 'username'})
    )
    email = forms.EmailField(
        required=False,
        label="Электронная почта",
        widget=forms.EmailInput(attrs={'placeholder': 'example@mail.com'})
    )
    full_name = forms.CharField(
        max_length=150, 
        required=False, 
        label="Имя и фамилия",
        widget=forms.TextInput(attrs={'placeholder': 'Иван Иванов'})
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'full_name')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['username']
        user.email = self.cleaned_data['email']
        user.full_name = self.cleaned_data['full_name']
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Имя пользователя",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Имя пользователя'
        })
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Пароль'
        })
    )


class ProfileEditForm(forms.ModelForm):
    full_name = forms.CharField(max_length=150, label="Имя и фамилия", required=False)
    email = forms.EmailField(label="Email", required=False) 
    skills = forms.ModelMultipleChoiceField(
        queryset=Skill.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple(),
        label="Навыки"
    )

    class Meta:
        model = User
        fields = ('avatar', 'phone', 'github_url', 'about')
        widgets = {
            'about': forms.Textarea(attrs={'rows': 4}),
            'phone': forms.TextInput(attrs={'placeholder': '+7 (999) 123-45-67'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not phone:
            return ''
        clean_digits = re.sub(r'[\s\-\(\)]', '', phone)
        strict_pattern = re.compile(r'^(\+7|7|8)?\d{10}$')
        if not strict_pattern.match(clean_digits):
            raise forms.ValidationError(
                "Введите корректный мобильный номер. Пример: +7 (999) 123-45-67"
            )
        return phone

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance:
            self.fields['full_name'].initial = self.instance.full_name
            self.fields['email'].initial = self.instance.email
            if hasattr(self.instance, 'profile'):
                self.fields['skills'].initial = self.instance.profile.skills.all()

    def save(self, commit=True):
        user = super().save(commit=False)
        user.full_name = self.cleaned_data['full_name']
        user.email = self.cleaned_data['email'] 
        if commit:
            user.save()
            if hasattr(user, 'profile'):
                user.profile.skills.set(self.cleaned_data['skills'])
                user.profile.save()
            self.save_m2m()
        return user
