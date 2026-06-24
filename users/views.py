from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.views.generic import CreateView, DetailView, UpdateView, ListView, View
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from .models import Profile, Skill
from django.contrib.auth import get_user_model
from .forms import RegisterForm, LoginForm, ProfileEditForm
from projects.models import Project, Favorite, Participation
from django_filters.views import FilterView
from .filters import UserFilter

User = get_user_model()


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Регистрация успешна! Теперь войдите.")
        return response


class CustomLoginView(LoginView):
    form_class = LoginForm
    template_name = 'users/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy('projects:list')


class ProfileDetailView(DetailView):
    model = Profile
    template_name = 'users/profile_detail.html'
    context_object_name = 'profile'

    def get_object(self, queryset=None):
        username = self.kwargs.get('username')
        user = get_object_or_404(User, username=username)
        profile, created = Profile.objects.get_or_create(user=user)
        return profile


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile = self.get_object()
        context['user_obj'] = profile.user
        context['authored_projects'] = Project.objects.filter(author=profile.user)
        return context


class ProfileEditView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileEditForm
    template_name = 'users/profile_edit.html'

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse_lazy('users:profile_detail', kwargs={'username': self.request.user.username})

class UserListView(FilterView):
    model = User
    template_name = 'users/user_list.html'
    context_object_name = 'users'
    paginate_by = 12
    filterset_class = UserFilter

    def get_queryset(self):
        return User.objects.filter(
            is_active=True
        ).select_related('profile').order_by('-date_joined')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter'] = self.filterset
        return context

class PasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'users/password_change.html'

    def get_success_url(self):
        messages.success(self.request, "Пароль успешно изменён.")
        return reverse('users:profile_detail', kwargs={'username': self.request.user.username})
