import django_filters
from django.contrib.auth.models import User
from django.db.models import Q
from projects.models import Project, Favorite, Participation

class UserFilter(django_filters.FilterSet):
    filter_type = django_filters.ChoiceFilter(
        method='filter_by_type',
        choices=(
            ('favorite_authors', 'Авторы избранных проектов'),
            ('project_authors', 'Авторы проектов, в которых я участвую'),
            ('liked_my_projects', 'Пользователи, которым нравятся мои проекты'),
            ('my_project_participants', 'Участники моих проектов'),
        ),
        label='Фильтр'
    )

    def filter_by_type(self, queryset, name, value):
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        if value == 'favorite_authors':
            fav_projects = Favorite.objects.filter(user=user).values_list('project_id', flat=True)
            authors = Project.objects.filter(
                id__in=fav_projects
            ).values_list('author_id', flat=True)
            return queryset.filter(id__in=authors).distinct()
        elif value == 'project_authors':
            participations = Participation.objects.filter(
                user=user
            ).values_list('project_id', flat=True)
            authors = Project.objects.filter(
                id__in=participations
            ).values_list('author_id', flat=True)
            return queryset.filter(id__in=authors).distinct()
        elif value == 'liked_my_projects':
            my_projects = Project.objects.filter(author=user).values_list('id', flat=True)
            favorited_users = Favorite.objects.filter(
                project__in=my_projects
            ).values_list('user_id', flat=True)
            return queryset.filter(id__in=favorited_users).distinct()
        elif value == 'my_project_participants':
            my_projects = Project.objects.filter(author=user).values_list('id', flat=True)
            participants = Participation.objects.filter(
                project__in=my_projects
            ).values_list('user_id', flat=True)
            return queryset.filter(id__in=participants).distinct()
        return queryset

    class Meta:
        model = User
        fields = ['filter_type']
