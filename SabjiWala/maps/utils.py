"""
Utility functions for the maps app
"""
import math
from typing import Tuple, Optional


def validate_coordinates(latitude: float, longitude: float) -> bool:
    """
    Validate if the given coordinates are within valid ranges.

    Args:
        latitude: Latitude value in degrees
        longitude: Longitude value in degrees

    Returns:
        bool: True if coordinates are valid, False otherwise
    """
    return -90 <= latitude <= 90 and -180 <= longitude <= 180


def haversine(lat1: float, lon1: float, lat2: float, lon2: float, unit: str = 'km') -> float:
    """
    Calculate the great circle distance between two points on the earth.

    Args:
        lat1: Latitude of first point in degrees
        lon1: Longitude of first point in degrees
        lat2: Latitude of second point in degrees
        lon2: Longitude of second point in degrees
        unit: Unit for distance ('km' for kilometers, 'm' for meters)

    Returns:
        float: Distance between the two points

    Raises:
        ValueError: If coordinates are invalid
    """
    # Validate coordinates
    if not (validate_coordinates(lat1, lon1) and validate_coordinates(lat2, lon2)):
        raise ValueError("Invalid coordinates provided")

    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

    # Earth radius
    radius = 6371 if unit == 'km' else 6371000  # km or meters

    return c * radius


def calculate_nearby_users(user_lat: float, user_lon: float, users_queryset,
                          max_distance: float = 1.0, unit: str = 'km') -> list:
    """
    Calculate nearby users within a specified distance.

    Args:
        user_lat: User's latitude
        user_lon: User's longitude
        users_queryset: Queryset of users to check
        max_distance: Maximum distance in specified unit
        unit: Unit for distance ('km' or 'm')

    Returns:
        list: List of nearby users with their distance
    """
    nearby_users = []

    for user in users_queryset:
        if user.latitude is not None and user.longitude is not None:
            try:
                distance = haversine(user_lat, user_lon, user.latitude, user.longitude, unit)
                if distance <= max_distance:
                    user_data = {
                        "id": user.id,
                        "name": user.full_name,
                        "phone": user.phone,
                        "lat": user.latitude,
                        "lng": user.longitude,
                        "distance": round(distance, 2)
                    }

                    # Add profile photo if available
                    if hasattr(user, 'profile_photo') and user.profile_photo:
                        user_data["photo"] = user.profile_photo.url

                    nearby_users.append(user_data)
            except ValueError:
                # Skip users with invalid coordinates
                continue

    return nearby_users
