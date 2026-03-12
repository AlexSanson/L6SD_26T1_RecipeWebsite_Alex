from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import SignUpForm, LoginForm
from .models import Recipe, Review

def test(request): # HTML Test view
    return render(request, 'Main/test.html', {'items': range(100)})

def index(request):
    recent_reviews = Review.objects.select_related('recipe', 'user').order_by('-created_at')[:5]
    return render(request, 'Main/index.html', {'recent_reviews': recent_reviews})


def results(request):
    query = request.GET.get('q', '').strip()
    recipes = Recipe.objects.none()

    if query:
        tokens = [token for token in query.split() if token]
        search_filter = Q()

        for token in tokens:
            search_filter |= (
                Q(title__icontains=token)
                | Q(description__icontains=token)
                | Q(ingredients__icontains=token)
                | Q(instructions__icontains=token)
                | Q(category__icontains=token)
            )

        if tokens:
            recipes = Recipe.objects.filter(search_filter).order_by('-uploaded').distinct()

    return render(request, 'Main/result.html', {'recipes': recipes, 'query': query})

def category_view(request, template, category):
    recipe_list = Recipe.objects.filter(category__iexact=category).order_by('-uploaded')
    paginator = Paginator(recipe_list, 15)
    page_number = request.GET.get('page')
    recipes = paginator.get_page(page_number)
    return render(request, template, {'recipes': recipes})

def all_recipes(request):
    recipe_list = Recipe.objects.all().order_by('-uploaded')
    paginator = Paginator(recipe_list, 15)
    page_number = request.GET.get('page')
    recipes = paginator.get_page(page_number)
    return render(request, 'Main/recipes.html', {'recipes': recipes})
def health_recipes(request):
    return category_view(request, 'Main/health.html', 'health')
def diet_recipes(request):
    return category_view(request, 'Main/diet.html', 'diet')
def breakfast_recipes(request):
    return category_view(request, 'Main/breakfast.html', 'breakfast')
def lunch_recipes(request):
    return category_view(request, 'Main/lunch.html', 'lunch')
def dinner_recipes(request):
    return category_view(request, 'Main/dinner.html', 'dinner')
def login(request):
    if request.user.is_authenticated:
        return redirect("index")

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            auth_login(request, form.get_user())
            return redirect("index")
    else:
        form = LoginForm()

    return render(request, "Main/login.html", {"form": form})

def signup(request):
    if request.user.is_authenticated:
        return redirect("index")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect("index")
    else:
        form = SignUpForm()

    return render(request, "Main/signup.html", {"form": form})

def logout(request):
    auth_logout(request)
    return redirect("index")

