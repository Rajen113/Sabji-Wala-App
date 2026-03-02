# Sabji Wala Development Guide

Comprehensive guide for developers working on the Sabji Wala Django application, including setup, architecture, coding standards, and contribution guidelines.

## 📋 Table of Contents

- [Development Setup](#development-setup)
- [Project Architecture](#project-architecture)
- [Coding Standards](#coding-standards)
- [Database Design](#database-design)
- [API Development](#api-development)
- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)

## 🛠️ Development Setup

### Prerequisites

**Required Software:**
- Python 3.8+
- PostgreSQL 12+
- Redis 6+
- Git
- Virtual Environment Tool

**Recommended Tools:**
- PyCharm Professional / VS Code
- PostgreSQL GUI Tool (pgAdmin/DBeaver)
- Redis Desktop Manager
- Postman (for API testing)

### Environment Setup

#### 1. Clone Repository
```bash
git clone <repository-url>
cd SabjiWala
```

#### 2. Create Virtual Environment
```bash
# Using venv (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Using virtualenv
pip install virtualenv
virtualenv venv
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt

# Install development dependencies
pip install black flake8 isort pytest pytest-django coverage
```

#### 4. Environment Configuration
```bash
# Create .env file
cp .env.example .env

# Edit .env with development settings
nano .env
```

**Development .env Example:**
```env
# Development Settings
SECRET_KEY=dev-secret-key-change-in-production
DEBUG=True
DB_ENGINE=django.db.backends.postgresql
DB_NAME=sabjiwala_dev
DB_USER=your_dev_user
DB_PASSWORD=your_dev_password
DB_HOST=localhost
DB_PORT=5432

# Email (for development)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=localhost
EMAIL_PORT=587
EMAIL_USE_TLS=False

# Stripe (use test keys)
STRIPE_PUBLISHABLE_KEY=pk_test_your_test_key
STRIPE_SECRET_KEY=sk_test_your_test_key
STRIPE_WEBHOOK_SECRET=whsec_your_test_webhook_secret

# Development URLs
ALLOWED_HOSTS=localhost,127.0.0.1
```

#### 5. Database Setup
```bash
# Create development database
createdb sabjiwala_dev

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load sample data (if available)
python manage.py loaddata sample_data.json
```

#### 6. Start Development Server
```bash
# Start Django server
python manage.py runserver

# Start Redis (if not already running)
redis-server

# Start Celery worker (for background tasks)
celery -A SabjiWala worker -l info
```

### Development Tools Setup

#### VS Code Configuration
```json
{
    "python.defaultInterpreterPath": "./venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.linting.pylintEnabled": false,
    "python.formatting.provider": "black",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
        "source.organizeImports": true
    }
}
```

#### Pre-commit Hooks
```bash
# Install pre-commit
pip install pre-commit
pre-commit install

# Create .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files

  - repo: https://github.com/psf/black
    rev: 22.10.0
    hooks:
      - id: black

  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
```

## 🏗️ Project Architecture

### Application Structure

```
SabjiWala/
├── account/                 # User management app
│   ├── models.py           # User, Customer, Seller models
│   ├── views.py            # Authentication, profiles
│   ├── forms.py            # User forms
│   ├── admin.py            # Admin interface
│   ├── urls.py             # URL routing
│   ├── tests.py            # Tests
│   └── templates/account/  # Templates
├── product/                # Product management app
│   ├── models.py           # Product models
│   ├── views.py            # Product views
│   ├── forms.py            # Product forms
│   └── templates/product/  # Templates
├── maps/                   # Location services app
│   ├── models.py           # Location models
│   ├── views.py            # Map views
│   ├── utils.py            # Helper functions
│   └── templates/maps/     # Templates
├── payment/                # Payment processing app
│   ├── models.py           # Payment models
│   ├── views.py            # Stripe integration
│   └── templates/payment/  # Templates
├── SabjiWala/              # Main project settings
│   ├── settings/           # Settings files
│   ├── urls.py             # Main URLs
│   └── asgi.py/wsgi.py     # ASGI/WSGI
├── media/                  # User uploads
├── static/                 # Static files
├── templates/              # Global templates
└── docs/                   # Documentation
```

### Design Patterns Used

#### 1. Model-View-Template (MVT)
- **Models**: Data layer with business logic
- **Views**: Presentation layer handling requests
- **Templates**: HTML rendering with context data

#### 2. Custom User Model
```python
# account/models.py
class CustomUser(AbstractBaseUser, PermissionsMixin):
    user_type = models.CharField(choices=USER_TYPES)
    # Custom fields for different user types
```

#### 3. Service Layer Pattern
```python
# maps/utils.py
def calculate_distance(lat1, lon1, lat2, lon2):
    # Distance calculation logic
    pass

def find_nearby_sellers(user_location, radius):
    # Business logic for finding sellers
    pass
```

#### 4. Factory Pattern for User Creation
```python
# account/models.py
class CustomUserManager(BaseUserManager):
    def create_user(self, email, full_name, phone, **extra_fields):
        # User creation logic
        pass

    def create_superuser(self, email, full_name, phone, **extra_fields):
        # Superuser creation logic
        pass
```

### Key Components

#### Authentication System
- Custom user model with role-based access
- JWT tokens for API authentication
- Session-based auth for web interface
- Social login integration ready

#### Database Design
- PostgreSQL with proper indexing
- Foreign key relationships
- Constraints for data integrity
- Migration management

#### File Handling
- Django's file storage system
- Image processing with Pillow
- Secure file upload handling
- CDN integration ready

## 📝 Coding Standards

### Python Standards

#### PEP 8 Compliance
```python
# Good
def calculate_total_price(price, quantity):
    return price * quantity

# Bad
def calculateTotalPrice(price,quantity):
    return price*quantity
```

#### Import Organization
```python
# Standard library imports
import os
from datetime import datetime

# Third-party imports
from django.db import models
from django.contrib.auth.models import AbstractBaseUser

# Local imports
from .models import CustomUser
```

#### Docstrings
```python
def create_product(user, product_data):
    """
    Create a new product for the given user.

    Args:
        user (CustomUser): The seller creating the product
        product_data (dict): Product information

    Returns:
        Product: The created product instance

    Raises:
        ValidationError: If product data is invalid
    """
    pass
```

### Django Best Practices

#### Model Design
```python
class Product(models.Model):
    """Product model with proper field definitions."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='products'
    )
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
        ]
```

#### View Patterns
```python
class ProductListView(LoginRequiredMixin, ListView):
    """List view with proper mixin usage."""

    model = Product
    context_object_name = 'products'
    paginate_by = 20

    def get_queryset(self):
        return Product.objects.filter(
            user=self.request.user
        ).select_related('user')
```

#### Form Handling
```python
class ProductForm(forms.ModelForm):
    """Form with proper validation."""

    class Meta:
        model = Product
        fields = ['name', 'price', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_price(self):
        price = self.cleaned_data['price']
        if price <= 0:
            raise forms.ValidationError('Price must be positive')
        return price
```

### Frontend Standards

#### Template Structure
```html
<!-- base.html -->
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
    {% block head %}
    <title>{% block title %}Sabji Wala{% endblock %}</title>
    {% endblock %}
</head>
<body>
    {% include 'includes/navbar.html' %}
    <main>
        {% block content %}{% endblock %}
    </main>
    {% include 'includes/footer.html' %}
</body>
</html>
```

#### CSS Organization
```css
/* styles.css */
.product-card {
    border: 1px solid #ddd;
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 16px;
}

.product-card__title {
    font-size: 18px;
    font-weight: bold;
    color: #333;
}

.product-card__price {
    color: #28a745;
    font-size: 16px;
}
```

#### JavaScript Best Practices
```javascript
// static/js/main.js
document.addEventListener('DOMContentLoaded', function() {
    // Use modern JavaScript features
    const buttons = document.querySelectorAll('.btn');

    buttons.forEach(button => {
        button.addEventListener('click', handleClick);
    });

    function handleClick(event) {
        event.preventDefault();
        // Handle click logic
    }
});
```

## 🗄️ Database Design

### Entity Relationship Diagram

#### Core Entities
- **User**: Base user entity with roles
- **Customer**: Customer-specific attributes
- **Seller**: Seller-specific attributes
- **Product**: Items for sale
- **Order**: Purchase transactions
- **Location**: Geographic coordinates

#### Relationships
```sql
-- Users can have multiple products (one-to-many)
-- Users can place multiple orders (one-to-many)
-- Orders contain multiple products (many-to-many)
-- Sellers have locations (one-to-one)
-- Products belong to categories (many-to-one)
```

### Migration Strategy

#### Creating Migrations
```bash
# Create migration for model changes
python manage.py makemigrations account

# Review migration SQL
python manage.py sqlmigrate account 0001

# Apply migrations
python manage.py migrate
```

#### Migration Best Practices
```python
# account/migrations/0002_add_user_fields.py
class Migration(migrations.Migration):
    dependencies = [
        ('account', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='customuser',
            name='phone',
            field=models.CharField(max_length=15, unique=True),
        ),
        migrations.AddField(
            model_name='customuser',
            name='is_verified',
            field=models.BooleanField(default=False),
        ),
    ]
```

### Query Optimization

#### Select Related
```python
# Use select_related for foreign key relationships
products = Product.objects.select_related('user').all()

# Use prefetch_related for many-to-many relationships
orders = Order.objects.prefetch_related('products').all()
```

#### Database Indexes
```python
class Product(models.Model):
    class Meta:
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['price']),
            models.Index(fields=['name']),
        ]
```

## 🔌 API Development

### REST API Design

#### URL Patterns
```python
# product/urls.py
urlpatterns = [
    path('api/products/', ProductListAPIView.as_view(), name='product-list'),
    path('api/products/<int:pk>/', ProductDetailAPIView.as_view(), name='product-detail'),
    path('api/products/create/', ProductCreateAPIView.as_view(), name='product-create'),
]
```

#### API Views
```python
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

class ProductListAPIView(generics.ListAPIView):
    """List all products with filtering."""

    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Product.objects.all()
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        return queryset
```

#### Serializers
```python
from rest_framework import serializers

class ProductSerializer(serializers.ModelSerializer):
    """Product serializer with validation."""

    class Meta:
        model = Product
        fields = ['id', 'name', 'price', 'description', 'image']

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError('Price must be positive')
        return value
```

### WebSocket Implementation

#### Consumer Example
```python
# consumers.py
from channels.generic.websocket import AsyncWebsocketConsumer
import json

class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope['user']
        if self.user.is_anonymous:
            await self.close()
        else:
            await self.channel_layer.group_add(
                f'notifications_{self.user.id}',
                self.channel_name
            )
            await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            f'notifications_{self.user.id}',
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        # Handle incoming messages
```

## 🧪 Testing

### Test Structure

#### Unit Tests
```python
# account/tests.py
from django.test import TestCase
from django.contrib.auth import get_user_model

class UserModelTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email='test@example.com',
            full_name='Test User',
            phone='1234567890'
        )

    def test_user_creation(self):
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertTrue(self.user.is_active)
```

#### Integration Tests
```python
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase

class ProductAPITest(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email='seller@example.com',
            full_name='Seller User',
            phone='1234567890',
            user_type='seller'
        )
        self.client.force_authenticate(user=self.user)

    def test_product_creation(self):
        url = reverse('product-create')
        data = {
            'name': 'Test Product',
            'price': 10.00,
            'description': 'Test description'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 201)
```

#### Functional Tests
```python
from selenium import webdriver
from django.test import LiveServerTestCase

class ProductFunctionalTest(LiveServerTestCase):
    def setUp(self):
        self.browser = webdriver.Chrome()

    def tearDown(self):
        self.browser.quit()

    def test_user_can_create_product(self):
        # Test complete user workflow
        pass
```

### Running Tests

#### Basic Test Commands
```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test account

# Run specific test class
python manage.py test account.tests.UserModelTest

# Run with coverage
coverage run manage.py test
coverage report
coverage html
```

#### Test Configuration
```python
# settings.py
if DEBUG:
    INSTALLED_APPS += ['django_extensions']

# pytest configuration
# pytest.ini
[tool:pytest]
DJANGO_SETTINGS_MODULE = SabjiWala.settings
python_files = tests.py test_*.py *_tests.py
```

## 🚀 Deployment

### Development to Production

#### Environment Variables
```bash
# Production .env
SECRET_KEY=your-production-secret-key
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=postgresql://user:pass@host:port/db
REDIS_URL=redis://localhost:6379/1
```

#### Static Files
```bash
# Collect static files
python manage.py collectstatic --noinput

# Configure Nginx for static files
location /static/ {
    alias /var/www/sabjiwala/static/;
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

#### Security Settings
```python
# settings.py
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
```

### Docker Deployment

#### Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN python manage.py collectstatic --noinput

CMD ["gunicorn", "SabjiWala.wsgi:application", "--bind", "0.0.0.0:8000"]
```

#### Docker Compose
```yaml
version: '3.8'
services:
  web:
    build: .
    command: gunicorn SabjiWala.wsgi:application --bind 0.0.0.0:8000
    volumes:
      - .:/app
      - static_volume:/app/static
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis

  db:
    image: postgres:13
    environment:
      POSTGRES_DB: sabjiwala
      POSTGRES_USER: sabjiwala
      POSTGRES_PASSWORD: password

  redis:
    image: redis:6-alpine
```

## 🤝 Contributing

### Development Workflow

#### 1. Fork and Clone
```bash
git clone https://github.com/your-username/sabjiwala.git
cd sabjiwala
git checkout -b feature/your-feature-name
```

#### 2. Create Feature Branch
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b bugfix/issue-description
```

#### 3. Make Changes
```bash
# Make your changes
git add .
git commit -m "Add feature: description of changes"
```

#### 4. Push and Create PR
```bash
git push origin feature/your-feature-name
# Create Pull Request on GitHub
```

### Code Review Process

#### Review Checklist
- [ ] Code follows PEP 8 and project standards
- [ ] Tests are included and passing
- [ ] Documentation is updated
- [ ] No security vulnerabilities
- [ ] Performance impact considered
- [ ] Database migrations included (if needed)

#### Review Guidelines
- Be constructive and specific
- Test changes locally
- Consider edge cases
- Check for security issues
- Ensure backward compatibility

### Release Process

#### Version Management
```bash
# Update version in __init__.py or setup.py
# Create release branch
git checkout -b release/v1.1.0

# Update changelog
# Run tests
# Create tag
git tag -a v1.1.0 -m "Release version 1.1.0"

# Push to main
git push origin main --tags
```

#### Deployment Checklist
- [ ] All tests passing
- [ ] Database migrations ready
- [ ] Documentation updated
- [ ] Environment variables configured
- [ ] Backup strategy in place
- [ ] Rollback plan prepared

## 📚 Additional Resources

### Documentation
- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Redis Documentation](https://redis.io/documentation)

### Community
- [Django Community](https://www.djangoproject.com/community/)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/django)
- [Reddit r/django](https://www.reddit.com/r/django/)

### Tools
- [Black](https://black.readthedocs.io/) - Code formatter
- [Flake8](https://flake8.pycqa.org/) - Linter
- [Coverage.py](https://coverage.readthedocs.io/) - Coverage tool
- [Django Debug Toolbar](https://django-debug-toolbar.readthedocs.io/) - Debugging tool

---

**Happy Coding!** 🚀

*This development guide will help you contribute effectively to the Sabji Wala project. For questions or issues, please contact the development team.*
