from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email является обязательным полем')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    username_validator = UnicodeUsernameValidator()
    username = models.CharField(
        max_length=150,
        unique=True,
        help_text='Обязательное поле. Не более 150 символов. Только буквы, цифры и знаки @/./+/-/_',
        validators=[username_validator],
        error_messages={
            'unique': "Пользователь с таким именем уже существует.",
        },
        verbose_name='Имя пользователя (логин)'
    )
    email = models.EmailField(
        unique=True,
        verbose_name='Адрес электронной почты'
    )
    full_name = models.CharField(
        max_length=150,
        blank=True,
        verbose_name='Имя и фамилия'
    )
    avatar = models.ImageField(
        blank=True,
        null=True,
        upload_to='avatars/',
        verbose_name='Аватарка пользователя'
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        default='',
        verbose_name='Номер телефона'
    )
    github_url = models.URLField(
        blank=True, 
        verbose_name='Ссылка на GitHub'
    )
    about = models.TextField(
        max_length=1000,
        blank=True,
        verbose_name='Описание профиля (О себе)'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активен'
    )
    is_staff = models.BooleanField(
        default=False,
        verbose_name='Доступ в админку'
    )
    date_joined = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата регистрации'
    )

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']

    objects = CustomUserManager()

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.username 


class Skill(models.Model):
    name = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Название навыка"
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Навык"
        verbose_name_plural = "Навыки"


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    skills = models.ManyToManyField(
        Skill,
        blank=True,
        related_name='profiles',
        verbose_name="Навыки"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Профиль: {self.user.email}"
