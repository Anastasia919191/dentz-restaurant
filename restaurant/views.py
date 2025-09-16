from django.shortcuts import render, get_object_or_404, redirect  # 11. get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger  # 16. Пагинация
from django.db.models import Avg, Count, Sum  # 17. Функция агрегирования
from .models import Dish, Review, Order, RestaurantUser
from .forms import CustomUserCreationForm
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Prefetch
from .models import Dish, Review, Order, Ingredient, DishIngredient
from .forms import DishForm, ReviewForm, OrderForm, IngredientForm, DishIngredientForm


# 1. Создание, редактирование, удаление - Dish
def dish_list(request):
    if request.method == 'POST':
        form = DishForm(request.POST, request.FILES) 
        
        if form.is_valid():
            form.save()
            return redirect('dish_list')
        
    # 9. select_related() для оптимизации ForeignKey
    dishes = Dish.objects.select_related('category').all()
    return render(request, 'restaurant/dish_list.html', {'dishes': dishes})

@permission_required('restaurant.add_dish')
def dish_create(request):
    if request.method == 'POST':
        form = DishForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dish_list')
    else:
        form = DishForm()
    return render(request, 'restaurant/dish_form.html', {'form': form})

@permission_required('restaurant.change_dish')
def dish_edit(request, pk):
    dish = get_object_or_404(Dish, pk=pk)
    if request.method == 'POST':
        form = DishForm(request.POST, instance=dish)
        if form.is_valid():
            form.save()
            return redirect('dish_list')
    else:
        form = DishForm(instance=dish)
    return render(request, 'restaurant/dish_form.html', {'form': form})

@permission_required('restaurant.delete_dish')
def dish_delete(request, pk):
    dish = get_object_or_404(Dish, pk=pk)
    if request.method == 'POST':
        dish.delete()
        return redirect('dish_list')
    return render(request, 'restaurant/dish_confirm_delete.html', {'dish': dish})

# Для ингредиентов
def ingredient_list(request):
    # 10. prefetch_related() для оптимизации ManyToMany
    ingredients = Ingredient.objects.prefetch_related('dish_set')
    return render(request, 'restaurant/ingredient_list.html', {'ingredients': ingredients})

def ingredient_create(request):
    if request.method == 'POST':
        form = IngredientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('ingredient_list')
    else:
        form = IngredientForm()
    return render(request, 'restaurant/ingredient_form.html', {'form': form})

# 8. select_related() и 9. prefetch_related() пример
def dish_detail_optimized(request, pk):
    # Оптимизированный запрос с select_related и prefetch_related
    dish = Dish.objects.select_related('category').prefetch_related(
        Prefetch('ingredients', queryset=Ingredient.objects.all())
    ).get(pk=pk)
    
    return render(request, 'restaurant/dish_detail_optimized.html', {'dish': dish})


# 6. Метод filter() в view
def menu_list(request):
    # 7. Использование __ (обращение к связанной таблице)
    dishes = Dish.available_objects.filter(category__name='Пицца')  # 10. Собственный менеджер
    
    # 8. Метод exclude()
    non_spicy_dishes = Dish.available_objects.exclude(spicy_level__gt=1)
    
    # 9. Метод order_by()
    popular_dishes = Dish.available_objects.order_by('-popularity')[:5]
    
    context = {
        'dishes': dishes,
        'non_spicy_dishes': non_spicy_dishes,
        'popular_dishes': popular_dishes,
    }
    return render(request, 'restaurant/menu_list.html', context)

# 11. get_object_or_404()
def dish_detail(request, pk):
    dish = get_object_or_404(Dish, pk=pk)
    return render(request, 'restaurant/dish_detail.html', {'dish': dish})

def review_list(request):
    # 17. Функция агрегирования
    avg_rating = Review.objects.aggregate(Avg('rating'))
    review_count = Review.objects.count()
    
    reviews = Review.objects.select_related('user', 'dish')
    
    # 16. Пагинация
    paginator = Paginator(reviews, 5)
    page = request.GET.get('page')
    
    try:
        reviews = paginator.page(page)
    except PageNotAnInteger:
        reviews = paginator.page(1)
    except EmptyPage:
        reviews = paginator.page(paginator.num_pages)
    
    context = {
        'reviews': reviews,
        'avg_rating': avg_rating['rating__avg'],
        'review_count': review_count
    }
    return render(request, 'restaurant/review_list.html', context)

@login_required
def order_list(request):
    # 7. Использование __ (метод)
    orders = Order.objects.filter(user__email=request.user.email)
    return render(request, 'restaurant/order_list.html', {'orders': orders})

# 19. Аутентификация и регистрация
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('menu_list')
    else:
        form = CustomUserCreationForm()
    return render(request, 'restaurant/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('menu_list')
    else:
        form = AuthenticationForm()
    return render(request, 'restaurant/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('menu_list')

# Create your views here.
def add_to_cart(request, dish_id):
    dish = get_object_or_404(Dish, id=dish_id)
    
    # Использование сессии для корзины
    cart = request.session.get('cart', {})
    cart[str(dish_id)] = cart.get(str(dish_id), 0) + 1
    request.session['cart'] = cart
    
    # Сообщение в сессии
    request.session['last_added'] = dish.name

    return redirect('view_cart')
    
    return redirect('menu_list')

def clear_cart(request):
    request.session['cart'] = {}
    return redirect('view_cart')

def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    
    for dish_id, quantity in cart.items():
        dish = get_object_or_404(Dish, id=dish_id)
        cart_items.append({
            'dish': dish,
            'quantity': quantity,
            'subtotal': dish.price * quantity
        })
        total += dish.price * quantity
    
    last_added = request.session.get('last_added', None)
    
    return render(request, 'restaurant/cart.html', {
        'cart_items': cart_items,
        'total': total,
        'last_added': last_added
    })
