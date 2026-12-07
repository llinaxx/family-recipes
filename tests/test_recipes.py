import pytest
from django.urls import reverse
from recipes.models import Recipe, Category, Author
from django.contrib.auth.models import User
from recipes.forms import RecipeForm

# ФИКСТУРЫ (подготовка данных для тестов)
@pytest.fixture
def test_user(db):
    return User.objects.create_user(username='testuser', password='testpassword123')

@pytest.fixture
def test_category(db):
    return Category.objects.create(name='Супы')

@pytest.fixture
def test_recipe(db, test_user, test_category):
    return Recipe.objects.create(
        title='Тестовый Борщ',
        category=test_category,
        user=test_user,
        cooking_time=60,
        ingredients='Свекла, капуста',
        instructions='Варить 1 час.',
        is_deleted=False
    )

# 1. ТЕСТИРОВАНИЕ МОДЕЛЕЙ
@pytest.mark.django_db
def test_recipe_creation(test_recipe):
    """Проверяем, что рецепт создается и его поля совпадают с ожидаемыми."""
    assert test_recipe.title == 'Тестовый Борщ'
    assert test_recipe.category.name == 'Супы'
    assert test_recipe.user.username == 'testuser'
    assert str(test_recipe) == 'Тестовый Борщ'

# 2. ТЕСТИРОВАНИЕ ФОРМ И ВАЛИДАЦИИ
@pytest.mark.django_db
def test_recipe_form_validation(test_category):
    """Проверяем, что форма не пропускает рецепт с временем готовки меньше 5 минут."""
    form_data = {
        'title': 'Очень быстрый рецепт',
        'category': test_category.id,
        'cooking_time': 3, # Меньше 5 - должна сработать ошибка
        'ingredients': 'Вода',
        'instructions': 'Просто добавить воду'
    }
    form = RecipeForm(data=form_data)
    assert form.is_valid() is False
    assert 'cooking_time' in form.errors

# 3. ТЕСТИРОВАНИЕ МАРШРУТОВ И ПРЕДСТАВЛЕНИЙ (ДОСТУП)
@pytest.mark.django_db
def test_menu_page_accessible(client):
    """Страница меню должна открываться всем (гостям)."""
    response = client.get(reverse('recipe_list'))
    assert response.status_code == 200
    assert 'Меню' in response.content.decode()

@pytest.mark.django_db
def test_recipe_detail_page(client, test_recipe):
    """Страница конкретного рецепта открывается по pk."""
    response = client.get(reverse('recipe_detail', args=[test_recipe.pk]))
    assert response.status_code == 200
    assert 'Тестовый Борщ' in response.content.decode()

# 4. ТЕСТИРОВАНИЕ ПРАВ ДОСТУПА (Требование ПР14 и ПР15)
@pytest.mark.django_db
def test_create_recipe_requires_login(client):
    """Неавторизованный пользователь не может зайти на страницу создания рецепта (редирект на логин)."""
    response = client.get(reverse('recipe_create'))
    assert response.status_code == 302 # 302 - это редирект
    assert '/login/' in response.url

@pytest.mark.django_db
def test_authorized_user_can_create_recipe(client, test_user):
    """Авторизованный пользователь может открыть страницу создания."""
    client.login(username='testuser', password='testpassword123')
    response = client.get(reverse('recipe_create'))
    assert response.status_code == 200
    assert 'Добавить рецепт' in response.content.decode()

# 5. ПРОВЕРКА БИЗНЕС-ЛОГИКИ (Корзина/Удаление)
@pytest.mark.django_db
def test_soft_delete_logic(test_recipe):
    """Проверяем, что метод мягкого удаления скрывает рецепт, но не удаляет его из БД."""
    test_recipe.is_deleted = True
    test_recipe.save()
    
    # Проверяем, что рецепт все еще есть в базе
    assert Recipe.objects.count() == 1
    # Но он помечен как удаленный
    assert Recipe.objects.first().is_deleted is True
    # И в общем списке (который фильтруется) его нет
    assert Recipe.objects.filter(is_deleted=False).count() == 0
