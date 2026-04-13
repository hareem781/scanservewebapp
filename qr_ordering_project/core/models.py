from django.db import models
from django.contrib.auth.models import User
import qrcode
from io import BytesIO
from django.core.files.base import ContentFile

class Restaurant(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='restaurant')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    logo = models.ImageField(upload_to='restaurant_logos/', blank=True, null=True)
    
    # Theme settings
    primary_color = models.CharField(max_length=7, default="#FF6B6B")
    secondary_color = models.CharField(max_length=7, default="#1E293B")
    accent_color = models.CharField(max_length=7, default="#FFD93D")


    def __str__(self):
        return self.name

class Table(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='tables')
    number = models.IntegerField()
    label = models.CharField(max_length=50, blank=True, null=True, help_text="e.g., 'Window Seat'")
    qr_code_image = models.ImageField(upload_to='qr_codes/', blank=True, null=True)

    class Meta:
        unique_together = ('restaurant', 'number')

    def __str__(self):
        return f"Table {self.number} - {self.restaurant.name}"

    def save(self, *args, **kwargs):
        if not self.qr_code_image:
            qr = qrcode.QRCode(version=1, box_size=10, border=4)
            # Absolute URL format: http://localhost:8000/c/<restaurant_id>/<table_number>/
            url_data = f"http://localhost:8000/c/{self.restaurant.id}/{self.number}/"
            qr.add_data(url_data)
            qr.make(fit=True)
            img = qr.make_image(fill='black', back_color='white')
            
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            file_name = f"qr_{self.restaurant.id}_table_{self.number}.png"
            self.qr_code_image.save(file_name, ContentFile(buffer.getvalue()), save=False)
            
        super().save(*args, **kwargs)

class Category(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ['sort_order']

    def __str__(self):
        return f"{self.name} ({self.restaurant.name})"

class MenuItem(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='menu_items/', blank=True, null=True)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Order(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Preparing', 'Preparing'),
        ('Completed', 'Completed'),
    )
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='orders')
    table = models.ForeignKey(Table, on_delete=models.SET_NULL, null=True, related_name='orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    is_paid = models.BooleanField(default=False)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - Table {self.table.number if self.table else 'N/A'}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(MenuItem, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.quantity} x {self.item.name if self.item else 'Unknown'}"

class WaiterRequest(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Resolved', 'Resolved'),
    )
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='waiter_requests')
    table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name='waiter_requests')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Request from Table {self.table.number} - Status: {self.status}"

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('order', 'New Order'),
        ('waiter', 'Waiter Call'),
    ]
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.type}: {self.message[:30]}"
