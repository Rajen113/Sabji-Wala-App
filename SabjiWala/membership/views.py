from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

@login_required
def membership(request):
    """
    Render membership page with 3 plans: day, month, year
    """
    plans = [
        {
            "name": "Daily Plan",
            "price": 50,
            "duration": "day",
            "features": ["Access to all fresh products", "Exclusive daily discounts", "Easy cancellation anytime"]
        },
        {
            "name": "Monthly Plan",
            "price": 1200,
            "duration": "month",
            "features": ["All daily plan benefits", "Priority delivery", "Exclusive monthly offers"]
        },
        {
            "name": "Yearly Plan",
            "price": 12000,
            "duration": "year",
            "features": ["All monthly plan benefits", "Free gifts & seasonal offers", "Priority support"]
        },
    ]
    return render(request, "membership/membership.html", {"plans": plans})

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings  # <-- Add this line

@login_required
def membership_checkout(request, plan):
    plan_prices = {"day": 50, "month": 1200, "year": 12000}
    price = plan_prices.get(plan, 50)
    return render(request, "membership/payment.html", {
        "plan": plan,
        "price": price,
        "stripe_publishable_key": settings.STRIPE_PUBLISHABLE_KEY
    })
