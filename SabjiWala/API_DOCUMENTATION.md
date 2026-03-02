# Sabji Wala API Documentation

Comprehensive documentation for the Sabji Wala Django application APIs, including endpoints, request/response formats, and authentication requirements.

## 📋 Table of Contents

- [Authentication](#authentication)
- [Account Management](#account-management)
- [Product Management](#product-management)
- [Maps & Location](#maps--location)
- [Payment Processing](#payment-processing)
- [Error Handling](#error-handling)
- [Response Codes](#response-codes)

## 🔐 Authentication

The application uses Django's built-in authentication system with session-based authentication. All protected endpoints require a valid session.

### Login
- **Endpoint**: `POST /login/`
- **Description**: Authenticate user credentials
- **Request Body**:
  ```json
  {
    "username": "user@example.com",
    "password": "userpassword"
  }
  ```
- **Response**:
  ```json
  {
    "success": true,
    "user_type": "customer|seller|admin",
    "redirect_url": "/dashboard/"
  }
  ```

### Logout
- **Endpoint**: `POST /logout/`
- **Description**: End user session
- **Response**: Redirect to home page

## 👥 Account Management

### User Registration

#### Customer Registration
- **Endpoint**: `POST /register/customer/`
- **Description**: Register new customer account
- **Request Body**:
  ```json
  {
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "password1": "securepassword",
    "password2": "securepassword",
    "age": 25
  }
  ```

#### Seller Registration
- **Endpoint**: `POST /register/seller/`
- **Description**: Register new seller account
- **Request Body**:
  ```json
  {
    "full_name": "Jane Smith",
    "email": "jane@example.com",
    "phone": "+1234567891",
    "password1": "securepassword",
    "password2": "securepassword",
    "government_id": "file_upload",
    "profile_photo": "file_upload",
    "live_selfie": "file_upload"
  }
  ```

### Profile Management

#### Get Profile
- **Endpoint**: `GET /profile/`
- **Description**: Retrieve user profile information
- **Response**:
  ```json
  {
    "id": 1,
    "full_name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "user_type": "customer",
    "age": 25,
    "latitude": 40.7128,
    "longitude": -74.0060,
    "is_verified": true,
    "created_at": "2024-01-01T00:00:00Z"
  }
  ```

#### Update Profile
- **Endpoint**: `POST /profile/edit/`
- **Description**: Update user profile
- **Request Body**: Form data with updated fields

### Dashboard Access

#### Customer Dashboard
- **Endpoint**: `GET /dashboard/customer/`
- **Description**: Customer-specific dashboard
- **Features**: Product listings, nearby sellers, order history

#### Seller Dashboard
- **Endpoint**: `GET /dashboard/seller/`
- **Description**: Seller-specific dashboard
- **Features**: Product management, sales analytics, customer orders

## 🛒 Product Management

### Product Listings

#### Get All Products
- **Endpoint**: `GET /product/list/`
- **Description**: Retrieve all available products
- **Query Parameters**:
  - `page`: Page number (default: 1)
  - `search`: Search term for product names
  - `seller`: Filter by seller ID
- **Response**:
  ```json
  {
    "products": [
      {
        "id": 1,
        "sabji_name": "Tomatoes",
        "price": "50.00",
        "quantity": 100,
        "product_img": "/media/sabji_images/tomatoes.jpg",
        "seller_name": "Fresh Vegetables Co.",
        "seller_id": 1,
        "created_at": "2024-01-01T00:00:00Z"
      }
    ],
    "total_pages": 5,
    "current_page": 1
  }
  ```

#### Get Seller Products
- **Endpoint**: `GET /product/seller/list/`
- **Description**: Get products listed by current seller
- **Authentication**: Seller required

### Product CRUD Operations

#### Add Product
- **Endpoint**: `POST /product/add/`
- **Description**: Add new vegetable product
- **Authentication**: Seller required
- **Request Body**: Form data
  ```json
  {
    "sabji_name": "Potatoes",
    "price": "30.00",
    "quantity": 50,
    "product_img": "file_upload"
  }
  ```

#### Update Product
- **Endpoint**: `POST /product/update/<product_id>/`
- **Description**: Update existing product
- **Authentication**: Product owner required

#### Delete Product
- **Endpoint**: `POST /product/delete/<product_id>/`
- **Description**: Delete product
- **Authentication**: Product owner required

## 🗺️ Maps & Location

### Nearby Sellers

#### Find Nearby Sellers
- **Endpoint**: `GET /maps/nearby/`
- **Description**: Find sellers within specified radius
- **Query Parameters**:
  - `latitude`: User latitude (required)
  - `longitude`: User longitude (required)
  - `radius`: Search radius in kilometers (default: 5)
- **Response**:
  ```json
  {
    "sellers": [
      {
        "id": 1,
        "full_name": "Fresh Vegetables Co.",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "distance": 2.5,
        "products": [
          {
            "id": 1,
            "name": "Tomatoes",
            "price": "50.00"
          }
        ]
      }
    ]
  }
  ```

#### Update Seller Location
- **Endpoint**: `POST /maps/update-location/`
- **Description**: Update seller's current location
- **Authentication**: Seller required
- **Request Body**:
  ```json
  {
    "latitude": 40.7128,
    "longitude": -74.0060
  }
  ```

### Map Views

#### All Sellers Map
- **Endpoint**: `GET /maps/all-sellers/`
- **Description**: Interactive map showing all sellers

#### Seller Dashboard Map
- **Endpoint**: `GET /maps/seller-dashboard/`
- **Description**: Map view for seller dashboard
- **Authentication**: Seller required

## 💳 Payment Processing

### Payment Initiation

#### Process Payment
- **Endpoint**: `POST /payment/process/`
- **Description**: Process payment via Stripe
- **Authentication**: Required
- **Request Body**:
  ```json
  {
    "amount": 150.00,
    "currency": "inr",
    "product_ids": [1, 2, 3],
    "seller_id": 1
  }
  ```
- **Response**:
  ```json
  {
    "client_secret": "pi_xxx_secret_xxx",
    "payment_intent_id": "pi_xxx"
  }
  ```

### Webhook Handling

#### Stripe Webhook
- **Endpoint**: `POST /payment/webhook/`
- **Description**: Handle Stripe webhook events
- **Authentication**: Stripe signature verification
- **Supported Events**:
  - `payment_intent.succeeded`
  - `payment_intent.payment_failed`
  - `checkout.session.completed`

## 📱 Real-time Features

### WebSocket Connections

#### Notification Channel
- **Endpoint**: `ws://localhost:8000/ws/notifications/`
- **Description**: Real-time notifications
- **Authentication**: Session-based

### Notification Types

#### Order Notifications
- **Type**: `order_status`
- **Payload**:
  ```json
  {
    "type": "order_status",
    "order_id": 123,
    "status": "confirmed|shipped|delivered",
    "message": "Your order has been confirmed"
  }
  ```

#### Product Notifications
- **Type**: `product_update`
- **Payload**:
  ```json
  {
    "type": "product_update",
    "product_id": 456,
    "action": "price_change|stock_update",
    "message": "Price updated for Tomatoes"
  }
  ```

## 🚨 Error Handling

### Standard Error Response

All API endpoints return errors in the following format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      "field": "Specific field error"
    }
  }
}
```

### Common Error Codes

| Code | Description | HTTP Status |
|------|-------------|-------------|
| `INVALID_CREDENTIALS` | Invalid login credentials | 401 |
| `VALIDATION_ERROR` | Form validation failed | 400 |
| `PERMISSION_DENIED` | Insufficient permissions | 403 |
| `NOT_FOUND` | Resource not found | 404 |
| `DUPLICATE_ENTRY` | Resource already exists | 409 |
| `SERVER_ERROR` | Internal server error | 500 |

### Validation Errors

Form validation errors are returned with specific field information:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Please correct the errors below",
    "details": {
      "email": ["This field is required"],
      "password": ["Password must be at least 8 characters"]
    }
  }
}
```

## 📊 Response Codes

### HTTP Status Codes

| Code | Description | Usage |
|------|-------------|-------|
| 200 | OK | Successful GET requests |
| 201 | Created | Successful POST requests |
| 204 | No Content | Successful DELETE requests |
| 400 | Bad Request | Invalid request data |
| 401 | Unauthorized | Authentication required |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Resource already exists |
| 500 | Internal Server Error | Server-side error |

### Custom Status Messages

#### Success Responses
- `LOGIN_SUCCESS`: User logged in successfully
- `REGISTRATION_SUCCESS`: User registered successfully
- `PAYMENT_SUCCESS`: Payment processed successfully
- `UPDATE_SUCCESS`: Resource updated successfully

#### Error Responses
- `LOGIN_FAILED`: Invalid credentials
- `REGISTRATION_FAILED`: Registration failed
- `PAYMENT_FAILED`: Payment processing failed
- `VALIDATION_FAILED`: Form validation failed

## 🔒 Security Considerations

### Authentication Security
- Session-based authentication with secure cookies
- CSRF protection on all forms
- Secure password hashing with Django's default hasher

### File Upload Security
- File type validation for uploads
- Secure file storage in media directory
- File size limits enforced

### Payment Security
- Stripe PCI compliance
- Webhook signature verification
- Secure API key storage in environment variables

### Location Security
- Coordinate validation
- Rate limiting on location updates
- Privacy controls for location sharing

## 🧪 Testing API Endpoints

### Using cURL

#### Login Example
```bash
curl -X POST http://localhost:8000/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "user@example.com", "password": "password"}'
```

#### Get Products Example
```bash
curl -X GET "http://localhost:8000/product/list/?page=1&search=tomato" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Using Postman

1. Import the API collection
2. Set environment variables for base URL and authentication
3. Use the pre-request scripts for automatic token handling
4. Test all endpoints with different user roles

## 📝 Notes

### Rate Limiting
- API endpoints are rate-limited to prevent abuse
- Different limits apply to different endpoint types
- Rate limit headers are included in responses

### Pagination
- List endpoints support pagination
- Default page size is 20 items
- Use `page` parameter for navigation

### Filtering
- Most list endpoints support filtering
- Check individual endpoint documentation for available filters
- Use query parameters for filtering

### File Uploads
- Use `multipart/form-data` for file uploads
- Maximum file size limits apply
- Supported formats: JPG, PNG, PDF

---

**Last Updated**: January 2024
**Version**: 1.0.0
**Contact**: development@sabjiwala.com
