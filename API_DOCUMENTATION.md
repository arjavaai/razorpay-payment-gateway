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

### 5. Create Payment Order

Create a new payment order with Razorpay.

**Endpoint:** `POST /api/v1/orders`

**Request Body:**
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
  "customer_phone": "+919876543210"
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
| customer_email | string | No | Customer's email address |
| customer_phone | string | No | Customer's phone number |

**Response:**
```json
{
  "id": "order_123456789",
  "amount": 50000,
  "currency": "INR",
  "receipt": "order_rcptid_11",
  "status": "created",
  "created_at": 1698350000,
  "notes": {
    "order_type": "premium_subscription",
    "customer_name": "John Doe"
  }
}
```

**Error Responses:**

- `400 Bad Request`: Invalid amount or validation error
  ```json
  {
    "detail": "Amount must be greater than 0"
  }
  ```

- `500 Internal Server Error`: Server error while creating order
  ```json
  {
    "detail": "Internal server error"
  }
  ```

---

### 6. Verify Payment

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

### 7. Get Payment Status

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

### 8. Handle Webhook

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

### Frontend Integration Example

```javascript
// 1. Get Razorpay key
const keyResponse = await fetch('/api/v1/razorpay-key');
const { key_id } = await keyResponse.json();

// 2. Create an order
const orderResponse = await fetch('/api/v1/orders', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    amount: 50000, // ₹500 (in paise)
    currency: 'INR',
    receipt: 'order_rcpt_001',
    customer_email: 'customer@example.com'
  })
});
const order = await orderResponse.json();

// 3. Initialize Razorpay checkout
const options = {
  key: key_id,
  amount: order.amount,
  currency: order.currency,
  order_id: order.id,
  handler: async function(response) {
    // 4. Verify payment on backend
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
      console.log('Payment successful!');
    }
  }
};

const rzp = new Razorpay(options);
rzp.open();
```

### Backend Integration Example (Python)

```python
import httpx

API_BASE_URL = "https://your-domain.com/api/v1"

async def create_payment_order(amount: int, customer_email: str):
    """Create a payment order"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE_URL}/orders",
            json={
                "amount": amount,
                "currency": "INR",
                "customer_email": customer_email
            }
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
```

### cURL Examples

**Create Order:**
```bash
curl -X POST https://your-domain.com/api/v1/orders \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 50000,
    "currency": "INR",
    "receipt": "order_001",
    "customer_email": "customer@example.com"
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

## Changelog

### Version 1.0.0
- Initial release
- Create payment orders
- Verify payment signatures
- Get payment status
- Handle Razorpay webhooks
- Health check endpoints
