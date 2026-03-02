from django.urls import path
from . import views

urlpatterns = [
    path('membership/', views.membership, name='membership'),
    path('membership/checkout/<str:plan>/', views.membership_checkout, name='membership_checkout'),
]
