from django.db import models
from django.core.validators import MinValueValidator
from django.urls import reverse

# Create your models here.

class Product(models.Model):
    name = models.CharField(
        max_length=200, 
        help_text="Enter the product name (max 200 characters)",
        verbose_name="Product Name"
    )
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0.01)],
        help_text="Enter the price (minimum $0.01)",
        verbose_name="Price ($)"
    )
    image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True,
        help_text="Upload a product image (optional)"
    )
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(0)],
        help_text="Enter available quantity (minimum 0)",
        verbose_name="Available Quantity"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Product"
        verbose_name_plural = "Products"
    
    def __str__(self):
        return f"{self.name} - ${self.price}"
    
    def get_absolute_url(self):
        return reverse('product:detail', kwargs={'pk': self.pk})
    
    @property
    def is_available(self):
        return self.quantity > 0
