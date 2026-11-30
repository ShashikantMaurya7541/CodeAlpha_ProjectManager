from django.urls import path

from . import views

urlpatterns = [
    path('', views.project_list, name='project_list'),
    path('register/', views.register, name='register'),
    path('projects/new/', views.project_create, name='project_create'),
    path('projects/<int:pk>/', views.project_detail, name='project_detail'),
    path('projects/<int:pk>/members/add/', views.add_member, name='add_member'),
    path('projects/<int:pk>/tasks/new/', views.task_create, name='task_create'),
    path('tasks/<int:pk>/', views.task_detail, name='task_detail'),
    path('tasks/<int:pk>/edit/', views.task_edit, name='task_edit'),
    path('tasks/<int:pk>/status/', views.task_status, name='task_status'),
    path('tasks/<int:pk>/delete/', views.task_delete, name='task_delete'),
]
