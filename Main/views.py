from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CustomUserCreationForm, EmailAuthenticationForm

def index(request):
    return render(request, 'Main/index.html')
def daily_recipes(request):
    return render(request, 'Main/daily.html')
def health_recipes(request):
    return render(request, 'Main/health.html')
def diet_recipes(request):
    return render(request, 'Main/diet.html')
def login(request):
    if request.user.is_authenticated:
        return redirect("index")

    if request.method == "POST":
        form = EmailAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            auth_login(request, form.get_user())
            return redirect("index")
    else:
        form = EmailAuthenticationForm()

    return render(request, "Main/login.html", {"form": form})

def signup(request):
    if request.user.is_authenticated:
        return redirect("index")

    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect("index")
    else:
        form = CustomUserCreationForm()

    return render(request, "Main/signup.html", {"form": form})

def logout(request):
    auth_logout(request)
    return redirect("index")

