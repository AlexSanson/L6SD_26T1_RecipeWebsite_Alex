from django.urls import path

from . import views

urlpatterns = [
     path('test/', views.test, name='test'), # HTML Test URL

     path('', views.index, name='index'),
     path('results/', views.results, name='results'),
     path('recipes/daily/', views.daily_recipes, name='daily_recipes'),
     path('recipes/daily/breakfast/', views.daily_breakfast, name='daily_breakfast'),
     path('recipes/daily/lunch/', views.daily_lunch, name='daily_lunch'),
     path('recipes/daily/dinner/', views.daily_dinner, name='daily_dinner'),
     path('recipes/daily/desserts/', views.daily_desserts, name='daily_desserts'),
     path('recipes/daily/drinks/', views.daily_drinks, name='daily_drinks'),
     path('recipes/', views.all_recipes, name='recipes'),
     path('recipes/<int:recipe_id>/', views.recipe_detail, name='recipe_detail'),
     path('recipes/breakfast/', views.breakfast_recipes, name='breakfast_recipes'),
     path('recipes/lunch/', views.lunch_recipes, name='lunch_recipes'),
     path('recipes/dinner/', views.dinner_recipes, name='dinner_recipes'),
     path('recipes/desserts/', views.desserts_recipes, name='desserts_recipes'),
     path('recipes/drinks/', views.drinks_recipes, name='drinks_recipes'),
     path('recipes/health/', views.health_recipes, name='health_recipes'),
     path('recipes/diet/', views.diet_recipes, name='diet_recipes'),
     path('recipes/keto/', views.keto_recipes, name='keto_recipes'),
     path('recipes/vegetarian/', views.vegetarian_recipes, name='vegetarian_recipes'),
     path('recipes/mothers-day/', views.mothers_day_recipes, name='mothers_day_recipes'),
     path('recipes/new-year/', views.new_year_recipes, name='new_year_recipes'),
     path('login/', views.login, name='login'),
     path('signup/', views.signup, name='signup'),
     path('logout/', views.logout, name='logout'),
     path('password-reset/', views.password_reset, name='password_reset'),
     path('password-reset/<int:uidb36>/<str:token>/', views.password_reset, name='password_reset_token'),
     path('recipes/create/', views.create_recipe, name='create_recipe'),
     path('recipes/<int:recipe_id>/edit/', views.edit_recipe, name='edit_recipe'),
     path('recipes/<int:recipe_id>/delete/', views.delete_recipe, name='delete_recipe'),
     path('my-recipes/', views.my_recipes, name='my_recipes'),
     path('reviews/<int:review_id>/edit/', views.edit_review, name='edit_review'),
     path('reviews/<int:review_id>/delete/', views.delete_review, name='delete_review'),
 ]