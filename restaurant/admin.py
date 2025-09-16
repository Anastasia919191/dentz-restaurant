from django.contrib import admin
from .models import *
from .utils import download_order_pdf
from django.utils.safestring import mark_safe 

# Inline-модель для отображения элементов заказа прямо внутри заказа
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    raw_id_fields = ('dish',)

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    actions = [download_order_pdf]
    list_display = ('id', 'user', 'order_date', 'total_amount', 'delivery_type', 'status')
     # list_display лр1
    list_display_links = ('id', 'user')
    list_filter = ('status', 'delivery_type', 'order_date')# Фильтр лр 1п2
    date_hierarchy = 'order_date' # Навигация по датам сверху лр1п4
    inlines = (OrderItemInline,)# Inline для элементов заказа 1 лрп3
    raw_id_fields = ('user',)
    search_fields = ('user__name', 'user__email', 'id')
     #  # Собственный метод для отображения количества позиций лр1
    @admin.display(description='Клиент')
    def client_name(self, obj):
        return obj.user.name

@admin.register(RestaurantUser)
class RestaurantUserAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'role')
    list_filter = ('role',)
    search_fields = ('name', 'email')

class DishIngredientInline(admin.TabularInline):
    model = DishIngredient
    extra = 1
    raw_id_fields = ['ingredient']

class DishImageInline(admin.TabularInline):
    model = DishImage
    extra = 1
    verbose_name = "Дополнительное изображение"
    verbose_name_plural = "Дополнительные изображения"

# ОДНО определение DishAdmin с всеми нужными inline
@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    inlines = [DishIngredientInline, DishImageInline]
    list_display = ('name', 'category', 'price', 'is_available', 'popularity', 'image_preview', 'has_recipe', 'has_video')
    list_filter = ('category', 'is_available')
    list_editable = ('price', 'is_available')
    search_fields = ('name', 'description')
    readonly_fields = ('image_preview',)
    
    def has_recipe(self, obj):
        return bool(obj.recipe_file)
    has_recipe.boolean = True
    has_recipe.short_description = "Есть рецепт"
    
    def has_video(self, obj):
        return bool(obj.video_recipe)
    has_video.boolean = True
    has_video.short_description = "Есть видео"
    
    def image_preview(self, obj):
        if obj.images.exists():
            main_image = obj.images.filter(is_main=True).first() or obj.images.first()
            return mark_safe(f'<img src="{main_image.image.url}" width="50" height="50" />')
        return "Нет изображения"
    image_preview.short_description = "Превью"
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('dish', 'user', 'rating', 'date', 'short_comment')
    list_filter = ('rating', 'date')
    raw_id_fields = ('user', 'dish')
    search_fields = ('dish__name', 'user__name')

    @admin.display(description='Комментарий')
    def short_comment(self, obj):
        if obj.comment:
            return f"{obj.comment[:50]}..." if len(obj.comment) > 50 else obj.comment
        return "-"

# Более простые модели просто регистрируем стандартным способом
admin.site.register(Role)
admin.site.register(OrderStatus)
admin.site.register(DeliveryType)
admin.site.register(Category)
admin.site.register(Restaurant)
admin.site.register(OrderItem)
admin.site.register(ReservationStatus)

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'restaurant', 'date', 'time', 'guests_count', 'status')
    list_filter = ('status', 'date', 'restaurant')
    raw_id_fields = ('user',)
    search_fields = ('user__name', 'restaurant__name')


admin.site.register(Ingredient)
admin.site.register(DishIngredient)
admin.site.register(DishImage)