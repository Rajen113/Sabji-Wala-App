from django.db import models
from django.conf import settings
from django.utils import timezone

User = settings.AUTH_USER_MODEL 

class Membership(models.Model):
    PLAN_CHOICES = (
        ('day', 'Daily'),
        ('month', 'Monthly'),
        ('year', 'Yearly'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='memberships')
    plan = models.CharField(max_length=10, choices=PLAN_CHOICES)
    price = models.PositiveIntegerField()  # Amount in rupees
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField()
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} - {self.plan} - {self.price}"

class Payment(models.Model):
    STATUS_CHOICES = (
        ('Paid', 'Paid'),
        ('Pending', 'Pending'),
        ('Failed', 'Failed'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments')
    membership = models.ForeignKey(Membership, on_delete=models.SET_NULL, null=True, blank=True, related_name='payments')
    stripe_payment_id = models.CharField(max_length=255, unique=True)
    amount = models.PositiveIntegerField()  # Amount in rupees
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.amount} - {self.status}"
