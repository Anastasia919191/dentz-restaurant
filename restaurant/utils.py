from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from django.http import HttpResponse

def generate_pdf(order):
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    
    # Заголовок
    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, 800, f"Заказ #{order.id}")
    
    # Информация о заказе
    p.setFont("Helvetica", 12)
    p.drawString(100, 770, f"Клиент: {order.user.name}")
    p.drawString(100, 750, f"Дата: {order.order_date.strftime('%d.%m.%Y %H:%M')}")
    p.drawString(100, 730, f"Общая сумма: {order.total_amount} руб.")
    
    # Позиции заказа
    p.drawString(100, 700, "Состав заказа:")
    y = 680
    for item in order.items.all():
        p.drawString(120, y, f"- {item.dish.name} x{item.quantity} - {item.price_at_order} руб.")
        y -= 20
    
    p.save()
    buffer.seek(0)
    return buffer

def download_order_pdf(modeladmin, request, queryset):
    if queryset.count() != 1:
        modeladmin.message_user(request, "Выберите только один заказ для скачивания PDF", level='error')
        return
    
    order = queryset.first()
    buffer = generate_pdf(order)
    
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="order_{order.id}.pdf"'
    return response

download_order_pdf.short_description = "Скачать PDF выбранного заказа"