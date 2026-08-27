"""
Tests for the maps app functionality
"""
# from django.test import TestCase, Client
# from django.contrib.auth import get_user_model
# from django.urls import reverse
# from .models import LocationLog
# from .utils import haversine, validate_coordinates, calculate_nearby_users
# import json

# User = get_user_model()


# class MapsUtilsTestCase(TestCase):
#     """Test cases for utility functions"""

#     def test_haversine_distance_km(self):
#         """Test haversine function with km unit"""
#         # Test with known coordinates (Delhi to Mumbai approx distance)
#         lat1, lon1 = 28.6139, 77.2090  # Delhi
#         lat2, lon2 = 19.0760, 72.8777  # Mumbai
#         distance = haversine(lat1, lon1, lat2, lon2, 'km')
#         self.assertAlmostEqual(distance, 1154, delta=10)  # Approx 1154 km

#     def test_haversine_distance_meters(self):
#         """Test haversine function with meters unit"""
#         lat1, lon1 = 28.6139, 77.2090
#         lat2, lon2 = 28.6140, 77.2091  # Very close points
#         distance = haversine(lat1, lon1, lat2, lon2, 'm')
#         self.assertLess(distance, 100)  # Should be less than 100 meters

#     def test_haversine_invalid_coordinates(self):
#         """Test haversine function with invalid coordinates"""
#         with self.assertRaises(ValueError):
#             haversine(91, 0, 0, 0)  # Invalid latitude > 90

#         with self.assertRaises(ValueError):
#             haversine(0, 0, 0, 181)  # Invalid longitude > 180

#     def test_validate_coordinates(self):
#         """Test coordinate validation function"""
#         self.assertTrue(validate_coordinates(0, 0))
#         self.assertTrue(validate_coordinates(90, 180))
#         self.assertTrue(validate_coordinates(-90, -180))
#         self.assertFalse(validate_coordinates(91, 0))
#         self.assertFalse(validate_coordinates(0, 181))

#     def test_calculate_nearby_users(self):
#         """Test nearby users calculation"""
#         # Create test users
#         user1 = User.objects.create(
#             email='user1@test.com',
#             full_name='User 1',
#             phone='1234567890',
#             user_type='customer',
#             latitude=28.6139,
#             longitude=77.2090
#         )

#         user2 = User.objects.create(
#             email='user2@test.com',
#             full_name='User 2',
#             phone='1234567891',
#             user_type='seller',
#             latitude=28.6140,  # Very close
#             longitude=77.2091
#         )

#         user3 = User.objects.create(
#             email='user3@test.com',
#             full_name='User 3',
#             phone='1234567892',
#             user_type='seller',
#             latitude=30.0000,  # Far away
#             longitude=78.0000
#         )

#         # Test nearby users within 1km
#         nearby = calculate_nearby_users(
#             28.6139, 77.2090,
#             User.objects.filter(user_type='seller'),
#             max_distance=1.0,
#             unit='km'
#         )

#         # Should find user2 but not user3
#         self.assertEqual(len(nearby), 1)
#         self.assertEqual(nearby[0]['name'], 'User 2')


# class MapsViewsTestCase(TestCase):
#     """Test cases for maps views"""

#     def setUp(self):
#         self.client = Client()

#         # Create a customer user with location
#         self.customer = User.objects.create_user(
#             email='customer@example.com',
#             full_name='Customer User',
#             phone='1234567890',
#             password='password123',
#             user_type='customer',
#             latitude=28.6139,  # Delhi coordinates
#             longitude=77.2090
#         )

#         # Create seller users within 1 km
#         self.seller1 = User.objects.create_user(
#             email='seller1@example.com',
#             full_name='Seller One',
#             phone='1234567891',
#             password='password123',
#             user_type='seller',
#             is_verified=True,
#             latitude=28.6140,  # Close to customer
#             longitude=77.2091
#         )

#         self.seller2 = User.objects.create_user(
#             email='seller2@example.com',
#             full_name='Seller Two',
#             phone='1234567892',
#             password='password123',
#             user_type='seller',
#             is_verified=True,
#             latitude=28.6300,  # Farther, about 1.8 km
#             longitude=77.2150
#         )

#     def test_nearby_sellers_map_view(self):
#         """Test nearby sellers map view"""
#         self.client.login(email='customer@example.com', password='password123')
#         response = self.client.get(reverse('nearby_sellers_map'))
#         self.assertEqual(response.status_code, 200)
#         self.assertTemplateUsed(response, 'maps/nearby_sellers_map.html')

#     def test_update_location_view_success(self):
#         """Test successful location update"""
#         self.client.login(email='customer@example.com', password='password123')

#         data = {
#             'latitude': 28.7041,
#             'longitude': 77.1025
#         }

#         response = self.client.post(
#             reverse('update_location'),
#             data=json.dumps(data),
#             content_type='application/json'
#         )

#         self.assertEqual(response.status_code, 200)
#         self.assertJSONEqual(response.content, {'status': 'success', 'message': 'Location updated successfully'})

#         # Verify location was updated
#         self.customer.refresh_from_db()
#         self.assertEqual(self.customer.latitude, 28.7041)
#         self.assertEqual(self.customer.longitude, 77.1025)

#     def test_update_location_view_invalid_coordinates(self):
#         """Test location update with invalid coordinates"""
#         self.client.login(email='customer@example.com', password='password123')

#         data = {
#             'latitude': 91,  # Invalid latitude
#             'longitude': 77.1025
#         }

#         response = self.client.post(
#             reverse('update_location'),
#             data=json.dumps(data),
#             content_type='application/json'
#         )

#         self.assertEqual(response.status_code, 400)
#         self.assertJSONEqual(response.content, {'status': 'error', 'message': 'Invalid coordinates'})

#     def test_update_location_view_invalid_json(self):
#         """Test location update with invalid JSON"""
#         self.client.login(email='customer@example.com', password='password123')

#         response = self.client.post(
#             reverse('update_location'),
#             data='invalid json',
#             content_type='application/json'
#         )

#         self.assertEqual(response.status_code, 400)
#         self.assertJSONEqual(response.content, {'status': 'error', 'message': 'Invalid data format'})

#     def test_all_sellers_no_location(self):
#         """Test all_sellers view when user has no location"""
#         # Create user without location
#         user_no_location = User.objects.create_user(
#             email='nolocation@example.com',
#             full_name='No Location User',
#             phone='1234567893',
#             password='password123',
#             user_type='customer'
#         )

#         self.client.login(email='nolocation@example.com', password='password123')
#         response = self.client.get(reverse('all_sellers'))

#         self.assertEqual(response.status_code, 400)
#         self.assertJSONEqual(response.content, {'status': 'error', 'message': 'User location not set'})

#     def test_nearby_customers_as_customer(self):
#         """Test that customers cannot access nearby_customers endpoint"""
#         self.client.login(email='customer@example.com', password='password123')
#         response = self.client.get(reverse('nearby_customers'))

#         self.assertEqual(response.status_code, 403)
#         self.assertJSONEqual(response.content, {'status': 'error', 'message': 'Only sellers can access this endpoint'})

#     def test_seller_dashboard_map_view(self):
#         """Test seller dashboard map view"""
#         self.client.login(email='seller1@example.com', password='password123')
#         response = self.client.get(reverse('seller_dashboard_map'))
#         self.assertEqual(response.status_code, 200)
#         self.assertTemplateUsed(response, 'maps/seller_dashboard_map.html')
