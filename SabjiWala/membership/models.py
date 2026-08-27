from django.db import models
from django.conf import settings
from django.utils import timezone

User = settings.AUTH_USER_MODEL

MEMBERSHIP_RATES = {
    'customer': 2,  # rupees per day
    'seller': 10,   # rupees per day
    'admin': 0,
}

PLAN_DAYS = {
    'day': 1,
    'month': 30,
    'year': 365,
}

class Membership(models.Model):
    PLAN_CHOICES = (
        ('day', 'Daily'),
        ('month', 'Monthly'),
        ('year', 'Yearly'),
    )
    STATUS_CHOICES = (
        ('inactive', 'Inactive'),
        ('active', 'Active'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='membership')
    plan = models.CharField(max_length=10, choices=PLAN_CHOICES, default='day')
    price = models.PositiveIntegerField(default=0)  # Amount in rupees
    daily_rate = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='inactive')
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_active(self):
        if self.status != 'active' or not self.start_date:
            return False
        today = timezone.localdate()
        return self.end_date is None or self.end_date >= today

    def __str__(self):
        return f"{self.user} - {self.plan} - {self.status}"


def get_plan_prices_for_user_type(user_type: str) -> dict:
    daily_rate = MEMBERSHIP_RATES.get(user_type, 0)
    prices = {
        plan: daily_rate * days
        for plan, days in PLAN_DAYS.items()
    }
    # Apply discounts on longer plans.
    prices["month"] = int(round(prices["month"] * 0.90))
    prices["year"] = int(round(prices["year"] * 0.75))
    return prices
