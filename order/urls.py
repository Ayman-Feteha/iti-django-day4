from django.urls import path
from . import views

app_name = 'order'

urlpatterns = [
    path('', views.order_list, name='list'),
    path('create/', views.order_create, name='create'),
    path('<int:pk>/', views.order_detail, name='detail'),
    path('<int:pk>/update/', views.order_update, name='update'),
    path('<int:pk>/cancel/', views.order_cancel, name='cancel'),
]