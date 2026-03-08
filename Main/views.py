from django.shortcuts import render

def index(request):
    return render(request, 'Main/index.html')
def recipe_list(request):
    return render(request, 'Main/recipes.html')

