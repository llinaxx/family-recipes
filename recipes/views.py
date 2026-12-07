from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Count, Avg, Q
from .models import Recipe, Category
from .forms import RecipeForm

def welcome_view(request):
    return render(request, 'recipes/welcome.html')

def recipe_list(request):
    # Показываем ТОЛЬКО неудаленные рецепты
    recipes = Recipe.objects.select_related('category').filter(is_deleted=False).order_by('category_id', 'id')
    paginator = Paginator(recipes, 20) 
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'recipes/recipe_list.html', {'page_obj': page_obj})

def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe.objects.select_related('category', 'author'), pk=pk)
    return render(request, 'recipes/recipe_detail.html', {'recipe': recipe})

def recipe_search(request):
    query = request.GET.get('q', '')
    recipes = Recipe.objects.select_related('category', 'author').filter(is_deleted=False)
    if query:
        recipes = recipes.filter(Q(title__icontains=query) | Q(ingredients__icontains=query))
    paginator = Paginator(recipes, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'recipes/search.html', {'page_obj': page_obj, 'query': query})

def statistics(request):
    avg_time = Recipe.objects.filter(is_deleted=False).aggregate(Avg('cooking_time'))['cooking_time__avg']
    total_recipes = Recipe.objects.filter(is_deleted=False).count()
    categories = Category.objects.annotate(recipe_count=Count('recipes', filter=Q(recipes__is_deleted=False))).order_by('id')
    return render(request, 'recipes/stats.html', {'avg_time': avg_time, 'total_recipes': total_recipes, 'categories': categories})

def recipe_create(request):
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('recipe_list')
    else:
        form = RecipeForm()
    return render(request, 'recipes/recipe_form.html', {'form': form, 'title': 'Добавить рецепт'})

def recipe_edit(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            form.save()
            return redirect('recipe_detail', pk=recipe.pk)
    else:
        form = RecipeForm(instance=recipe)
    return render(request, 'recipes/recipe_form.html', {'form': form, 'title': 'Редактировать рецепт'})

# МЯГКОЕ УДАЛЕНИЕ (прячем рецепт)
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == 'POST':
        recipe.is_deleted = True # Не удаляем, а просто ставим галочку
        recipe.save()
        return redirect('recipe_list')
    return redirect('recipe_detail', pk=recipe.pk)

# ВОССТАНОВЛЕНИЕ РЕЦЕПТА
def recipe_restore(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == 'POST':
        recipe.is_deleted = False
        recipe.save()
        return redirect('recipe_list')
    return redirect('recipe_detail', pk=recipe.pk)

# СТРАНИЦА "КОРЗИНА"
def trash_list(request):
    # Показываем только те, у которых is_deleted=True
    deleted_recipes = Recipe.objects.filter(is_deleted=True).order_by('-created_at')
    return render(request, 'recipes/trash.html', {'recipes': deleted_recipes})
