"""
Payment API endpoints
"""

import logging
import json
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import JSONResponse

from app.models import (
    CreateOrderRequest,
    OrderResponse,
    VerifyPaymentRequest,
    PaymentVerificationResponse,
    PaymentStatusResponse,
    WebhookResponse,
    ErrorResponse,
    ApplyCouponRequest,
    ApplyCouponResponse
)
from app.services.razorpay_service import razorpay_service

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/orders", response_model=OrderResponse)
async def create_order(order_request: CreateOrderRequest):
    """
    Create a new payment order
    
    This endpoint creates a new payment order with Razorpay.
    The order can then be used to initiate payment from the frontend.
    """
    try:
        logger.info(f"Creating order for amount: {order_request.amount} {order_request.currency}")
        order = await razorpay_service.create_order(order_request)
        return order
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        logger.error(f"Runtime error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/apply-coupon", response_model=ApplyCouponResponse)
async def apply_coupon(coupon_request: ApplyCouponRequest):
    """
    Validate and apply coupon code
    
    This endpoint validates a coupon code and calculates the discount.
    Call this before creating an order to show the user the final amount.
    """
    try:
        logger.info(f"Applying coupon: {coupon_request.coupon_code}")
        
        coupon_result = await razorpay_service.validate_and_apply_coupon(coupon_request)
        return coupon_result
        
    except ValueError as e:
        logger.error(f"Coupon validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error applying coupon: {e}")
        raise HTTPException(status_code=500, detail="Coupon validation failed")

@router.post("/verify", response_model=PaymentVerificationResponse)
async def verify_payment(verification_request: VerifyPaymentRequest):
    """
    Verify payment signature
    
    This endpoint verifies the payment signature received from Razorpay
    after a successful payment to ensure authenticity.
    """
    try:
        logger.info(f"Verifying payment: {verification_request.razorpay_payment_id}")
        
        verification_result = await razorpay_service.verify_payment_signature(
            verification_request.razorpay_order_id,
            verification_request.razorpay_payment_id,
            verification_request.razorpay_signature
        )
        
        return verification_result
        
    except Exception as e:
        logger.error(f"Error verifying payment: {e}")
        raise HTTPException(status_code=500, detail="Payment verification failed")

@router.get("/status/{payment_id}", response_model=PaymentStatusResponse)
async def get_payment_status(payment_id: str):
    """
    Get payment status
    
    Retrieve the current status and details of a payment by its ID.
    """
    try:
        logger.info(f"Getting status for payment: {payment_id}")
        
        payment_status = await razorpay_service.get_payment_status(payment_id)
        return payment_status
        
    except Exception as e:
        logger.error(f"Error getting payment status: {e}")
        raise HTTPException(status_code=404, detail="Payment not found or error retrieving status")

@router.post("/webhook", response_model=WebhookResponse)
async def handle_webhook(request: Request):
    """
    Handle Razorpay webhooks
    
    This endpoint processes webhooks from Razorpay for payment status updates.
    It verifies the webhook signature and processes the event.
    """
    try:
        # Get request body and headers
        body = await request.body()
        signature = request.headers.get("X-Razorpay-Signature", "")
        
        if not signature:
            logger.warning("Webhook received without signature")
            raise HTTPException(status_code=400, detail="Missing webhook signature")
        
        # Verify webhook signature
        is_valid = await razorpay_service.verify_webhook_signature(
            body.decode(), signature
        )
        
        if not is_valid:
            logger.warning("Invalid webhook signature")
            raise HTTPException(status_code=400, detail="Invalid webhook signature")
        
        # Parse webhook payload
        try:
            payload = json.loads(body.decode())
        except json.JSONDecodeError:
            logger.error("Invalid JSON in webhook payload")
            raise HTTPException(status_code=400, detail="Invalid JSON payload")
        
        event = payload.get("event", "unknown")
        logger.info(f"Processing webhook event: {event}")
        
        # Process different webhook events
        if event == "payment.authorized":
            await process_payment_authorized(payload)
        elif event == "payment.captured":
            await process_payment_captured(payload)
        elif event == "payment.failed":
            await process_payment_failed(payload)
        elif event == "order.paid":
            await process_order_paid(payload)
        else:
            logger.info(f"Unhandled webhook event: {event}")
        
        return WebhookResponse(
            event=event,
            processed=True,
            message="Webhook processed successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        raise HTTPException(status_code=500, detail="Webhook processing failed")

async def process_payment_authorized(payload: Dict[str, Any]):
    """Process payment.authorized webhook event"""
    payment = payload.get("payload", {}).get("payment", {}).get("entity", {})
    payment_id = payment.get("id")
    order_id = payment.get("order_id")
    amount = payment.get("amount")
    
    logger.info(f"Payment authorized: {payment_id}, Order: {order_id}, Amount: {amount}")
    
    # Add your business logic here
    # For example: update database, send confirmation email, etc.

async def process_payment_captured(payload: Dict[str, Any]):
    """Process payment.captured webhook event"""
    payment = payload.get("payload", {}).get("payment", {}).get("entity", {})
    payment_id = payment.get("id")
    order_id = payment.get("order_id")
    amount = payment.get("amount")
    
    logger.info(f"Payment captured: {payment_id}, Order: {order_id}, Amount: {amount}")
    
    # Add your business logic here
    # For example: fulfill order, update inventory, etc.

async def process_payment_failed(payload: Dict[str, Any]):
    """Process payment.failed webhook event"""
    payment = payload.get("payload", {}).get("payment", {}).get("entity", {})
    payment_id = payment.get("id")
    order_id = payment.get("order_id")
    error_reason = payment.get("error_reason")
    
    logger.warning(f"Payment failed: {payment_id}, Order: {order_id}, Reason: {error_reason}")
    
    # Add your business logic here
    # For example: notify customer, retry payment, etc.

async def process_order_paid(payload: Dict[str, Any]):
    """Process order.paid webhook event"""
    order = payload.get("payload", {}).get("order", {}).get("entity", {})
    order_id = order.get("id")
    amount = order.get("amount")
    
    logger.info(f"Order paid: {order_id}, Amount: {amount}")
    
    # Add your business logic here
    # For example: mark order as completed, send receipt, etc.

@router.get("/razorpay-key")
async def get_razorpay_key():
    """Get Razorpay key ID for frontend"""
    from app.config import settings
    return {"key_id": settings.razorpay_key_id}

@router.get("/health")
async def payment_health():
    """Health check for payment service"""
    return {"status": "healthy", "service": "payment-api"}
