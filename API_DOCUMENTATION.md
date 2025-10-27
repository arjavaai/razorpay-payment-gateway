# Razorpay Payment Gateway API Documentation

Version: 1.0.0

## Overview

This is a FastAPI-based payment gateway integration with Razorpay. It provides a complete solution for creating payment orders, verifying payments, checking payment status, and handling webhooks.

## Base URL

```
Development: http://localhost:8000
Production: https://your-domain.com
```

## Authentication

All payment operations require Razorpay API credentials configured via environment variables:
- `RAZORPAY_KEY_ID`: Your Razorpay Key ID (public)
- `RAZORPAY_KEY_SECRET`: Your Razorpay Key Secret (private)
- `RAZORPAY_WEBHOOK_SECRET`: Your Razorpay Webhook Secret (for webhook verification)

---

## Endpoints

### 1. Health Check (Root)

Get service health status and version information.

**Endpoint:** `GET /`

**Response:**
```json
{
  "status": "healthy",
  "service": "razorpay-payment-gateway",
  "version": "1.0.0",
  "message": "FastAPI Razorpay Payment Gateway is running"
}
```

---

### 2. Health Check (General)

Simple health check endpoint.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "service": "razorpay-payment-gateway"
}
```

---

### 3. Payment Service Health Check

Health check specifically for the payment API service.

**Endpoint:** `GET /api/v1/health`

**Response:**
```json
{
  "status": "healthy",
  "service": "payment-api"
}
```

---

### 4. Get Razorpay Key

Retrieve the Razorpay public key ID for frontend integration.

**Endpoint:** `GET /api/v1/razorpay-key`

**Response:**
```json
{
  "key_id": "rzp_test_xxxxxxxxxxxxxxxx"
}
```

**Usage:**
Use this key ID in your frontend to initialize Razorpay checkout.

---

### 5. Apply Coupon Code

Validate and apply a coupon code to calculate discount before creating an order.

**Endpoint:** `POST /api/v1/apply-coupon`

**Request Body:**
```json
{
  "coupon_code": "SUMMER30",
  "amount": 50000,
  "currency": "INR",
  "customer_email": "customer@example.com"
}
```

**Request Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| coupon_code | string | Yes | The coupon code to validate |
| amount | integer | Yes | Order amount in smallest currency unit (paise for INR) |
| currency | string | No | Currency code (default: "INR") |
| customer_email | string | No | Customer email for eligibility checks |

**Response:**
```json
{
  "valid": true,
  "coupon_code": "SUMMER30",
  "discount_amount": 15000,
  "discount_percent": 30,
  "final_amount": 35000,
  "original_amount": 50000,
  "description": "Summer Sale - 30% Off",
  "message": "Coupon applied successfully! You saved ₹150.00"
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| valid | boolean | Whether the coupon is valid |
| coupon_code | string | The validated coupon code |
| discount_amount | integer | Discount amount in paise |
| discount_percent | integer | Discount percentage (if applicable) |
| final_amount | integer | Final amount after discount in paise |
| original_amount | integer | Original amount before discount in paise |
| description | string | Human-readable coupon description |
| message | string | Success message |

**Available Test Coupons:**

| Code | Discount | Min Order | Max Discount |
|------|----------|-----------|--------------|
| WELCOME10 | 10% off | ₹100 | ₹100 |
| SAVE20 | 20% off | ₹200 | ₹200 |
| SUMMER30 | 30% off | ₹300 | ₹500 |
| FLAT500 | ₹500 off | ₹500 | N/A |
| FIRSTORDER | 15% off | ₹50 | ₹150 |

**Error Responses:**

- `400 Bad Request`: Invalid coupon or minimum amount not met
  ```json
  {
    "detail": "Invalid coupon code: INVALID"
  }
  ```
  ```json
  {
    "detail": "Minimum order amount of ₹300.00 required for this coupon"
  }
  ```

**Usage Flow:**
1. User enters coupon code
2. Call this endpoint to validate and get discount details
3. Show discount to user
4. Use the validated coupon code when creating the order

---

### 6. Create Payment Order

Create a new payment order with Razorpay. Optionally include a coupon code to apply discount.

**Endpoint:** `POST /api/v1/orders`

**Request Body (with coupon):**
```json
{
  "amount": 50000,
  "currency": "INR",
  "receipt": "order_rcptid_11",
  "notes": {
    "order_type": "premium_subscription",
    "customer_name": "John Doe"
  },
  "customer_id": "cust_123456",
  "customer_email": "customer@example.com",
  "customer_phone": "+919876543210",
  "coupon_code": "SUMMER30"
}
```

**Request Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| amount | integer | Yes | Amount in smallest currency unit (paise for INR). Must be > 0 |
| currency | string | No | Currency code (default: "INR") |
| receipt | string | No | Receipt identifier for your reference |
| notes | object | No | Key-value pairs for additional information |
| customer_id | string | No | Your internal customer identifier |
| coupon_code | string | No | Coupon code to apply discount |
| customer_email | string | No | Customer's email address |
| customer_phone | string | No | Customer's phone number |

**Response (with discount applied):**
```json
{
  "id": "order_123456789",
  "amount": 35000,
  "currency": "INR",
  "receipt": "order_rcptid_11",
  "status": "created",
  "created_at": 1698350000,
  "notes": {
    "order_type": "premium_subscription",
    "customer_name": "John Doe",
    "coupon_applied": "SUMMER30",
    "discount_amount": "15000",
    "original_amount": "50000"
  },
  "discount": {
    "code": "SUMMER30",
    "discount_amount": 15000,
    "discount_percent": 30,
    "description": "Summer Sale - 30% Off"
  },
  "original_amount": 50000
}
```

**Note:** When a coupon is applied, the `amount` field contains the final discounted amount, and the original amount is preserved in `original_amount`. The discount details are included in the `discount` object.

**Error Responses:**

- `400 Bad Request`: Invalid amount, coupon, or validation error
  ```json
  {
    "detail": "Amount must be greater than 0"
  }
  ```
  ```json
  {
    "detail": "Coupon validation failed: Invalid coupon code: INVALID"
  }
  ```

- `500 Internal Server Error`: Server error while creating order
  ```json
  {
    "detail": "Internal server error"
  }
  ```

---

### 7. Verify Payment

Verify the payment signature received from Razorpay after successful payment.

**Endpoint:** `POST /api/v1/verify`

**Request Body:**
```json
{
  "razorpay_order_id": "order_123456789",
  "razorpay_payment_id": "pay_987654321",
  "razorpay_signature": "signature_hash_string"
}
```

**Request Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| razorpay_order_id | string | Yes | The order ID returned when creating the order |
| razorpay_payment_id | string | Yes | The payment ID from Razorpay |
| razorpay_signature | string | Yes | The signature hash from Razorpay |

**Response:**
```json
{
  "verified": true,
  "payment_id": "pay_987654321",
  "order_id": "order_123456789",
  "status": "captured",
  "message": "Payment verified successfully"
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| verified | boolean | Whether the signature verification succeeded |
| payment_id | string | The verified payment ID |
| order_id | string | The verified order ID |
| status | string | Payment status (created, authorized, captured, refunded, failed) |
| message | string | Human-readable message about verification result |

**Error Responses:**

- `500 Internal Server Error`: Verification failed
  ```json
  {
    "detail": "Payment verification failed"
  }
  ```

---

### 8. Get Payment Status

Retrieve the current status and details of a payment by its payment ID.

**Endpoint:** `GET /api/v1/status/{payment_id}`

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| payment_id | string | Yes | The Razorpay payment ID |

**Example Request:**
```
GET /api/v1/status/pay_987654321
```

**Response:**
```json
{
  "payment_id": "pay_987654321",
  "order_id": "order_123456789",
  "status": "captured",
  "amount": 50000,
  "currency": "INR",
  "method": "card",
  "description": "Payment for order #12345",
  "created_at": 1698350000,
  "notes": {
    "order_type": "premium_subscription"
  }
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| payment_id | string | The payment ID |
| order_id | string | Associated order ID |
| status | string | Payment status (created, authorized, captured, refunded, failed) |
| amount | integer | Amount in smallest currency unit |
| currency | string | Currency code |
| method | string | Payment method used (card, netbanking, upi, etc.) |
| description | string | Payment description |
| created_at | integer | Unix timestamp of payment creation |
| notes | object | Additional metadata |

**Error Responses:**

- `404 Not Found`: Payment not found
  ```json
  {
    "detail": "Payment not found or error retrieving status"
  }
  ```

---

### 9. Handle Webhook

Process webhook notifications from Razorpay for payment events.

**Endpoint:** `POST /api/v1/webhook`

**Headers Required:**

| Header | Description |
|--------|-------------|
| X-Razorpay-Signature | Webhook signature for verification |

**Request Body:**

The webhook payload varies by event type. Example for payment.captured:

```json
{
  "event": "payment.captured",
  "payload": {
    "payment": {
      "entity": {
        "id": "pay_987654321",
        "order_id": "order_123456789",
        "amount": 50000,
        "currency": "INR",
        "status": "captured",
        "method": "card",
        "created_at": 1698350000
      }
    }
  }
}
```

**Supported Webhook Events:**

- `payment.authorized`: Payment has been authorized
- `payment.captured`: Payment has been captured
- `payment.failed`: Payment has failed
- `order.paid`: Order has been paid

**Response:**
```json
{
  "event": "payment.captured",
  "processed": true,
  "message": "Webhook processed successfully"
}
```

**Error Responses:**

- `400 Bad Request`: Missing or invalid signature
  ```json
  {
    "detail": "Missing webhook signature"
  }
  ```
  ```json
  {
    "detail": "Invalid webhook signature"
  }
  ```

- `500 Internal Server Error`: Processing error
  ```json
  {
    "detail": "Webhook processing failed"
  }
  ```

**Important:**
- Configure the webhook URL in your Razorpay dashboard: `https://your-domain.com/api/v1/webhook`
- The signature verification ensures webhooks are genuinely from Razorpay
- Store webhook events for audit trails and debugging

---

## Integration Guide

### Frontend Integration Example (with Coupon Support)

```javascript
// 1. Get Razorpay key
const keyResponse = await fetch('/api/v1/razorpay-key');
const { key_id } = await keyResponse.json();

// 2. Apply coupon (optional)
let couponCode = null;
if (userEnteredCoupon) {
  const couponResponse = await fetch('/api/v1/apply-coupon', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      coupon_code: userEnteredCoupon,
      amount: 50000,
      currency: 'INR',
      customer_email: 'customer@example.com'
    })
  });
  
  if (couponResponse.ok) {
    const couponResult = await couponResponse.json();
    console.log(`Discount: ₹${couponResult.discount_amount / 100}`);
    console.log(`Final amount: ₹${couponResult.final_amount / 100}`);
    couponCode = couponResult.coupon_code;
  }
}

// 3. Create an order (with optional coupon)
const orderData = {
  amount: 50000, // ₹500 (in paise)
  currency: 'INR',
  receipt: 'order_rcpt_001',
  customer_email: 'customer@example.com'
};

if (couponCode) {
  orderData.coupon_code = couponCode;
}

const orderResponse = await fetch('/api/v1/orders', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(orderData)
});
const order = await orderResponse.json();

// 4. Initialize Razorpay checkout
const options = {
  key: key_id,
  amount: order.amount, // Will be discounted if coupon was applied
  currency: order.currency,
  order_id: order.id,
  handler: async function(response) {
    // 5. Verify payment on backend
    const verifyResponse = await fetch('/api/v1/verify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        razorpay_order_id: response.razorpay_order_id,
        razorpay_payment_id: response.razorpay_payment_id,
        razorpay_signature: response.razorpay_signature
      })
    });
    
    const result = await verifyResponse.json();
    if (result.verified) {
      if (order.discount) {
        console.log(`Payment successful! Saved ₹${order.discount.discount_amount / 100}`);
      } else {
        console.log('Payment successful!');
      }
    }
  }
};

const rzp = new Razorpay(options);
rzp.open();
```

### Backend Integration Example (Python with Coupon Support)

```python
import httpx

API_BASE_URL = "https://your-domain.com/api/v1"

async def apply_coupon(coupon_code: str, amount: int, customer_email: str = None):
    """Validate and apply a coupon code"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE_URL}/apply-coupon",
            json={
                "coupon_code": coupon_code,
                "amount": amount,
                "currency": "INR",
                "customer_email": customer_email
            }
        )
        if response.status_code == 200:
            return response.json()
        else:
            raise ValueError(f"Invalid coupon: {response.json().get('detail')}")

async def create_payment_order(amount: int, customer_email: str, coupon_code: str = None):
    """Create a payment order with optional coupon"""
    async with httpx.AsyncClient() as client:
        order_data = {
            "amount": amount,
            "currency": "INR",
            "customer_email": customer_email
        }
        
        if coupon_code:
            order_data["coupon_code"] = coupon_code
        
        response = await client.post(
            f"{API_BASE_URL}/orders",
            json=order_data
        )
        return response.json()

async def verify_payment(order_id: str, payment_id: str, signature: str):
    """Verify a payment"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE_URL}/verify",
            json={
                "razorpay_order_id": order_id,
                "razorpay_payment_id": payment_id,
                "razorpay_signature": signature
            }
        )
        return response.json()

async def get_payment_status(payment_id: str):
    """Get payment status"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_BASE_URL}/status/{payment_id}")
        return response.json()

# Example usage with coupon
async def process_payment_with_coupon():
    """Complete payment flow with coupon"""
    amount = 50000  # ₹500
    coupon = "SUMMER30"
    email = "customer@example.com"
    
    # 1. Validate coupon
    try:
        coupon_result = await apply_coupon(coupon, amount, email)
        print(f"Discount: ₹{coupon_result['discount_amount'] / 100}")
        print(f"Final: ₹{coupon_result['final_amount'] / 100}")
    except ValueError as e:
        print(f"Coupon error: {e}")
        coupon = None
    
    # 2. Create order
    order = await create_payment_order(amount, email, coupon)
    print(f"Order created: {order['id']}")
    
    if order.get('discount'):
        print(f"Discount applied: {order['discount']['description']}")
    
    return order
```

### cURL Examples

**Apply Coupon:**
```bash
curl -X POST https://your-domain.com/api/v1/apply-coupon \
  -H "Content-Type: application/json" \
  -d '{
    "coupon_code": "SUMMER30",
    "amount": 50000,
    "currency": "INR",
    "customer_email": "customer@example.com"
  }'
```

**Create Order (with coupon):**
```bash
curl -X POST https://your-domain.com/api/v1/orders \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 50000,
    "currency": "INR",
    "receipt": "order_001",
    "customer_email": "customer@example.com",
    "coupon_code": "SUMMER30"
  }'
```

**Verify Payment:**
```bash
curl -X POST https://your-domain.com/api/v1/verify \
  -H "Content-Type: application/json" \
  -d '{
    "razorpay_order_id": "order_123456789",
    "razorpay_payment_id": "pay_987654321",
    "razorpay_signature": "signature_string"
  }'
```

**Get Payment Status:**
```bash
curl https://your-domain.com/api/v1/status/pay_987654321
```

---

## Environment Variables

Configure these environment variables in your deployment:

| Variable | Required | Description |
|----------|----------|-------------|
| RAZORPAY_KEY_ID | Yes | Your Razorpay Key ID (get from Razorpay Dashboard) |
| RAZORPAY_KEY_SECRET | Yes | Your Razorpay Key Secret (keep this private) |
| RAZORPAY_WEBHOOK_SECRET | Yes | Webhook secret for signature verification |
| DEFAULT_CURRENCY | No | Default currency (default: "INR") |
| DEBUG | No | Enable debug mode (default: "False") |
| LOG_LEVEL | No | Logging level (default: "INFO") |

---

## Payment Status Values

| Status | Description |
|--------|-------------|
| created | Order has been created but payment not initiated |
| authorized | Payment authorized but not captured |
| captured | Payment successfully captured |
| refunded | Payment has been refunded |
| failed | Payment failed |

---

## Error Handling

All endpoints follow standard HTTP status codes:

- `200 OK`: Request successful
- `400 Bad Request`: Invalid request parameters
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server-side error

Error responses include a `detail` field with a description of the error.

---

## Rate Limiting

Consider implementing rate limiting on your reverse proxy or application level to prevent abuse, especially on the order creation endpoint.

---

## Security Best Practices

1. **Never expose your `RAZORPAY_KEY_SECRET`** - Keep it server-side only
2. **Always verify payment signatures** before confirming orders
3. **Validate webhook signatures** to ensure they're from Razorpay
4. **Use HTTPS** in production
5. **Implement CORS** properly if frontend is on different domain
6. **Log all payment transactions** for audit trails
7. **Handle webhook retries** - Razorpay may send the same webhook multiple times

---

## Testing

### Test Mode

Razorpay provides test credentials for development:
- Use test API keys (starting with `rzp_test_`)
- Test cards and payment methods available in Razorpay docs
- No real money is charged in test mode

### Test Card Details

| Card Number | 4111 1111 1111 1111 |
| CVV | Any 3 digits |
| Expiry | Any future date |
| Name | Any name |

---

## Support

For Razorpay-specific questions, refer to:
- [Razorpay Documentation](https://razorpay.com/docs/)
- [Razorpay API Reference](https://razorpay.com/docs/api/)

---

## Coupon Management

### Available Coupons (Test Mode)

The system includes these pre-configured test coupons:

| Code | Type | Discount | Min Order | Max Discount | Description |
|------|------|----------|-----------|--------------|-------------|
| WELCOME10 | Percentage | 10% | ₹100 | ₹100 | Welcome Offer - 10% Off |
| SAVE20 | Percentage | 20% | ₹200 | ₹200 | Save Big - 20% Off |
| SUMMER30 | Percentage | 30% | ₹300 | ₹500 | Summer Sale - 30% Off |
| FLAT500 | Fixed | ₹500 | ₹500 | N/A | Flat ₹500 Off |
| FIRSTORDER | Percentage | 15% | ₹50 | ₹150 | First Order - 15% Off |

### Implementing Custom Coupons

To add your own coupons in production, modify the `AVAILABLE_COUPONS` dictionary in `app/services/razorpay_service.py`:

```python
AVAILABLE_COUPONS = {
    "YOUR_CODE": {
        "discount_percent": 25,  # For percentage-based
        # OR
        "discount_amount": 100000,  # For fixed amount (in paise)
        
        "max_discount": 50000,  # Optional: max discount cap
        "min_order": 20000,     # Minimum order value
        "description": "Your Custom Offer"
    }
}
```

For production systems, consider storing coupons in a database with:
- Expiration dates
- Usage limits per customer
- Total usage caps
- Customer eligibility rules
- Category/product restrictions

---

## Changelog

### Version 1.1.0 (Latest)
- Added coupon/discount code functionality
- New endpoint: POST /api/v1/apply-coupon for validating coupons
- Updated order creation to support coupon codes
- Enhanced order response with discount details
- Added 5 test coupon codes for development
- Updated frontend with coupon input UI
- Improved documentation with coupon examples

### Version 1.0.0
- Initial release
- Create payment orders
- Verify payment signatures
- Get payment status
- Handle Razorpay webhooks
- Health check endpoints
