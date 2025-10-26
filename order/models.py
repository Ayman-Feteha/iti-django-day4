from django.db import models
from django.core.validators import MinValueValidator, EmailValidator
from django.urls import reverse
from product.models import Product

# Create your models here.

class Order(models.Model):
    user_name = models.CharField(
        max_length=150,
        help_text="Enter your full name (max 150 characters)",
        verbose_name="Full Name"
    )
    address = models.TextField(
        help_text="Enter your complete delivery address",
        verbose_name="Delivery Address"
    )
    email = models.EmailField(
        validators=[EmailValidator()],
        help_text="Enter a valid email address",
        verbose_name="Email Address"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='orders',
        help_text="Select a product to order",
        verbose_name="Product"
    )
    product_quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Enter quantity to order (minimum 1)",
        verbose_name="Quantity"
    )
    
    # Order status
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        help_text="Current order status"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Order"
        verbose_name_plural = "Orders"
    
    def __str__(self):
        return f"Order #{self.pk} - {self.user_name} - {self.product.name}"
    
    def get_absolute_url(self):
        return reverse('order:detail', kwargs={'pk': self.pk})
    
    @property
    def total_price(self):
        return self.product.price * self.product_quantity
    
    def clean(self):
        from django.core.exceptions import ValidationError
        if self.product and self.product_quantity:
            if self.product_quantity > self.product.quantity:
                raise ValidationError({
                    'product_quantity': f'Only {self.product.quantity} units available for {self.product.name}'
                })
