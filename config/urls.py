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
from django.urls import path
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
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
