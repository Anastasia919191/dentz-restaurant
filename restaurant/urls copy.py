from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.menu_list, name='menu_list'),
    path('dish/<int:pk>/', views.dish_detail, name='dish_detail'),
    path('reviews/', views.review_list, name='review_list'),
    path('orders/', views.order_list, name='order_list'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    # CRUD для блюд
    path('dishes/', views.dish_list, name='dish_list'),
    path('dish/create/', views.dish_create, name='dish_create'),
    path('dish/<int:pk>/edit/', views.dish_edit, name='dish_edit'),
    path('dish/<int:pk>/delete/', views.dish_delete, name='dish_delete'),
    
    # Для ингредиентов
    path('ingredients/', views.ingredient_list, name='ingredient_list'),
    path('ingredient/create/', views.ingredient_create, name='ingredient_create'),
    
    # Оптимизированная версия
    path('dish/<int:pk>/optimized/', views.dish_detail_optimized, name='dish_detail_optimized'),

    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:dish_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/clear/', views.clear_cart, name='clear_cart'),


]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)