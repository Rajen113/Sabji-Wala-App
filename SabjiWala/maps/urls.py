from django.urls import path
from . import views

urlpatterns = [
    path('map/', views.nearby_sellers_map, name='nearby_sellers_map'),       # Customer map
    path('update-location/', views.update_location, name='update_location'),
    path('all-sellers/', views.all_sellers, name='all_sellers'),
    path('nearby-customers/', views.nearby_customers, name='nearby_customers'),
    path('seller/dashboard-map/', views.seller_dashboard_map, name='seller_dashboard_map'),
    path('seller-map/', views.seller_dashboard_map, name='seller_dashboard_map'),
    path('seller/<int:seller_id>/location/', views.seller_location, name='seller_location'),
    path('request-sabji/', views.request_sabji, name='request_sabji'),
]
