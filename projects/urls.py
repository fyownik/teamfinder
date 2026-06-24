from django.urls import path
from .views import (
    ProjectListView, ProjectDetailView, ProjectCreateView, ProjectUpdateView,
    ProjectDeleteView, ProjectCloseView, JoinProjectView, LeaveProjectView,
    ToggleFavoriteView, FavoriteListView
)

app_name = 'projects'

urlpatterns = [
    path('', ProjectListView.as_view(), name='list'),
    path('project/<int:pk>/', ProjectDetailView.as_view(), name='detail'),
    path('project/create/', ProjectCreateView.as_view(), name='create'),
    path('project/<int:pk>/edit/', ProjectUpdateView.as_view(), name='update'),
    path('project/<int:pk>/delete/', ProjectDeleteView.as_view(), name='delete'),
    path('project/<int:pk>/close/', ProjectCloseView.as_view(), name='close'),
    path('project/<int:pk>/join/', JoinProjectView.as_view(), name='join'),
    path('project/<int:pk>/leave/', LeaveProjectView.as_view(), name='leave'),
    path('project/<int:pk>/favorite/', ToggleFavoriteView.as_view(), name='favorite_toggle'),
    path('favorites/', FavoriteListView.as_view(), name='favorites'),
]
