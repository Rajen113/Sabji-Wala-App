# Sabji Wala App

A Django-based marketplace application that connects vegetable sellers with customers, featuring location-based services, real-time notifications, and secure payment processing.

## 📋 Overview

Sabji Wala (सब्जी वाला) is a comprehensive vegetable marketplace platform built with Django that allows customers to find and purchase fresh vegetables from nearby sellers. The application includes features for user management, product listings, location-based seller discovery, payment processing, and real-time notifications.

## 🏗️ Architecture

### Core Components

- **Account App**: User management system with support for customers, sellers, and administrators
- **Product App**: Vegetable/product management with pricing and inventory
- **Maps App**: Location-based services for finding nearby sellers
- **Payment App**: Stripe integration for secure payment processing
- **Notifications**: Real-time notifications using django-notifications-hq

### Technology Stack

- **Backend**: Django 4.2.24
- **Database**: PostgreSQL
- **Real-time**: Django Channels with Redis
- **Payments**: Stripe API
- **Image Processing**: Pillow
- **Notifications**: django-notifications-hq

## 🚀 Features

### User Management
- **Multi-role Authentication**: Support for Admin, Customer, and Seller roles
- **Custom User Model**: Extended user model with location coordinates and verification status
- **Profile Management**: User profiles with photos and verification documents
- **Email Notifications**: Automated email system for user verification

### Product Management
- **Vegetable Listings**: Sellers can list vegetables with prices, quantities, and images
- **Inventory Tracking**: Real-time inventory management
- **Product Categories**: Organized product listings
- **Image Uploads**: Support for product images

### Location Services
- **Nearby Sellers**: Find sellers within a specified radius
- **Interactive Maps**: Visual representation of seller locations
- **Distance Calculation**: Haversine formula for accurate distance measurement
- **Location Updates**: Real-time location tracking for sellers

### Payment System
- **Stripe Integration**: Secure payment processing
- **Webhook Support**: Real-time payment status updates
- **Transaction History**: Complete payment tracking

### Real-time Features
- **WebSocket Support**: Real-time notifications
- **Live Updates**: Instant updates for order status
- **Push Notifications**: Browser notifications for important events

## 📁 Project Structure

```
SabjiWala/
├── account/                 # User management
│   ├── models.py           # Custom user model, user types
│   ├── views.py            # Authentication, profiles
│   ├── forms.py            # User registration forms
│   ├── urls.py             # Account routing
│   └── templates/account/  # User interface templates
├── product/                # Product management
│   ├── models.py           # Vegetable/product models
│   ├── views.py            # Product CRUD operations
│   ├── forms.py            # Product forms
│   ├── urls.py             # Product routing
│   └── templates/product/  # Product templates
├── maps/                   # Location services
│   ├── models.py           # Location models
│   ├── views.py            # Map views, nearby search
│   ├── utils.py            # Distance calculations
│   ├── urls.py             # Maps routing
│   └── templates/maps/     # Map templates
├── payment/                # Payment processing
│   ├── models.py           # Payment models
│   ├── views.py            # Stripe integration
│   ├── urls.py             # Payment routing
│   └── templates/payment/  # Payment templates
├── SabjiWala/              # Main project settings
│   ├── settings.py         # Django configuration
│   ├── urls.py             # Main URL routing
│   └── asgi.py/wsgi.py     # ASGI/WSGI configuration
├── media/                  # User uploaded files
├── requirements.txt        # Python dependencies
└── manage.py              # Django management script
```

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- PostgreSQL
- Redis (for real-time features)
- Stripe account (for payments)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd SabjiWala
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**
   Create a `.env` file in the root directory:
   ```env
   # Database Configuration
   DB_ENGINE=django.db.backends.postgresql
   DB_NAME=SabjiWala
   DB_USER=your_db_user
   DB_PASSWORD=your_db_password
   DB_HOST=localhost
   DB_PORT=5432

   # Django Configuration
   SECRET_KEY=your-secret-key-here
   DEBUG=True

   # Email Configuration
   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   EMAIL_HOST=smtp.gmail.com
   EMAIL_USE_TLS=True
   EMAIL_PORT=587
   EMAIL_HOST_USER=your-email@gmail.com
   EMAIL_HOST_PASSWORD=your-app-password

   # Stripe Configuration
   STRIPE_PUBLISHABLE_KEY=pk_test_your_publishable_key
   STRIPE_SECRET_KEY=sk_test_your_secret_key
   STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret
   ```

5. **Database Setup**
   ```bash
   createdb SabjiWala
   python manage.py migrate
   ```

6. **Create Superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run Development Server**
   ```bash
   python manage.py runserver
   ```

