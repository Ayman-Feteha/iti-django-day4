from django import forms
from django.core.exceptions import ValidationError
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Div, Submit, Row, Column, HTML
from .models import Order
from product.models import Product


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['user_name', 'email', 'address', 'product', 'product_quantity']
        widgets = {
            'user_name': forms.TextInput(attrs={
                'placeholder': 'Enter your full name...',
                'class': 'form-control'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter your email address...',
                'class': 'form-control'
            }),
            'address': forms.Textarea(attrs={
                'placeholder': 'Enter your complete delivery address...',
                'rows': 4,
                'class': 'form-control'
            }),
            'product': forms.Select(attrs={
                'class': 'form-control',
                'id': 'id_product'
            }),
            'product_quantity': forms.NumberInput(attrs={
                'placeholder': '1',
                'min': '1',
                'class': 'form-control',
                'id': 'id_product_quantity'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Filter products to only show available ones
        self.fields['product'].queryset = Product.objects.filter(quantity__gt=0)
        self.fields['product'].empty_label = "Select a product..."
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'form-horizontal'
        self.helper.label_class = 'col-lg-3'
        self.helper.field_class = 'col-lg-9'
        
        self.helper.layout = Layout(
            HTML('<div class="alert alert-info"><strong>Note:</strong> Please ensure the quantity you order is available in stock.</div>'),
            Row(
                Column('user_name', css_class='form-group col-md-6 mb-0'),
                Column('email', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('address', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('product', css_class='form-group col-md-8 mb-0'),
                Column('product_quantity', css_class='form-group col-md-4 mb-0'),
                css_class='form-row'
            ),
            HTML('<div id="product-info" class="alert alert-secondary mt-2" style="display:none;"></div>'),
            Div(
                Submit('submit', 'Place Order', css_class='btn btn-success btn-lg'),
                css_class='text-center mt-3'
            )
        )
    
    def clean_user_name(self):
        user_name = self.cleaned_data.get('user_name')
        if not user_name or len(user_name.strip()) < 2:
            raise forms.ValidationError("Name must be at least 2 characters long.")
        return user_name.strip().title()
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            return email.lower()
        return email
    
    def clean_address(self):
        address = self.cleaned_data.get('address')
        if not address or len(address.strip()) < 10:
            raise forms.ValidationError("Please provide a complete address (minimum 10 characters).")
        return address.strip()
    
    def clean(self):
        cleaned_data = super().clean()
        product = cleaned_data.get('product')
        product_quantity = cleaned_data.get('product_quantity')
        
        if product and product_quantity:
            if product_quantity > product.quantity:
                raise ValidationError({
                    'product_quantity': f'Only {product.quantity} units available for {product.name}. Please reduce the quantity.'
                })
            
            if product.quantity == 0:
                raise ValidationError({
                    'product': f'{product.name} is currently out of stock.'
                })
        
        return cleaned_data


class OrderUpdateForm(forms.ModelForm):
    """Form for updating order status and details"""
    
    class Meta:
        model = Order
        fields = ['user_name', 'email', 'address', 'product_quantity', 'status']
        widgets = {
            'user_name': forms.TextInput(attrs={
                'placeholder': 'Enter your full name...',
                'class': 'form-control'
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter your email address...',
                'class': 'form-control'
            }),
            'address': forms.Textarea(attrs={
                'placeholder': 'Enter your complete delivery address...',
                'rows': 4,
                'class': 'form-control'
            }),
            'product_quantity': forms.NumberInput(attrs={
                'placeholder': '1',
                'min': '1',
                'class': 'form-control'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'form-horizontal'
        self.helper.label_class = 'col-lg-3'
        self.helper.field_class = 'col-lg-9'
        
        self.helper.layout = Layout(
            Row(
                Column('user_name', css_class='form-group col-md-6 mb-0'),
                Column('email', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('address', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('product_quantity', css_class='form-group col-md-6 mb-0'),
                Column('status', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            Div(
                Submit('submit', 'Update Order', css_class='btn btn-primary btn-lg'),
                css_class='text-center mt-3'
            )
        )
    
    def clean(self):
        cleaned_data = super().clean()
        product_quantity = cleaned_data.get('product_quantity')
        
        # Only validate quantity if the order is being updated
        if self.instance and self.instance.product and product_quantity:
            # Allow current order quantity or less, or more if product stock increased
            original_quantity = self.instance.product_quantity
            available_quantity = self.instance.product.quantity + original_quantity
            
            if product_quantity > available_quantity:
                raise ValidationError({
                    'product_quantity': f'Only {available_quantity} units available (including your current order). Please reduce the quantity.'
                })
        
        return cleaned_data