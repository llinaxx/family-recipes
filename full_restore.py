import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'family_recipes.settings')
django.setup()

from recipes.models import Category, Recipe, Author

def full_restore():
    # 1. Создаем категории
    cat_soup, _ = Category.objects.get_or_create(name="Суп")
    cat_hot, _ = Category.objects.get_or_create(name="Горячее")
    cat_salad, _ = Category.objects.get_or_create(name="Салаты")
    cat_dessert, _ = Category.objects.get_or_create(name="Десерты")

    # 2. Получаем авторов (или создаем)
    grandma, _ = Author.objects.get_or_create(role="Бабушка")
    grandpa, _ = Author.objects.get_or_create(role="Дедушка")
    mom, _ = Author.objects.get_or_create(role="Мама")
    dad, _ = Author.objects.get_or_create(role="Папа")
    aunt, _ = Author.objects.get_or_create(role="Тетя")
    uncle, _ = Author.objects.get_or_create(role="Дядя")
    daughter, _ = Author.objects.get_or_create(role="Дочь")

    # 3. Жестко создаем рецепты (если они были удалены - они появятся снова)
    recipes_data = [
        {"title": "Борщ", "category": cat_soup, "author": grandma, "cooking_time": 120, "ingredients": "Свекла, мясо, капуста", "instructions": "Сварить бульон."},
        {"title": "Уха", "category": cat_soup, "author": grandpa, "cooking_time": 60, "ingredients": "Рыба, картофель", "instructions": "Сварить рыбный бульон."},
        {"title": "Плов", "category": cat_hot, "author": mom, "cooking_time": 80, "ingredients": "Рис, мясо, морковь", "instructions": "Обжарить мясо, добавить рис."},
        {"title": "Макароны по-флотски", "category": cat_hot, "author": dad, "cooking_time": 35, "ingredients": "Макароны, фарш", "instructions": "Обжарить фарш."},
        {"title": "Салат Оливье", "category": cat_salad, "author": None, "cooking_time": 40, "ingredients": "Колбаса, горошек", "instructions": "Нарезать и смешать."},
        {"title": "Салат Цезарь", "category": cat_salad, "author": uncle, "cooking_time": 25, "ingredients": "Курица, салат", "instructions": "Смешать и заправить."},
        {"title": "Шарлотка", "category": cat_dessert, "author": aunt, "cooking_time": 45, "ingredients": "Яблоки, мука, яйца", "instructions": "Выпекать 40 минут."},
        {"title": "Тирамису", "category": cat_dessert, "author": daughter, "cooking_time": 40, "ingredients": "Маскарпоне, печенье", "instructions": "Убрать в холодильник."},
    ]

    for data in recipes_data:
        # Если рецепт с таким названием уже есть - обновляем, если нет - создаем
        Recipe.objects.update_or_create(
            title=data["title"],
            defaults={
                "category": data["category"],
                "author": data["author"],
                "cooking_time": data["cooking_time"],
                "ingredients": data["ingredients"],
                "instructions": data["instructions"],
                "is_deleted": False # Принудительно делаем видимыми
            }
        )
    print(f"УСПЕХ! В базе снова {Recipe.objects.count()} рецептов.")

if __name__ == '__main__':
    full_restore()
