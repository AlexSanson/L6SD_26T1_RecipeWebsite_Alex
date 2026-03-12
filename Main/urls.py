from django.urls import path

from . import views

urlpatterns = [
    path('test/', views.test, name='test'), # HTML Test URL

    path('', views.index, name='index'),
    path('results/', views.results, name='results'),
    path('daily/', views.daily_recipes, name='daily_recipes'),
    path('daily/breakfast/', views.breakfast_recipes, name='breakfast_recipes'),
    path('daily/lunch/', views.lunch_recipes, name='lunch_recipes'),
    path('daily/dinner/', views.dinner_recipes, name='dinner_recipes'),
    path('health/', views.health_recipes, name='health_recipes'),
    path('diet/', views.diet_recipes, name='diet_recipes'),
    path('login/', views.login, name='login'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.logout, name='logout'),
 ]