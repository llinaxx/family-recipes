import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'family_recipes.settings')
django.setup()

from recipes.models import Category, Recipe

def restore():
    # Создаем категории в нужном порядке
    cat_soup, _ = Category.objects.get_or_create(name="Суп")
    cat_hot, _ = Category.objects.get_or_create(name="Горячее")
    cat_salad, _ = Category.objects.get_or_create(name="Салаты")
    cat_dessert, _ = Category.objects.get_or_create(name="Десерты")

    # Привязываем рецепты (исправлено)
    Recipe.objects.filter(title="Борщ").update(category=cat_soup)
    Recipe.objects.filter(title="Уха").update(category=cat_soup)
    Recipe.objects.filter(title="Плов").update(category=cat_hot)
    Recipe.objects.filter(title__icontains="Макароны").update(category=cat_hot)
    Recipe.objects.filter(title="Салат Оливье").update(category=cat_salad)
    Recipe.objects.filter(title="Салат Цезарь").update(category=cat_salad)
    Recipe.objects.filter(title="Шарлотка").update(category=cat_dessert)
    Recipe.objects.filter(title="Тирамису").update(category=cat_dessert)
    
    print(f"Всего рецептов в базе: {Recipe.objects.count()}")
    for cat in Category.objects.all():
        print(f"В категории '{cat.name}' рецептов: {cat.recipes.count()}")

if __name__ == '__main__':
    restore()
