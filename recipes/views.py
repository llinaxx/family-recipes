from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, TemplateView
from django.urls import reverse_lazy
from django.db.models import Count, Avg, Q
from django.core.paginator import Paginator
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .models import Recipe, Category
from .forms import RecipeForm
from .users_forms import CustomUserCreationForm, UserEditForm

# --- МИКСИН ---
# Создала свой миксин (примесь), чтобы не дублировать код с заголовками на каждой странице.
# Он просто берет атрибут title и пихает его в контекст шаблона.
class TitleMixin:
    title = None
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.title
        return context

# --- ОСНОВНЫЕ СТРАНИЦЫ ---

# Главная страница (статичная, поэтому TemplateView)
class WelcomeView(TitleMixin, TemplateView):
    template_name = 'recipes/welcome.html'
    title = 'Главная'

# Список рецептов (ListView идеально подходит для вывода списков)
class RecipeListView(TitleMixin, ListView):
    model = Recipe
    template_name = 'recipes/recipe_list.html'
    context_object_name = 'page_obj' # Называю page_obj, чтобы не переделывать старый шаблон
    paginate_by = 20 # Включаю пагинацию (по 20 штук на страницу)
    title = 'Меню'
    
    # Переопределяю get_queryset, чтобы показывать ТОЛЬКО неудаленные рецепты (is_deleted=False)
    # И сразу делаю select_related для категорий, чтобы не нагружать базу.
    def get_queryset(self):
        return Recipe.objects.select_related('category').filter(is_deleted=False).order_by('category_id', 'id')

# Страница одного рецепта (DetailView)
class RecipeDetailView(TitleMixin, DetailView):
    model = Recipe
    template_name = 'recipes/recipe_detail.html'
    context_object_name = 'recipe'
    
    def get_queryset(self):
        # Оптимизирую запрос, сразу подтягивая категорию и автора
        return Recipe.objects.select_related('category', 'author')
    
    # Заголовок страницы делаю динамическим (название самого рецепта)
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.object.title
        return context

# --- ДЕЙСТВИЯ С РЕЦЕПТАМИ (ТРЕБУЮТ ВХОДА) ---

# Создание рецепта. 
# LoginRequiredMixin не пустит сюда гостей (перекинет на страницу 'login').
class RecipeCreateView(LoginRequiredMixin, TitleMixin, CreateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe_form.html'
    success_url = reverse_lazy('recipe_list') # Куда редиректить после сохранения
    title = 'Добавить рецепт'
    login_url = 'login'
    
    # Переопределяю form_valid, чтобы автоматически привязать рецепт к текущему пользователю.
    # Об этом просили в методичке.
    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

# Редактирование рецепта (тоже только для авторизованных)
class RecipeUpdateView(LoginRequiredMixin, TitleMixin, UpdateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe_form.html'
    title = 'Редактировать рецепт'
    login_url = 'login'
    
    # После сохранения перекидываю не в список, а на страницу самого рецепта
    def get_success_url(self):
        return reverse_lazy('recipe_detail', kwargs={'pk': self.object.pk})

# --- ПОЛЬЗОВАТЕЛИ ---

# Регистрация пользователей (обычная функция, так как нужно логинить сразу после)
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST) # Использую свою форму, которую наследовала от UserCreationForm
        if form.is_valid():
            user = form.save()
            login(request, user) # Сразу логиню нового пользователя, чтобы не заставлять его вводить пароль еще раз
            return redirect('recipe_list')
    else:
        form = CustomUserCreationForm()
    return render(request, 'recipes/register.html', {'form': form, 'title': 'Регистрация'})

# Личный кабинет (только для тех, кто вошел)
@login_required
def profile(request):
    # Фильтрую рецепты только по текущему пользователю (request.user)
    user_recipes = Recipe.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'recipes/profile.html', {'recipes': user_recipes, 'title': 'Мой профиль'})

# Редактирование данных самого пользователя (логина и почты)
@login_required
def edit_profile(request):
    if request.method == 'POST':
        # Передаю instance=request.user, чтобы форма обновляла текущего пользователя, а не создавала нового
        form = UserEditForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = UserEditForm(instance=request.user)
    return render(request, 'recipes/edit_profile.html', {'form': form, 'title': 'Редактировать профиль'})

# --- ВСПОМОГАТЕЛЬНЫЕ СТРАНИЦЫ ---

# Поиск оставила функцией, так как там сложная логика с Q-объектами
def recipe_search(request):
    query = request.GET.get('q', '')
    recipes = Recipe.objects.select_related('category', 'author').filter(is_deleted=False)
    if query:
        # Ищу совпадения и в названии, и в ингредиентах через логическое ИЛИ (|)
        recipes = recipes.filter(Q(title__icontains=query) | Q(ingredients__icontains=query))
    paginator = Paginator(recipes, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'recipes/search.html', {'page_obj': page_obj, 'query': query, 'title': 'Поиск'})

def statistics(request):
    avg_time = Recipe.objects.filter(is_deleted=False).aggregate(Avg('cooking_time'))['cooking_time__avg']
    total_recipes = Recipe.objects.filter(is_deleted=False).count()
    # Аннотирую категории количеством рецептов в них
    categories = Category.objects.annotate(recipe_count=Count('recipes', filter=Q(recipes__is_deleted=False))).order_by('id')
    return render(request, 'recipes/stats.html', {'avg_time': avg_time, 'total_recipes': total_recipes, 'categories': categories, 'title': 'Статистика'})

# Мягкое удаление (просто ставим флаг is_deleted=True)
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == 'POST':
        recipe.is_deleted = True
        recipe.save()
        return redirect('recipe_list')
    return redirect('recipe_detail', pk=recipe.pk)

# Восстановление из корзины
def recipe_restore(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == 'POST':
        recipe.is_deleted = False
        recipe.save()
        return redirect('recipe_list')
    return redirect('recipe_detail', pk=recipe.pk)

class TrashListView(TitleMixin, ListView):
    model = Recipe
    template_name = 'recipes/trash.html'
    context_object_name = 'recipes'
    title = 'Корзина'
    
    # Показываю только скрытые рецепты
    def get_queryset(self):
        return Recipe.objects.filter(is_deleted=True).order_by('-created_at')
