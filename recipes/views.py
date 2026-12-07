from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, TemplateView
from django.urls import reverse_lazy
from django.db.models import Count, Avg, Q
from .models import Recipe, Category
from .forms import RecipeForm

# 1. МИКСИН (Примесь для заголовков)
class TitleMixin:
    title = None
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.title
        return context

# 2. Главная страница (TemplateView)
class WelcomeView(TitleMixin, TemplateView):
    template_name = 'recipes/welcome.html'
    title = 'Главная'

# 3. Список рецептов (ListView)
class RecipeListView(TitleMixin, ListView):
    model = Recipe
    template_name = 'recipes/recipe_list.html'
    context_object_name = 'page_obj' # Оставляем для совместимости с шаблоном
    paginate_by = 20 # Пагинация (по 20 штук)
    title = 'Меню'

    def get_queryset(self):
        # Берем только неудаленные рецепты и оптимизируем запрос
        return Recipe.objects.select_related('category').filter(is_deleted=False).order_by('category_id', 'id')

# 4. Детальная страница рецепта (DetailView)
class RecipeDetailView(TitleMixin, DetailView):
    model = Recipe
    template_name = 'recipes/recipe_detail.html'
    context_object_name = 'recipe'

    def get_queryset(self):
        return Recipe.objects.select_related('category', 'author')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.object.title
        return context

# 5. Создание рецепта (CreateView)
class RecipeCreateView(TitleMixin, CreateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe_form.html'
    success_url = reverse_lazy('recipe_list')
    title = 'Добавить рецепт'

# 6. Редактирование рецепта (UpdateView)
class RecipeUpdateView(TitleMixin, UpdateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe_form.html'
    title = 'Редактировать рецепт'

    def get_success_url(self):
        return reverse_lazy('recipe_detail', kwargs={'pk': self.object.pk})

# 7. Поиск (Оставляем функцией, так как там сложная логика Q-объектов)
def recipe_search(request):
    query = request.GET.get('q', '')
    recipes = Recipe.objects.select_related('category', 'author').filter(is_deleted=False)
    if query:
        recipes = recipes.filter(Q(title__icontains=query) | Q(ingredients__icontains=query))
    paginator = Paginator(recipes, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'recipes/search.html', {'page_obj': page_obj, 'query': query, 'title': 'Поиск'})

# 8. Статистика (Оставляем функцией)
def statistics(request):
    avg_time = Recipe.objects.filter(is_deleted=False).aggregate(Avg('cooking_time'))['cooking_time__avg']
    total_recipes = Recipe.objects.filter(is_deleted=False).count()
    categories = Category.objects.annotate(recipe_count=Count('recipes', filter=Q(recipes__is_deleted=False))).order_by('id')
    return render(request, 'recipes/stats.html', {'avg_time': avg_time, 'total_recipes': total_recipes, 'categories': categories, 'title': 'Статистика'})

# 9. Удаление (оставляем функцией, так как там POST-запрос)
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == 'POST':
        recipe.is_deleted = True
        recipe.save()
        return redirect('recipe_list')
    return redirect('recipe_detail', pk=recipe.pk)

# 10. Восстановление (оставляем функцией)
def recipe_restore(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == 'POST':
        recipe.is_deleted = False
        recipe.save()
        return redirect('recipe_list')
    return redirect('recipe_detail', pk=recipe.pk)

# 11. Корзина (ListView)
class TrashListView(TitleMixin, ListView):
    model = Recipe
    template_name = 'recipes/trash.html'
    context_object_name = 'recipes'
    title = 'Корзина'

    def get_queryset(self):
        return Recipe.objects.filter(is_deleted=True).order_by('-created_at')
