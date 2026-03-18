import random


from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Avg
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.models import User

from .forms import SignUpForm, LoginForm, ReviewForm, RecipeForm, PasswordResetEmailForm
from .models import Recipe, Review

def recipe_detail(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    reviews = recipe.reviews.select_related('user').order_by('-created_at')
    avg_rating = reviews.aggregate(avg=Avg('rating'))['avg']
    review_form = None
    review_submitted = False
    user_review = None

    if request.user.is_authenticated:
        # Check if user already has a review for this recipe
        user_review = recipe.reviews.filter(user=request.user).first()
        
        if request.method == "POST":
            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                if user_review:
                    # Update existing review
                    user_review.rating = review_form.cleaned_data['rating']
                    user_review.comment = review_form.cleaned_data['comment']
                    user_review.save()
                else:
                    # Create new review
                    review = review_form.save(commit=False)
                    review.recipe = recipe
                    review.user = request.user
                    review.save()
                review_submitted = True
                # Refresh user_review after save
                user_review = recipe.reviews.filter(user=request.user).first()
        else:
            if user_review:
                # Pre-fill form with existing review
                review_form = ReviewForm(initial={'rating': user_review.rating, 'comment': user_review.comment})
            else:
                review_form = ReviewForm()

    return render(request, 'Main/recipe_detail.html', {
        'recipe': recipe,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'review_form': review_form,
        'review_submitted': review_submitted,
        'user_review': user_review,
    })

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


def _daily_for_category(category_slug):
    recipe_ids = list(Recipe.objects.filter(category__iexact=category_slug).order_by('id').values_list('id', flat=True))
    sample_size = min(3, len(recipe_ids))
    if sample_size == 0:
        return []
    selected_ids = random.Random(f"{timezone.localdate().isoformat()}-{category_slug}").sample(recipe_ids, sample_size)
    recipe_map = Recipe.objects.in_bulk(selected_ids)
    return [recipe_map[rid] for rid in selected_ids if rid in recipe_map]


def daily_recipes(request):
    recipe_ids = list(Recipe.objects.order_by('id').values_list('id', flat=True))
    sample_size = min(3, len(recipe_ids))

    if sample_size == 0:
        recipes = []
    else:
        selected_ids = random.Random(timezone.localdate().isoformat()).sample(recipe_ids, sample_size)
        recipe_map = Recipe.objects.in_bulk(selected_ids)
        recipes = [recipe_map[recipe_id] for recipe_id in selected_ids if recipe_id in recipe_map]

    return render(request, 'Main/daily.html', {'recipes': recipes, 'daily_date': timezone.localdate(), 'page_title': 'Daily Recipes'})


def daily_breakfast(request):
    return render(request, 'Main/daily.html', {'recipes': _daily_for_category('breakfast'), 'daily_date': timezone.localdate(), 'page_title': 'Daily Breakfast Recipes'})


def daily_lunch(request):
    return render(request, 'Main/daily.html', {'recipes': _daily_for_category('lunch'), 'daily_date': timezone.localdate(), 'page_title': 'Daily Lunch Recipes'})


def daily_dinner(request):
    return render(request, 'Main/daily.html', {'recipes': _daily_for_category('dinner'), 'daily_date': timezone.localdate(), 'page_title': 'Daily Dinner Recipes'})


def daily_desserts(request):
    return render(request, 'Main/daily.html', {'recipes': _daily_for_category('desserts'), 'daily_date': timezone.localdate(), 'page_title': 'Daily Desserts Recipes'})


def daily_drinks(request):
    return render(request, 'Main/daily.html', {'recipes': _daily_for_category('drinks'), 'daily_date': timezone.localdate(), 'page_title': 'Daily Drinks Recipes'})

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


def desserts_recipes(request):
    return category_view(request, 'Main/desserts.html', 'desserts')


def drinks_recipes(request):
    return category_view(request, 'Main/drinks.html', 'drinks')


def keto_recipes(request):
    return category_view(request, 'Main/keto.html', 'keto')


def vegetarian_recipes(request):
    return category_view(request, 'Main/vegetarian.html', 'vegetarian')


def mothers_day_recipes(request):
    return category_view(request, 'Main/mothers_day.html', 'mothers-day')


def new_year_recipes(request):
    return category_view(request, 'Main/new_year.html', 'new-year')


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


@login_required
def create_recipe(request):
    if request.method == 'POST':
        form = RecipeForm(request.POST)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.author = request.user
            recipe.save()
            return redirect('recipe_detail', recipe_id=recipe.id)
    else:
        form = RecipeForm()
    return render(request, 'Main/create_recipe.html', {'form': form})


@login_required
def edit_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    # Allow editing if user is the author or if user is admin and recipe has no author
    if recipe.author != request.user and not (request.user.is_staff and recipe.author is None):
        return redirect('recipe_detail', recipe_id=recipe.id)
    
    if request.method == 'POST':
        form = RecipeForm(request.POST, instance=recipe)
        if form.is_valid():
            form.save()
            return redirect('recipe_detail', recipe_id=recipe.id)
    else:
        form = RecipeForm(instance=recipe)
    return render(request, 'Main/edit_recipe.html', {'form': form, 'recipe': recipe})


@login_required
def delete_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    # Allow deletion if user is the author or if user is admin and recipe has no author
    if recipe.author != request.user and not (request.user.is_staff and recipe.author is None):
        return redirect('recipe_detail', recipe_id=recipe.id)
    
    if request.method == 'POST':
        recipe.delete()
        return redirect('index')
    return render(request, 'Main/delete_recipe.html', {'recipe': recipe})


@login_required
def my_recipes(request):
    recipes = Recipe.objects.filter(author=request.user).order_by('-uploaded')
    return render(request, 'Main/my_recipes.html', {'recipes': recipes})


@login_required
def edit_review(request, review_id):
    review = get_object_or_404(Review, id=review_id)
    # Only the review owner can edit
    if review.user != request.user:
        return redirect('recipe_detail', recipe_id=review.recipe.id)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            return redirect('recipe_detail', recipe_id=review.recipe.id)
    else:
        form = ReviewForm(instance=review)
    
    return render(request, 'Main/edit_review.html', {
        'form': form,
        'review': review,
        'recipe': review.recipe,
    })


@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id)
    # Only the review owner or admins can delete
    if review.user != request.user and not request.user.is_staff:
        return redirect('recipe_detail', recipe_id=review.recipe.id)
    
    recipe_id = review.recipe.id
    if request.method == 'POST':
        review.delete()
        return redirect('recipe_detail', recipe_id=recipe_id)
    
    return render(request, 'Main/delete_review.html', {
        'review': review,
        'recipe': review.recipe,
    })


