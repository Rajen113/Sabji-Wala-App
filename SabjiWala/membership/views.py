from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import get_plan_prices_for_user_type, PLAN_DAYS
from django.utils import timezone

@login_required
def membership(request):
    """
    Render membership page with 3 plans: day, month, year
    """
    plan_prices = get_plan_prices_for_user_type(request.user.user_type)
    plans = [
        {
            "name": "Daily Plan",
            "price": plan_prices["day"],
            "duration": "day",
            "features": ["Access to all fresh products", "Exclusive daily discounts", "Easy cancellation anytime"]
        },
        {
            "name": "Monthly Plan",
            "price": plan_prices["month"],
            "duration": "month",
            "features": ["All daily plan benefits", "Priority delivery", "Exclusive monthly offers"]
        },
        {
            "name": "Yearly Plan",
            "price": plan_prices["year"],
            "duration": "year",
            "features": ["All monthly plan benefits", "Free gifts & seasonal offers", "Priority support"]
        },
    ]
    membership = getattr(request.user, "membership", None)
    credit = 0
    if membership and membership.status == "active" and membership.plan in PLAN_DAYS and membership.end_date:
        today = timezone.localdate()
        if membership.end_date >= today:
            total_days = PLAN_DAYS[membership.plan]
            remaining_days = (membership.end_date - today).days + 1
            if remaining_days > 0 and total_days > 0:
                per_day = membership.price / total_days
                credit = int(round(remaining_days * per_day))

    return render(request, "membership/membership.html", {
        "plans": plans,
        "membership": membership,
        "credit": credit,
    })

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings  # <-- Add this line

@login_required
def membership_checkout(request, plan):
    plan_prices = get_plan_prices_for_user_type(request.user.user_type)
    base_price = plan_prices.get(plan, plan_prices["day"])
    price = base_price
    membership = getattr(request.user, "membership", None)
    credit = 0
    if membership and membership.status == "active" and membership.plan in PLAN_DAYS and membership.end_date:
        if membership.plan == "year" and membership.end_date >= timezone.localdate():
            return render(request, "membership/payment.html", {
                "plan": plan,
                "price": price,
                "base_price": base_price,
                "credit": credit,
                "stripe_publishable_key": settings.STRIPE_PUBLISHABLE_KEY,
                "blocked_yearly": True,
            })
        today = timezone.localdate()
        if membership.end_date >= today:
            total_days = PLAN_DAYS[membership.plan]
            remaining_days = (membership.end_date - today).days + 1
            if remaining_days > 0 and total_days > 0:
                per_day = membership.price / total_days
                credit = int(round(remaining_days * per_day))
                price = max(0, price - credit)
    return render(request, "membership/payment.html", {
        "plan": plan,
        "price": price,
        "base_price": base_price,
        "credit": credit,
        "stripe_publishable_key": settings.STRIPE_PUBLISHABLE_KEY
    })
