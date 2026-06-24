from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import (
    RegisterView, CustomLoginView, ProfileDetailView, ProfileEditView,
    UserListView, PasswordChangeView
)

app_name = 'users'

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/edit/', ProfileEditView.as_view(), name='profile_edit'),
    path('profile/<str:username>/', ProfileDetailView.as_view(), name='profile_detail'),
    path('users/', UserListView.as_view(), name='user_list'),
    path('password-change/', PasswordChangeView.as_view(), name='password_change'),
]
