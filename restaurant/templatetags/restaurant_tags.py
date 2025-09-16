from django import template
from django.db.models import Count
from ..models import Dish, Category

register = template.Library()

# 18. Создание простого шаблонного тега
@register.simple_tag
def total_dishes():
    return Dish.objects.count()

# 18. Создание шаблонного тега с контекстными переменными
@register.inclusion_tag('restaurant/categories_list.html')
def show_categories():
    categories = Category.objects.annotate(num_dishes=Count('dish'))
    return {'categories': categories}

# 18. Создание шаблонного тега, возвращающего набор запросов
@register.simple_tag
def get_popular_dishes(limit=5):
    return Dish.available_objects.order_by('-popularity')[:limit]