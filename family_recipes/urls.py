from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from recipes import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # --- ПОЛЬЗОВАТЕЛИ ---
    # Использую встроенные классы Django для входа и выхода, просто подключаю свой шаблон
    path('login/', auth_views.LoginView.as_view(template_name='recipes/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='recipe_list'), name='logout'),
    # Регистрацию и профиль пишу сам, поэтому беру функции из views
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),

    # --- ОСНОВНЫЕ СТРАНИЦЫ (CBV) ---
    # Ко всем классовым представлениям обращаюсь через .as_view()
    path('', views.WelcomeView.as_view(), name='welcome'),
    path('menu/', views.RecipeListView.as_view(), name='recipe_list'),
    path('recipe/new/', views.RecipeCreateView.as_view(), name='recipe_create'),
    path('recipe/<int:pk>/', views.RecipeDetailView.as_view(), name='recipe_detail'),
    path('recipe/<int:pk>/edit/', views.RecipeUpdateView.as_view(), name='recipe_edit'),
    path('trash/', views.TrashListView.as_view(), name='trash'),
    
    # --- ФУНКЦИИ (FBV) ---
    path('recipe/<int:pk>/delete/', views.recipe_delete, name='recipe_delete'),
    path('recipe/<int:pk>/restore/', views.recipe_restore, name='recipe_restore'),
    path('search/', views.recipe_search, name='recipe_search'),
    path('stats/', views.statistics, name='statistics'),
]

# Раздача медиафайлов и панель Debug Toolbar (только в режиме разработки)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    import debug_toolbar
    urlpatterns = [path('__debug__/', include(debug_toolbar.urls))] + urlpatterns
