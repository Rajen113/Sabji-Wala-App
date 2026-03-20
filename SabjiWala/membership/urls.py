from django.urls import path
from . import views

urlpatterns = [
    path('', views.membership, name='membership'),
    path('checkout/<str:plan>/', views.membership_checkout, name='membership_checkout'),
]
