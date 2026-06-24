from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View, TemplateView
from django.contrib import messages
from django.http import JsonResponse, HttpResponseRedirect
from .models import Project, Participation, Favorite
from .forms import ProjectForm
from django.contrib.auth import get_user_model

User = get_user_model()


class ProjectListView(ListView):
    model = Project
    template_name = 'projects/project_list.html'
    context_object_name = 'projects'
    paginate_by = 10

    def get_queryset(self):
        return Project.objects.filter(status='open').order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            user_favorites = Favorite.objects.filter(
                user=self.request.user
            ).values_list('project_id', flat=True)
            context['user_favorite_ids'] = list(user_favorites)
        else:
            context['user_favorite_ids'] = []
        return context


class ProjectDetailView(DetailView):
    model = Project
    template_name = 'projects/project_detail.html'
    context_object_name = 'project'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        project = self.get_object()
        participants = Participation.objects.filter(project=project).select_related('user')
        context['participants'] = participants
        context['participants_ids'] = participants.values_list('user_id', flat=True)
        context['is_favorite'] = False
        if self.request.user.is_authenticated:
            context['is_favorite'] = Favorite.objects.filter(
                user=self.request.user, project=project
            ).exists()
        return context


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_create.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Проект создан!")
        return response

    def get_success_url(self):
        return reverse('projects:detail', kwargs={'pk': self.object.pk})


class ProjectUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_update.html'

    def test_func(self):
        project = self.get_object()
        return self.request.user == project.author

    def get_success_url(self):
        messages.success(self.request, "Проект обновлён!")
        return reverse('projects:detail', kwargs={'pk': self.object.pk})


class ProjectDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Project
    success_url = reverse_lazy('projects:list')

    def test_func(self):
        project = self.get_object()
        return self.request.user == project.author

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Проект удалён.")
        return super().delete(request, *args, **kwargs)


class ProjectCloseView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        project = get_object_or_404(Project, pk=self.kwargs.get('pk'))
        return self.request.user == project.author

    def post(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        project.status = 'closed'
        project.save()
        messages.success(request, "Проект завершён.")
        return redirect('projects:detail', pk=pk)


class JoinProjectView(LoginRequiredMixin, View):
    def post(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        if project.status == 'closed':
            messages.error(request, "Проект закрыт для участников.")
            return redirect('projects:detail', pk=pk)
        participation, created = (
            Participation.objects.get_or_create(user=request.user, project=project)
        )
        if created:
            messages.success(request, "Вы присоединились к проекту!")
        else:
            messages.info(request, "Вы уже участвуете в этом проекте.")
        return redirect('projects:detail', pk=pk)


class LeaveProjectView(LoginRequiredMixin, View):
    def post(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        participation = Participation.objects.filter(user=request.user, project=project)
        if participation.exists():
            participation.delete()
            messages.success(request, "Вы покинули проект.")
        else:
            messages.error(request, "Вы не участвуете в этом проекте.")
        return redirect('projects:detail', pk=pk)


class ToggleFavoriteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        favorite_qs = Favorite.objects.filter(user=request.user, project=project)
        if favorite_qs.exists():
            favorite_qs.delete()
            liked = False
        else:
            Favorite.objects.create(user=request.user, project=project)
            liked = True
        return JsonResponse({'liked': liked})


class FavoriteListView(LoginRequiredMixin, ListView):
    model = Favorite
    template_name = 'projects/favorites.html'
    context_object_name = 'favorites'
    paginate_by = 10

    def get_queryset(self):
        return Favorite.objects.filter(
            user=self.request.user
        ).select_related('project').order_by('-added_at')
