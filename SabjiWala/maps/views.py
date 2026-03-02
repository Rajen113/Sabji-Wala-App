"""
Views for the maps app - Location-based services for SabjiWala
"""
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render
from account.models import CustomUser
import json
from .utils import haversine, calculate_nearby_users
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from account.models import CustomUser

# Import haversine from maps.utils
from .utils import haversine  


@login_required
@csrf_exempt
def update_location(request):
    """
    Update user's current location.

    POST data should contain:
    {
        "latitude": float,
        "longitude": float
    }
    """
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            latitude = float(data.get("latitude"))
            longitude = float(data.get("longitude"))

            # Validate coordinates
            if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                return JsonResponse(
                    {"status": "error", "message": "Invalid coordinates"},
                    status=400
                )

            # Update user location
            user = request.user
            user.latitude = latitude
            user.longitude = longitude
            user.save()

            return JsonResponse({
                "status": "success",
                "message": "Location updated successfully"
            })

        except (ValueError, json.JSONDecodeError) as e:
            return JsonResponse(
                {"status": "error", "message": "Invalid data format"},
                status=400
            )
        except Exception as e:
            return JsonResponse(
                {"status": "error", "message": "Server error"},
                status=500
            )

    return JsonResponse(
        {"status": "error", "message": "Invalid request method"},
        status=405
    )



@login_required
def all_sellers(request):
    """
    Get all nearby sellers within 1km radius.
    Returns JSON response with seller details and distance.
    """
    user = request.user

    # Check if user has location set
    if user.latitude is None or user.longitude is None:
        return JsonResponse(
            {"status": "error", "message": "User location not set"},
            status=400
        )

    try:
        # Get all verified sellers with location data
        sellers = CustomUser.objects.filter(
            user_type="seller",
            is_verified=True,
            latitude__isnull=False,
            longitude__isnull=False
        )

        # Calculate nearby sellers using utility function
        nearby_sellers = calculate_nearby_users(
            user.latitude,
            user.longitude,
            sellers,
            max_distance=1.0,  # 1 km
            unit='km'
        )

        return JsonResponse(nearby_sellers, safe=False)

    except Exception as e:
        return JsonResponse(
            {"status": "error", "message": "Server error"},
            status=500
        )


@login_required
def nearby_sellers_map(request):
    """
    Render the nearby sellers map page for customers.
    """
    return render(request, "maps/nearby_sellers_map.html")


@login_required
def nearby_customers(request):
    """
    Get all nearby customers within 1km radius (for sellers).
    Returns JSON response with customer details and distance.
    """
    seller = request.user

    # Check if seller has location set
    if seller.latitude is None or seller.longitude is None:
        return JsonResponse(
            {"status": "error", "message": "Seller location not set"},
            status=400
        )

    # Verify user is a seller
    if seller.user_type != 'seller':
        return JsonResponse(
            {"status": "error", "message": "Only sellers can access this endpoint"},
            status=403
        )

    try:
        # Get all customers with location data
        customers = CustomUser.objects.filter(
            user_type="customer",
            latitude__isnull=False,
            longitude__isnull=False
        )

        # Calculate nearby customers using utility function
        nearby_customers = calculate_nearby_users(
            seller.latitude,
            seller.longitude,
            customers,
            max_distance=1.0,  # 1 km
            unit='km'
        )

        return JsonResponse(nearby_customers, safe=False)

    except Exception as e:
        return JsonResponse(
            {"status": "error", "message": "Server error"},
            status=500
        )


@login_required
def seller_dashboard_map(request):
    """
    Render the seller dashboard map page.
    """
    return render(request, "maps/seller_dashboard_map.html")

@login_required
def seller_location(request, seller_id):
    """
    Customer: View seller info + distance + location map
    """
    seller = get_object_or_404(CustomUser, id=seller_id, user_type='seller')
    customer = request.user

    # Check if seller has location
    if not seller.latitude or not seller.longitude:
        messages.error(request, "Seller location is not available.")
        return redirect('home')

    distance = None
    # Check if customer has location
    if customer.latitude and customer.longitude:
        distance = haversine(
            customer.latitude, customer.longitude,
            seller.latitude, seller.longitude
        )

    context = {
        'seller': seller,
        'distance': round(distance, 2) if distance else None
    }
    return render(request, 'maps/seller_location.html', context)