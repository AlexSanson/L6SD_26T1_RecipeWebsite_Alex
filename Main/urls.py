from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('daily/', views.daily_recipes, name='daily_recipes'),
    path('health/', views.health_recipes, name='health_recipes'),
    path('diet/', views.diet_recipes, name='diet_recipes'),
    path('login/', views.login, name='login'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.logout, name='logout'),
 ]