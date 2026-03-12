from django.urls import path

from . import views

urlpatterns = [
    path('test/', views.test, name='test'), # HTML Test URL

    path('', views.index, name='index'),
    path('results/', views.results, name='results'),
    path('recipes/', views.all_recipes, name='recipes'),
    path('recipes/breakfast/', views.breakfast_recipes, name='breakfast_recipes'),
    path('recipes/lunch/', views.lunch_recipes, name='lunch_recipes'),
    path('recipes/dinner/', views.dinner_recipes, name='dinner_recipes'),
    path('recipes/health/', views.health_recipes, name='health_recipes'),
    path('recipes/diet/', views.diet_recipes, name='diet_recipes'),
    path('login/', views.login, name='login'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.logout, name='logout'),
 ]