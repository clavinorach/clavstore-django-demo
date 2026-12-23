
from django.urls import path

from . import views

from .views import all_products_view

urlpatterns = [


    # Store main page

    path('', views.store, name='store'),


    # Individual product

    path('product/<slug:product_slug>/', views.product_info, name='product-info'),


    # Individual category

    path('search/<slug:category_slug>/', views.list_category, name='list-category'),

    path('all-products/', all_products_view, name='all_products'),


]
