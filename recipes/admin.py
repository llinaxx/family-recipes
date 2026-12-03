from django.contrib import admin
from .models import Category, Author, Recipe

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name') # столбцы в списке
    search_fields = ('name',)     # поиск по названию

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('id', 'role')
    search_fields = ('role',)

@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    # название, категорию, автора и время
    list_display = ('id', 'title', 'category', 'author', 'cooking_time', 'image')
    # фильтры
    list_filter = ('category', 'author') 
    # поиск по названию и ингредиентам
    search_fields = ('title', 'ingredients')
