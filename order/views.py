from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.db import transaction
from django.urls import reverse
from .models import Order
from .forms import OrderForm, OrderUpdateForm
from product.models import Product

# Create your views here.

def order_list(request):
    """Display paginated list of orders"""
    orders = Order.objects.select_related('product').all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        orders = orders.filter(
            Q(user_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(product__name__icontains=search_query)
        )
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    # Pagination
    paginator = Paginator(orders, 10)  # Show 10 orders per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get status choices for filter
    status_choices = Order.STATUS_CHOICES
    
    context = {
        'page_obj': page_obj,
        'orders': page_obj.object_list,
        'search_query': search_query,
        'status_filter': status_filter,
        'status_choices': status_choices,
        'total_orders': orders.count(),
    }
    return render(request, 'order/order_list.html', context)


def order_detail(request, pk):
    """Display detailed view of a single order"""
    order = get_object_or_404(Order.objects.select_related('product'), pk=pk)
    
    context = {
        'order': order,
    }
    return render(request, 'order/order_detail.html', context)


def order_create(request):
    """Create a new order"""
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    order = form.save(commit=False)
                    product = order.product
                    
                    # Check availability one more time in transaction
                    if order.product_quantity > product.quantity:
                        messages.error(request, f'Sorry, only {product.quantity} units of {product.name} are available.')
                        return render(request, 'order/order_form.html', {'form': form})
                    
                    # Reduce product quantity
                    product.quantity -= order.product_quantity
                    product.save()
                    
                    # Save the order
                    order.save()
                    
                    messages.success(request, f'Order #{order.pk} has been placed successfully! Total: ${order.total_price}')
                    return redirect('order:detail', pk=order.pk)
                    
            except Exception as e:
                messages.error(request, 'An error occurred while processing your order. Please try again.')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = OrderForm()
    
    # Get available products for the template
    available_products = Product.objects.filter(quantity__gt=0)
    
    # Serialize products for JavaScript
    from django.core import serializers
    available_products_json = serializers.serialize('json', available_products)
    
    context = {
        'form': form,
        'title': 'Place New Order',
        'submit_text': 'Place Order',
        'available_products': available_products,
        'available_products_json': available_products_json,
    }
    return render(request, 'order/order_form.html', context)


@login_required
def order_update(request, pk):
    """Update an existing order"""
    order = get_object_or_404(Order.objects.select_related('product'), pk=pk)
    original_quantity = order.product_quantity
    
    if request.method == 'POST':
        form = OrderUpdateForm(request.POST, instance=order)
        if form.is_valid():
            try:
                with transaction.atomic():
                    updated_order = form.save(commit=False)
                    product = updated_order.product
                    quantity_difference = updated_order.product_quantity - original_quantity
                    
                    # Check if we need to adjust product quantity
                    if quantity_difference != 0:
                        if quantity_difference > 0:  # Increasing order quantity
                            if quantity_difference > product.quantity:
                                messages.error(request, f'Cannot increase order. Only {product.quantity} additional units available.')
                                return render(request, 'order/order_form.html', {'form': form, 'order': order})
                            product.quantity -= quantity_difference
                        else:  # Decreasing order quantity
                            product.quantity += abs(quantity_difference)
                        
                        product.save()
                    
                    updated_order.save()
                    messages.success(request, f'Order #{order.pk} has been updated successfully!')
                    return redirect('order:detail', pk=order.pk)
                    
            except Exception as e:
                messages.error(request, 'An error occurred while updating your order. Please try again.')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = OrderUpdateForm(instance=order)
    
    context = {
        'form': form,
        'order': order,
        'title': f'Update Order #{order.pk}',
        'submit_text': 'Update Order'
    }
    return render(request, 'order/order_form.html', context)


@login_required
def order_cancel(request, pk):
    """Cancel an order and restore product quantity"""
    order = get_object_or_404(Order.objects.select_related('product'), pk=pk)
    
    if order.status in ['cancelled', 'delivered']:
        messages.warning(request, f'Order #{order.pk} cannot be cancelled as it is already {order.status}.')
        return redirect('order:detail', pk=order.pk)
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                # Restore product quantity
                product = order.product
                product.quantity += order.product_quantity
                product.save()
                
                # Update order status
                order.status = 'cancelled'
                order.save()
                
                messages.success(request, f'Order #{order.pk} has been cancelled successfully. Product quantity has been restored.')
                return redirect('order:detail', pk=order.pk)
                
        except Exception as e:
            messages.error(request, 'An error occurred while cancelling the order. Please try again.')
    
    context = {
        'order': order,
        'title': f'Cancel Order #{order.pk}'
    }
    return render(request, 'order/order_confirm_cancel.html', context)
