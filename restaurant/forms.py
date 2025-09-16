from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import RestaurantUser, Dish, Review, Order, Category, Ingredient, DishIngredient
from django.utils.safestring import mark_safe

# 1. Создание форм из моделей
class DishForm(forms.ModelForm):
    # 9. Пользовательское поле с виджетом
    special_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 2,
            'placeholder': 'Особые пометки для кухни...'
        }),
        label="Особые пометки",
        help_text="Дополнительная информация для приготовления"
    )
    
    class Meta:
        model = Dish
        fields = ['name', 'description', 'price', 'category', 'is_available']
        
        # 6. Meta widgets в формах
        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 4,
                'cols': 40,
                'placeholder': 'Опишите состав и особенности блюда...'
            }),
            'price': forms.NumberInput(attrs={'step': 0.01, 'min': 0}),
        }
        
        # 10. labels, help_texts, error_messages
        labels = {
            'name': 'Название блюда',
            'price': 'Цена (руб)',
            'is_available': 'Доступно для заказа',
        }
        
        help_texts = {
            'name': 'Введите уникальное название блюда',
            'category': 'Выберите соответствующую категорию',
        }
        
        error_messages = {
            'name': {
                'required': 'Название блюда обязательно',
                'max_length': 'Название слишком длинное'
            },
            'price': {
                'required': 'Укажите цену блюда',
                'invalid': 'Введите корректную цену'
            }
        }

    # 7. Пример clean_<fieldname>()
    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise forms.ValidationError("Цена не может быть отрицательной")
        return price

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name and len(name) < 3:
            raise forms.ValidationError("Название должно содержать минимум 3 символа")
        return name

    # 8. def save с commit=True
    def save(self, commit=True):
        dish = super().save(commit=False)
        
        if not dish.pk:
            dish.popularity = 0
        
        if commit:
            dish.save()
        
        return dish

    # 11. class Media для формы
    class Media:
        css = {
            'all': ('css/dish_form.css',)
        }
        js = ('js/dish_form.js',)

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['dish', 'rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 3, 'cols': 40}),
            'rating': forms.Select(choices=[(i, f'{i} звезд') for i in range(1, 6)]),
        }
    
    def clean_rating(self):
        rating = self.cleaned_data.get('rating')
        if rating < 1 or rating > 5:
            raise forms.ValidationError("Рейтинг должен быть от 1 до 5")
        return rating

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['user', 'delivery_type', 'status']
        widgets = {
            'user': forms.Select(attrs={'class': 'form-select'}),
            'delivery_type': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

class DishIngredientForm(forms.ModelForm):
    class Meta:
        model = DishIngredient
        fields = ['dish', 'ingredient', 'quantity']
        widgets = {
            'quantity': forms.TextInput(attrs={'placeholder': '100г, 1шт, по вкусу...'})
        }

class IngredientForm(forms.ModelForm):
    class Meta:
        model = Ingredient
        fields = ['name', 'is_vegetarian']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Название ингредиента'})
        }

# 12. Форма с загрузкой файлов
class DishWithImageForm(forms.ModelForm):
    image = forms.ImageField(
        required=False,
        label="Изображение блюда",
        help_text="Загрузите изображение блюда"
    )
    
    class Meta:
        model = Dish
        fields = ['name', 'description', 'price', 'category', 'image']

# Форма для пользователя
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    phone = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    name = forms.CharField(max_length=100, required=True, label="Полное имя", widget=forms.TextInput(attrs={'class': 'form-control'}))
    
    class Meta:
        model = RestaurantUser
        fields = ('name', 'email', 'phone', 'password1', 'password2')
        widgets = {
            'password1': forms.PasswordInput(attrs={'class': 'form-control'}),
            'password2': forms.PasswordInput(attrs={'class': 'form-control'}),
        }
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.phone = self.cleaned_data['phone']
        user.name = self.cleaned_data['name']
        user.username = self.cleaned_data['email']
        
        if commit:
            user.save()
        return user

# 13. Простая форма без модели
class ContactForm(forms.Form):
    name = forms.CharField(max_length=100, label="Ваше имя")
    email = forms.EmailField(label="Ваш email")
    subject = forms.CharField(max_length=200, label="Тема")
    message = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 5}),
        label="Сообщение"
    )
    
    def clean_message(self):
        message = self.cleaned_data.get('message')
        if len(message) < 10:
            raise forms.ValidationError("Сообщение должно содержать минимум 10 символов")
        return message