8. **Redis Setup (for real-time features)**
   ```bash
   # Install and start Redis
   sudo apt-get install redis-server  # Ubuntu/Debian
   redis-server
   ```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | Required |
| `DEBUG` | Enable debug mode | False |
| `DB_*` | Database configuration | PostgreSQL defaults |
| `EMAIL_*` | Email server configuration | Required for notifications |
| `STRIPE_*` | Stripe payment configuration | Required for payments |

### Key Settings

- **Custom User Model**: `account.CustomUser`
- **Media Files**: Uploaded to `media/` directory
- **Static Files**: Served from `static/` directory
- **Authentication**: Email-based authentication
- **File Uploads**: Support for images and documents

## 📊 Database Schema

### User Model (`account.CustomUser`)
- **user_type**: Admin/Customer/Seller roles
- **full_name**: User's complete name
- **email**: Unique email address (case-insensitive)
- **phone**: Unique phone number
- **latitude/longitude**: Location coordinates
- **government_id**: Seller verification document
- **profile_photo**: User profile picture
- **live_selfie**: Seller verification selfie
- **is_verified**: Seller verification status

### Product Model (`product.Sabji`)
- **user**: Foreign key to seller
- **sabji_name**: Vegetable name
- **price**: Price per unit
- **quantity**: Available quantity
- **product_img**: Product image
- **created_at/updated_at**: Timestamps

## 🔗 API Endpoints

### Account URLs
- `/` - Home page
- `/login/` - User login
- `/register/customer/` - Customer registration
- `/register/seller/` - Seller registration
- `/profile/` - User profile management
- `/dashboard/` - User dashboard (role-based)

### Product URLs
- `/product/list/` - Product listings
- `/product/add/` - Add new product (sellers)
- `/product/update/<id>/` - Update product
- `/product/delete/<id>/` - Delete product

### Maps URLs
- `/maps/nearby/` - Find nearby sellers
- `/maps/update-location/` - Update seller location
- `/maps/all-sellers/` - View all sellers on map

### Payment URLs
- `/payment/process/` - Process payments
- `/payment/webhook/` - Stripe webhook handler

## 🎨 User Interface

### Templates Structure
- **Base Template**: `account/base.html` - Common layout
- **Authentication**: Login, registration, password reset
- **Dashboards**: Separate dashboards for customers and sellers
- **Product Views**: Product listings, details, forms
- **Maps**: Interactive maps with seller locations
- **Payment**: Payment forms and confirmations

### Key Features
- **Responsive Design**: Mobile-friendly interface
- **Role-based Access**: Different interfaces for customers/sellers
- **Interactive Maps**: Google Maps integration
- **File Uploads**: Drag-and-drop image uploads
- **Real-time Updates**: Live notifications and updates

## 🔐 Security Features

- **CSRF Protection**: All forms protected against CSRF attacks
- **Environment Variables**: Sensitive data stored in environment variables
- **File Upload Validation**: Secure file upload handling
- **User Verification**: Seller verification process
- **Secure Payments**: Stripe PCI-compliant payment processing

## 🧪 Testing

### Running Tests
```bash
python manage.py test
```

### Test Coverage
- **Account App**: User authentication and authorization
- **Product App**: Product CRUD operations
- **Maps App**: Location-based functionality
- **Payment App**: Payment processing

## 🚀 Deployment

### Production Checklist
- [ ] Set `DEBUG=False`
- [ ] Configure production database
- [ ] Set up static files serving
- [ ] Configure Redis for production
- [ ] Set up SSL/HTTPS
- [ ] Configure email service
- [ ] Set up monitoring and logging
- [ ] Configure backup strategy

### Recommended Hosting
- **Heroku**: Easy Django deployment
- **DigitalOcean**: Full control over infrastructure
- **AWS**: Scalable cloud hosting
- **PythonAnywhere**: Simple Django hosting

## 📝 Development Notes

### Code Quality
- **PEP 8**: Python style guidelines followed
- **Django Best Practices**: Following Django conventions
- **Security**: OWASP guidelines implemented
- **Performance**: Optimized queries and caching

### Known Issues
- Refer to `TODO.md` for current issues and improvements

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Support

For support and questions:
- Create an issue on GitHub
- Contact the development team
- Check the documentation

## 📈 Future Enhancements

- **Mobile App**: React Native mobile application
- **Advanced Analytics**: Sales and user analytics
- **Multi-language Support**: Internationalization
- **Advanced Search**: Product search and filtering
- **Review System**: Customer reviews and ratings
- **Inventory Management**: Advanced inventory tracking
- **Delivery Integration**: Third-party delivery services

---

**Built with ❤️ using Django**
