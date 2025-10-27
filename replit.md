# Overview

This is a FastAPI-based payment gateway integration with Razorpay, India's leading payment processor. The application provides a REST API for creating payment orders, verifying payments, and handling webhook notifications. It includes a simple web interface for testing payment flows and comprehensive API documentation. The system is designed to handle secure payment processing with proper validation, error handling, and logging throughout the payment lifecycle.

# User Preferences

Preferred communication style: Simple, everyday language.

# Recent Changes

## Coupon/Discount Code Feature Added (October 27, 2025)
- ✅ Implemented coupon code validation system with 5 test coupons
- ✅ Added new endpoint POST /api/v1/apply-coupon for validating discount codes
- ✅ Updated order creation to support optional coupon_code parameter
- ✅ Enhanced order response with discount details (original amount, discount info)
- ✅ Updated frontend UI with coupon input field and real-time discount display
- ✅ Added coupon validation logic with min order and max discount checks
- ✅ Comprehensive coupon documentation in API_DOCUMENTATION.md
- ✅ Test coupons: WELCOME10, SAVE20, SUMMER30, FLAT500, FIRSTORDER

## API Documentation Added (October 27, 2025)
- ✅ Created comprehensive API_DOCUMENTATION.md with complete endpoint reference
- ✅ Documented all 10 API endpoints with request/response examples
- ✅ Added integration guides for frontend (JavaScript), backend (Python), and cURL
- ✅ Included environment variable configuration details
- ✅ Added security best practices and testing guidelines
- ✅ Provided webhook handling documentation with event types
- ✅ Complete examples for payment flow from order creation to verification
- ✅ Updated to version 1.1.0 with coupon functionality

## Deployment Fixes (August 11, 2025)
- Updated root endpoint `/` to return JSON response for deployment health checks
- Moved web interface from `/` to `/app` endpoint to separate concerns
- Removed `if __name__ == "__main__"` block for production deployment
- Updated workflow command to use `uvicorn main:app --host 0.0.0.0 --port 5000` for proper production startup
- Root endpoint now returns: `{"status": "healthy", "service": "razorpay-payment-gateway", "version": "1.0.0", "message": "FastAPI Razorpay Payment Gateway is running"}`

## Port Conflict Resolution (August 11, 2025)
- Removed unused uvicorn import from main.py that was causing deployment issues
- Optimized logger setup to reduce startup time and avoid deployment timeouts
- Eliminated expensive logging operations during application startup
- Fixed port binding conflicts by removing manual uvicorn startup calls
- Application now successfully starts on port 5000 without conflicts

## Deployment Configuration Verified (August 11, 2025)
- ✅ Confirmed workflow uses correct command: `uvicorn main:app --host 0.0.0.0 --port 5000`
- ✅ Verified main.py contains no manual uvicorn startup calls
- ✅ Optimized logger setup prevents deployment timeouts
- ✅ Application successfully running on port 5000 with proper host binding
- ✅ All deployment fixes have been applied and verified working

## CORS Issue Resolution (August 11, 2025)
- ✅ Added CORS middleware to handle browser preflight OPTIONS requests
- ✅ Configured `allow_origins=["*"]` for development (should be restricted in production)
- ✅ Set `allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"]` to support all API methods
- ✅ Enabled `allow_credentials=True` for authenticated requests
- ✅ Fixed 405 "Method Not Allowed" errors for `/api/v1/orders` endpoint
- ✅ Verified OPTIONS requests now return 200 OK with proper CORS headers

# System Architecture

## Backend Framework
- **FastAPI**: Modern Python web framework chosen for its automatic API documentation, type validation, and async support
- **Uvicorn**: ASGI server for high-performance async request handling
- **Pydantic**: Data validation and serialization using Python type hints

## API Design
- **RESTful Architecture**: Clean REST endpoints following standard HTTP methods and status codes
- **Versioned APIs**: API endpoints prefixed with `/api/v1` for future compatibility
- **Auto-generated Documentation**: Built-in Swagger UI at `/docs` and ReDoc at `/redoc`

## Payment Processing
- **Razorpay Integration**: Direct integration with Razorpay's Python SDK for order creation and payment verification
- **Signature Verification**: HMAC-SHA256 signature validation for payment security
- **Webhook Support**: Infrastructure for handling Razorpay webhook notifications

## Configuration Management
- **Environment-based Config**: Uses Pydantic Settings for type-safe configuration from environment variables
- **Validation**: Built-in validation for required Razorpay credentials
- **Flexible Currency Support**: Configurable default currency with INR as default

## Error Handling & Logging
- **Structured Logging**: Comprehensive logging with configurable log levels
- **Exception Management**: Proper HTTP exception handling with meaningful error messages
- **Request Logging**: Middleware for logging all incoming requests

## Frontend Interface
- **Static File Serving**: Simple HTML interface served directly by FastAPI
- **Bootstrap UI**: Clean, responsive interface using Bootstrap 5
- **Razorpay Checkout**: Direct integration with Razorpay's checkout widget

## Security Considerations
- **Signature Verification**: All payment callbacks verified using Razorpay signatures
- **Environment Variables**: Sensitive credentials stored in environment variables
- **Input Validation**: Strict validation of all API inputs using Pydantic models

# External Dependencies

## Payment Gateway
- **Razorpay**: Primary payment processor requiring API key ID, secret, and webhook secret
- **Razorpay Python SDK**: Official SDK for API interactions

## Web Framework & Server
- **FastAPI**: Core web framework with built-in validation and documentation
- **Uvicorn**: Production ASGI server for serving the application

## Frontend Assets
- **Bootstrap 5**: CSS framework loaded from CDN for responsive UI
- **Feather Icons**: Icon library for clean iconography
- **Razorpay Checkout JS**: Official Razorpay frontend library for payment forms

## Development & Operations
- **Pydantic**: Data validation and settings management
- **Python Logging**: Built-in logging for application monitoring

## Configuration Requirements
- `RAZORPAY_KEY_ID`: Razorpay API key identifier
- `RAZORPAY_KEY_SECRET`: Razorpay API secret key
- `RAZORPAY_WEBHOOK_SECRET`: Secret for webhook signature verification
- `DEBUG`: Application debug mode flag
- `LOG_LEVEL`: Logging verbosity level
- `DEFAULT_CURRENCY`: Default currency code (defaults to INR)