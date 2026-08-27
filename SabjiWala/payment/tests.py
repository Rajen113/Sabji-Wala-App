from django.test import TestCase

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from unittest.mock import patch

from .models import Payment

User = get_user_model()

class PaymentModelTest(TestCase):
    def setUp(self):
        self.user_data = {
            'email': 'test@example.com',
            'full_name': 'Test User',
            'password': 'testpass123',
            'phone': '+919999999999',
            'user_type': 'customer',
        }
        self.user = User.objects.create_user(**self.user_data)

    def test_payment_creation(self):
        payment = Payment.objects.create(
            user=self.user,
            stripe_payment_id='pi_test',
            amount=200,  # ₹2
            status='Paid',
        )
        self.assertEqual(payment.user.email, 'test@example.com')
        self.assertEqual(payment.amount, 200)
        self.assertEqual(payment.status, 'Paid')

    def test_payment_str(self):
        payment = Payment.objects.create(
            user=self.user,
            stripe_payment_id='pi_test',
            amount=200,
            status='Paid',
        )
        expected = f"{self.user} - 200 - Paid"
        self.assertEqual(str(payment), expected)

    def test_unique_stripe_id(self):
        payment_id = 'pi_unique'
        Payment.objects.create(
            user=self.user,
            stripe_payment_id=payment_id,
            amount=5000,
            status='Paid',
        )
        with self.assertRaises(Exception):
            Payment.objects.create(
                user=self.user,
                stripe_payment_id=payment_id,
                amount=5000,
                status='Paid',
            )

class PaymentViewTest(TestCase):
    def setUp(self):
        self.user_data = {
            'email': 'test@example.com',
            'full_name': 'Test User',
            'password': 'testpass123',
            'phone': '+919999999999',
            'user_type': 'seller',
        }
        self.user = User.objects.create_user(**self.user_data)

    @patch('payment.views.settings.STRIPE_PUBLISHABLE_KEY', 'pk_test_mock')
    def test_payment_page_anonymous(self):
        response = self.client.get('/payment/')
        self.assertEqual(response.status_code, 302)  # redirect to login
        self.assertIn('/login/', response.url)

    @patch('payment.views.settings.STRIPE_PUBLISHABLE_KEY', 'pk_test_mock')
    def test_payment_page_authenticated(self):
        self.client.force_login(self.user)
        with patch('payment.views.get_plan_prices_for_user_type', return_value={'day': 10, 'month': 270, 'year': 2743}):
            response = self.client.get('/payment/')
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(response, 'payment/payment.html')
            self.assertIn('pk_test_mock', response.content.decode())
            self.assertIn('prices', response.context)

