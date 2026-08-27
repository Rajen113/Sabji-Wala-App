from django.test import TestCase, Client
from django.urls import reverse
from account.models import CustomUser
from product.models import Sabji

class AdminAccessTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = CustomUser.objects.create_superuser(
            email='admin@test.com',
            full_name='Admin User',
            phone='1234567890',
            password='adminpassword'
        )
        self.customer_user = CustomUser.objects.create_user(
            email='customer@test.com',
            full_name='Customer User',
            phone='0987654321',
            password='customerpassword',
            user_type='customer'
        )
        self.seller_user = CustomUser.objects.create_user(
            email='seller@test.com',
            full_name='Seller User',
            phone='1122334455',
            password='sellerpassword',
            user_type='seller',
            is_verified=True
        )
        self.sabji = Sabji.objects.create(
            user=self.seller_user,
            sabji_name='Potato',
            price=20.0,
            quantity=100
        )

    def test_admin_can_access_seller_list(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse('seller_list'))
        self.assertEqual(response.status_code, 200)

    def test_admin_can_access_seller_products(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse('seller_products', args=[self.seller_user.id]))
        self.assertEqual(response.status_code, 200)

    def test_admin_can_access_sabji_list(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse('seller_sabji_list'))
        self.assertEqual(response.status_code, 200)

    def test_admin_can_access_add_sabji(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse('add_sabji'))
        self.assertEqual(response.status_code, 200)

    def test_admin_can_update_sabji(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse('update_sabji', args=[self.sabji.id]))
        self.assertEqual(response.status_code, 200)

    def test_admin_can_delete_sabji(self):
        self.client.force_login(self.admin_user)
        response = self.client.post(reverse('delete_sabji', args=[self.sabji.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Sabji.objects.filter(id=self.sabji.id).exists())
