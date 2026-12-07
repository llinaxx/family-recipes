import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'family_recipes.settings')
django.setup()

from recipes.models import Category, Recipe

def fix():
    # Удаляем старые категории
    Category.objects.all().delete()
    
    # Создаем новые в СТРОГОМ порядке
    cat_soup = Category.objects.create(name="Суп")
    cat_hot = Category.objects.create(name="Горячее")
    cat_salad = Category.objects.create(name="Салаты") # Теперь салаты идут третьими
    cat_dessert = Category.objects.create(name="Десерты") # Десерты последними

    # Привязываем рецепты к новым категориям (по названиям)
    Recipe.objects.filter(title__in=["Борщ", "Уха"]).update(category=cat_soup)
    Recipe.objects.filter(title__in=["Плов", "Макароны по-флотски"]).update(category=cat_hot)
    Recipe.objects.filter(title__in=["Салат Оливье", "Салат Цезарь"]).update(category=cat_salad)
    Recipe.objects.filter(title__in=["Шарлотка", "Тирамису"]).update(category=cat_dessert)
    
    print("Категории перестроены: Суп -> Горячее -> Салаты -> Десерты")

if __name__ == '__main__':
    fix()