def password_reset(request, uidb36=None, token=None):
    """Unified password reset page - handles both email submission and password reset."""
    if request.user.is_authenticated:
        return redirect('index')
    
    context = {'step': 'email'}  # Step 1: email entry
    
    # Step 2: Reset password with token
    if uidb36 and token:
        try:
            user = User.objects.get(pk=uidb36)
        except User.DoesNotExist:
            return render(request, 'Main/password_reset.html', {'error': 'Invalid reset link'})
        
        if not default_token_generator.check_token(user, token):
            return render(request, 'Main/password_reset.html', {'error': 'This reset link has expired'})
        
        context['step'] = 'reset'
        context['uidb36'] = uidb36
        context['token'] = token
        
        if request.method == 'POST':
            from django.contrib.auth.forms import SetPasswordForm
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                context['step'] = 'complete'
                context['form'] = None
            else:
                context['form'] = form
        else:
            from django.contrib.auth.forms import SetPasswordForm
            context['form'] = SetPasswordForm(user)
    
    # Step 1: Email submission
    elif request.method == 'POST':
        form = PasswordResetEmailForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email'].strip().lower()
            user = User.objects.get(email__iexact=email)
            token = default_token_generator.make_token(user)
            # Redirect to password reset with token
            return redirect('password_reset_token', uidb36=user.pk, token=token)
        context['form'] = form
    else:
        context['form'] = PasswordResetEmailForm()
    
    return render(request, 'Main/password_reset.html', context)

