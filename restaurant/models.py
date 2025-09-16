from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator

# Таблица ролей пользователей
class Role(models.Model):
    name = models.CharField(max_length=50, verbose_name="Название роли")

    class Meta:
        verbose_name = 'Роль'
        verbose_name_plural = 'Роли'

    def __str__(self):
        return self.name

# Таблица статусов заказов
class OrderStatus(models.Model):
    name = models.CharField(max_length=50, verbose_name="Название статуса")

    class Meta:
        verbose_name = 'Статус заказа'
        verbose_name_plural = 'Статусы заказов'

    def __str__(self):
        return self.name

# Таблица типов доставки
class DeliveryType(models.Model):
    name = models.CharField(max_length=50, verbose_name="Тип доставки")

    class Meta:
        verbose_name = 'Тип доставки'
        verbose_name_plural = 'Типы доставки'

    def __str__(self):
        return self.name

# Таблица категорий блюд
class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")
    description = models.TextField(blank=True, null=True, verbose_name="Описание") # Не обязательное

    class Meta:
        verbose_name = 'Категория блюд'
        verbose_name_plural = 'Категории блюд'

    def __str__(self):
        return self.name

# Таблица ресторанов
class Restaurant(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название ресторана")
    address = models.TextField(verbose_name="Адрес")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    opening_hours = models.TextField(blank=True, null=True, verbose_name="Часы работы") # Не обязательное
    description = models.TextField(blank=True, null=True, verbose_name="Описание") # Не обязательное

    class Meta:
        verbose_name = 'Ресторан'
        verbose_name_plural = 'Рестораны'

    def __str__(self):
        return self.name

# Кастомная модель пользователя
class RestaurantUser(models.Model):
    name = models.CharField(max_length=100, verbose_name="Имя пользователя")
    email = models.EmailField(unique=True, verbose_name="Email")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    password_hash = models.CharField(max_length=255, verbose_name="Хэш пароля")
    role = models.ForeignKey(Role, on_delete=models.PROTECT, verbose_name="Роль") # Защита от удаления роли, если есть пользователи

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f"{self.name} ({self.email})"

# Таблица блюд
class Dish(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название блюда")
    description = models.TextField(blank=True, null=True, verbose_name="Описание") # Не обязательное
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена", validators=[MinValueValidator(0)])
    category = models.ForeignKey(Category, on_delete=models.PROTECT, verbose_name="Категория")
    is_available = models.BooleanField(default=True, verbose_name="Доступно")
    popularity = models.IntegerField(default=0, verbose_name="Популярность")
    recipe_file = models.FileField(upload_to='recipes/', blank=True, null=True, verbose_name="Файл рецепта")
    video_recipe = models.FileField(upload_to='video_recipes/', blank=True, null=True, verbose_name="Видео рецепта")
    ingredients = models.ManyToManyField('Ingredient', through='DishIngredient', verbose_name="Ингредиенты")


    class Meta:
        verbose_name = 'Блюдо'
        verbose_name_plural = 'Блюда'

    def __str__(self):
        return f"{self.name} - {self.price} руб."
    
class DishImage(models.Model):
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='dish_images/%Y/%m/%d/', verbose_name='Изображение')
    caption = models.CharField(max_length=200, blank=True, verbose_name='Подпись')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    is_main = models.BooleanField(default=False, verbose_name='Основное изображение')

    class Meta:
        verbose_name = 'Изображение блюда'
        verbose_name_plural = 'Изображения блюд'
        ordering = ['-is_main', 'created_at']

    def __str__(self):
        return f"Изображение для {self.dish.name}"
    

# Таблица заказов
class Order(models.Model):
    user = models.ForeignKey(RestaurantUser, on_delete=models.PROTECT, verbose_name="Пользователь")
    order_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата и время заказа")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Общая сумма", validators=[MinValueValidator(0)])
    delivery_type = models.ForeignKey(DeliveryType, on_delete=models.PROTECT, verbose_name="Тип доставки")
    status = models.ForeignKey(OrderStatus, on_delete=models.PROTECT, verbose_name="Статус")

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-order_date'] # Сортировка по умолчанию: новые сверху

    def __str__(self):
        return f"Заказ #{self.id} от {self.user.name}"

# Таблица элементов заказа
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name="Заказ", related_name='items')
    dish = models.ForeignKey(Dish, on_delete=models.PROTECT, verbose_name="Блюдо")
    quantity = models.IntegerField(verbose_name="Количество", validators=[MinValueValidator(1)])
    price_at_order = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена на момент заказа", validators=[MinValueValidator(0)])

    class Meta:
        verbose_name = 'Элемент заказа'
        verbose_name_plural = 'Элементы заказа'

    def __str__(self):
        return f"{self.dish.name} (x{self.quantity}) в заказе #{self.order.id}"



# Таблица отзывов
class Review(models.Model):
    user = models.ForeignKey(RestaurantUser, on_delete=models.CASCADE, verbose_name="Пользователь")
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, verbose_name="Блюдо")
    rating = models.IntegerField(verbose_name="Рейтинг", validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True, null=True, verbose_name="Комментарий") # Не обязательное
    date = models.DateField(verbose_name="Дата отзыва")

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'

    def __str__(self):
        return f"Отзыв на {self.dish.name} от {self.user.name} ({self.rating}/5)"

# Таблица статусов бронирований
class ReservationStatus(models.Model):
    name = models.CharField(max_length=50, verbose_name="Название статуса")

    class Meta:
        verbose_name = 'Статус бронирования'
        verbose_name_plural = 'Статусы бронирований'

    def __str__(self):
        return self.name

# Таблица бронирований
class Reservation(models.Model):
    user = models.ForeignKey(RestaurantUser, on_delete=models.CASCADE, verbose_name="Пользователь")
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, verbose_name="Ресторан")
    date = models.DateField(verbose_name="Дата бронирования")
    time = models.TimeField(verbose_name="Время бронирования")
    guests_count = models.IntegerField(verbose_name="Количество гостей", validators=[MinValueValidator(1)])
    status = models.ForeignKey(ReservationStatus, on_delete=models.PROTECT, verbose_name="Статус")

    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'

    def __str__(self):
        return f"Бронь #{self.id} в {self.restaurant.name} на {self.date}"
    

# 7. models.ManyToManyField с параметром through
class Ingredient(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название ингредиента")
    is_vegetarian = models.BooleanField(default=False, verbose_name="Вегетарианский")
    
    class Meta:
        verbose_name = 'Ингредиент'
        verbose_name_plural = 'Ингредиенты'
    
    def __str__(self):
        return self.name

class DishIngredient(models.Model):
    dish = models.ForeignKey('Dish', on_delete=models.CASCADE, verbose_name="Блюдо")
    ingredient = models.ForeignKey('Ingredient', on_delete=models.CASCADE, verbose_name="Ингредиент")
    quantity = models.CharField(max_length=50, verbose_name="Количество")
    
    class Meta:
        verbose_name = 'Ингредиент блюда'
        verbose_name_plural = 'Ингредиенты блюд'
        unique_together = ['dish', 'ingredient']
    
    def __str__(self):
        return f"{self.ingredient.name} - {self.quantity}"

