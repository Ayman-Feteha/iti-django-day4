from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.urls import reverse
from .models import Product
from .forms import ProductForm, ProductSearchForm

# Create your views here.

def product_list(request):
    """Display paginated list of products with search functionality"""
    products = Product.objects.all()
    search_form = ProductSearchForm(request.GET or None)
    
    if search_form.is_valid():
        search_query = search_form.cleaned_data.get('search')
        min_price = search_form.cleaned_data.get('min_price')
        max_price = search_form.cleaned_data.get('max_price')
        available_only = search_form.cleaned_data.get('available_only')
        
        if search_query:
            products = products.filter(
                Q(name__icontains=search_query)
            )
        
        if min_price is not None:
            products = products.filter(price__gte=min_price)
            
        if max_price is not None:
            products = products.filter(price__lte=max_price)
            
        if available_only:
            products = products.filter(quantity__gt=0)
    
    # Pagination
    paginator = Paginator(products, 12)  # Show 12 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'products': page_obj.object_list,
        'search_form': search_form,
        'total_products': products.count(),
    }
    return render(request, 'product/product_list.html', context)


def product_detail(request, pk):
    """Display detailed view of a single product"""
    product = get_object_or_404(Product, pk=pk)
    
    # Get related orders for this product
    recent_orders = product.orders.all()[:5]
    
    context = {
        'product': product,
        'recent_orders': recent_orders,
    }
    return render(request, 'product/product_detail.html', context)


@login_required
def product_create(request):
    """Create a new product"""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product "{product.name}" has been created successfully!')
            return redirect('product:detail', pk=product.pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductForm()
    
    context = {
        'form': form,
        'title': 'Create New Product',
        'submit_text': 'Create Product'
    }
    return render(request, 'product/product_form.html', context)


@login_required
def product_update(request, pk):
    """Update an existing product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product "{product.name}" has been updated successfully!')
            return redirect('product:detail', pk=product.pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductForm(instance=product)
    
    context = {
        'form': form,
        'product': product,
        'title': f'Update Product: {product.name}',
        'submit_text': 'Update Product'
    }
    return render(request, 'product/product_form.html', context)


@login_required
def product_delete(request, pk):
    """Delete a product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Product "{product_name}" has been deleted successfully!')
        return redirect('product:list')
    
    context = {
        'product': product,
        'title': f'Delete Product: {product.name}'
    }
    return render(request, 'product/product_confirm_delete.html', context)
