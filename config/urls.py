"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, reverse_lazy
from core import views
from django.contrib.auth import views as auth_views
urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.home, name='home'),
    path('goal/add/', views.goal_add, name='goal_add'),
    path('step/add/', views.step_add, name='step_add'),
    path('step/complete/', views.step_complete, name='step_complete'),
    path('goal/complete/', views.goal_complete, name='goal_complete'),
    path('goal/<int:goal_id>/edit/', views.goal_edit, name='goal_edit'),
    path('mypage/', views.mypage, name='mypage'),
    path('goal/<int:goal_id>/activate/', views.goal_activate, name='goal_activate'),
    path('goal/<int:goal_id>/delete/', views.goal_delete, name='goal_delete'),
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register_view, name='register'),
    path('mypage/settings/', views.mypage_settings, name='mypage_settings'),
    path('mypage/username/', views.change_username, name='change_username'),
    path('mypage/email/', views.change_email, name='change_email'),
    path('mypage/password/', views.change_password, name='change_password'),
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='core/password_reset.html',
        email_template_name='core/password_reset_email.html',
        subject_template_name='core/password_reset_subject.txt',
        success_url='/password-reset/?sent=1'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='core/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='core/password_reset_confirm.html',
        success_url=reverse_lazy('login')), name='password_reset_confirm'),    
    path('mypage/done/', views.mypage_done, name='mypage_done'),
    path('mypage/done/<int:goal_id>/', views.goal_done_detail, name='goal_done_detail'),
    path('portfolio/', views.portfolio, name='portfolio'),
]
