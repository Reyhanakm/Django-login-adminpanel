from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),  
    path('', views.user_login, name='login'),
    path('login/', views.user_login, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),  
    path('check-auth/', views.check_auth, name='check-auth'),
    path("admin-login/", views.admin_login_view, name="admin_login"),
    path("admin/", views.admin_login_view, name="admin_login"),
    path('admin-panel/', views.user_list, name='user_list'),
    path('admin-panel/add/', views.user_add, name='user_add'),
    path('admin-panel/<int:user_id>/edit/', views.user_edit, name='user_edit'),
    path('admin-panel/<int:user_id>/delete/', views.user_delete, name='user_delete'),
]

