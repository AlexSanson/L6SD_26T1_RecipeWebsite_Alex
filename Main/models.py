from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

class Recipe(models.Model):
    class Category(models.TextChoices):
        HEALTH = 'health', 'Health'
        DIET = 'diet', 'Diet'
        BREAKFAST = 'breakfast', 'Breakfast'
        LUNCH = 'lunch', 'Lunch'
        DINNER = 'dinner', 'Dinner'
        DESSERTS = 'desserts', 'Desserts'
        DRINKS = 'drinks', 'Drinks'
        KETO = 'keto', 'Keto'
        VEGETARIAN = 'vegetarian', 'Vegetarian'
        MOTHERS_DAY = 'mothers-day', "Mother's Day"
        NEW_YEAR = 'new-year', 'New Year'

    title = models.CharField(max_length=75)
    image_url = models.URLField(blank=True, null=True)
    description = models.TextField()
    ingredients = models.TextField()
    instructions = models.TextField()
    category = models.CharField(max_length=30, choices=Category.choices)
    author = models.ForeignKey('auth.User', on_delete=models.CASCADE, blank=True, null=True)
    uploaded = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
class Review(models.Model):
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]

    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.recipe.title} ({self.rating}/5)"
