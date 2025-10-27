"""
Razorpay service for handling payment operations
"""

import hashlib
import hmac
import logging
from typing import Dict, Any, Optional
import razorpay
from razorpay.errors import BadRequestError, ServerError

from app.config import settings
from app.models import (
    CreateOrderRequest, 
    OrderResponse, 
    PaymentVerificationResponse,
    PaymentStatus,
    PaymentStatusResponse,
    ApplyCouponRequest,
    ApplyCouponResponse,
    DiscountInfo
)

logger = logging.getLogger(__name__)

class RazorpayService:
    """Service class for Razorpay operations"""
    
    def __init__(self):
        """Initialize Razorpay client"""
        if not settings.validate_razorpay_config():
            logger.error("Razorpay credentials not configured properly")
            raise ValueError("Razorpay API credentials are required")
        
        self.client = razorpay.Client(
            auth=(settings.razorpay_key_id, settings.razorpay_key_secret)
        )
        logger.info("Razorpay client initialized successfully")
    
    async def validate_and_apply_coupon(self, coupon_request: ApplyCouponRequest) -> ApplyCouponResponse:
        """
        Validate and apply coupon code
        This method contains the business logic for validating coupons.
        In production, you would typically query a database for coupon details.
        """
        coupon_code = coupon_request.coupon_code.strip().upper()
        amount = coupon_request.amount
        
        AVAILABLE_COUPONS = {
            "WELCOME10": {
                "discount_percent": 10,
                "max_discount": 10000,
                "min_order": 10000,
                "description": "Welcome Offer - 10% Off"
            },
            "SAVE20": {
                "discount_percent": 20,
                "max_discount": 20000,
                "min_order": 20000,
                "description": "Save Big - 20% Off"
            },
            "SUMMER30": {
                "discount_percent": 30,
                "max_discount": 50000,
                "min_order": 30000,
                "description": "Summer Sale - 30% Off"
            },
            "FLAT500": {
                "discount_amount": 50000,
                "min_order": 50000,
                "description": "Flat ₹500 Off"
            },
            "FIRSTORDER": {
                "discount_percent": 15,
                "max_discount": 15000,
                "min_order": 5000,
                "description": "First Order - 15% Off"
            }
        }
        
        if coupon_code not in AVAILABLE_COUPONS:
            raise ValueError(f"Invalid coupon code: {coupon_code}")
        
        coupon = AVAILABLE_COUPONS[coupon_code]
        
        if amount < coupon.get("min_order", 0):
            raise ValueError(
                f"Minimum order amount of ₹{coupon['min_order'] / 100:.2f} required for this coupon"
            )
        
        if "discount_percent" in coupon:
            discount_amount = int(amount * coupon["discount_percent"] / 100)
            if "max_discount" in coupon:
                discount_amount = min(discount_amount, coupon["max_discount"])
            discount_percent = coupon["discount_percent"]
        else:
            discount_amount = coupon["discount_amount"]
            discount_percent = None
        
        final_amount = max(amount - discount_amount, 0)
        
        logger.info(
            f"Coupon {coupon_code} applied: "
            f"Original ₹{amount/100:.2f}, Discount ₹{discount_amount/100:.2f}, "
            f"Final ₹{final_amount/100:.2f}"
        )
        
        return ApplyCouponResponse(
            valid=True,
            coupon_code=coupon_code,
            discount_amount=discount_amount,
            discount_percent=discount_percent,
            final_amount=final_amount,
            original_amount=amount,
            description=coupon["description"],
            message=f"Coupon applied successfully! You saved ₹{discount_amount/100:.2f}"
        )
    
    async def create_order(self, order_request: CreateOrderRequest) -> OrderResponse:
        """Create a payment order with Razorpay"""
        try:
            original_amount = order_request.amount
            final_amount = order_request.amount
            discount_info = None
            
            if order_request.coupon_code:
                try:
                    coupon_validation = await self.validate_and_apply_coupon(
                        ApplyCouponRequest(
                            coupon_code=order_request.coupon_code,
                            amount=order_request.amount,
                            currency=order_request.currency,
                            customer_email=order_request.customer_email
                        )
                    )
                    
                    if coupon_validation.valid:
                        final_amount = coupon_validation.final_amount
                        discount_info = DiscountInfo(
                            code=coupon_validation.coupon_code,
                            discount_amount=coupon_validation.discount_amount,
                            discount_percent=coupon_validation.discount_percent,
                            description=coupon_validation.description
                        )
                        logger.info(f"Discount applied: {discount_info.description}")
                
                except ValueError as e:
                    logger.warning(f"Coupon validation failed: {e}")
                    raise ValueError(f"Coupon validation failed: {e}")
            
            order_data = {
                "amount": final_amount,
                "currency": order_request.currency,
                "receipt": order_request.receipt or f"order_{final_amount}_{order_request.currency}",
                "notes": order_request.notes or {}
            }
            
            if discount_info:
                order_data["notes"]["coupon_applied"] = discount_info.code
                order_data["notes"]["discount_amount"] = str(discount_info.discount_amount)
                order_data["notes"]["original_amount"] = str(original_amount)
            
            if order_request.customer_id or order_request.customer_email or order_request.customer_phone:
                customer_data = {}
                if order_request.customer_id:
                    customer_data["customer_id"] = order_request.customer_id
                if order_request.customer_email:
                    customer_data["customer_email"] = order_request.customer_email
                if order_request.customer_phone:
                    customer_data["customer_phone"] = order_request.customer_phone
                
                order_data["notes"].update(customer_data)
            
            logger.info(f"Creating order with amount: {final_amount} {order_request.currency}")
            
            order = self.client.order.create(data=order_data)  # type: ignore
            
            logger.info(f"Order created successfully: {order['id']}")
            
            return OrderResponse(
                id=order["id"],
                amount=order["amount"],
                currency=order["currency"],
                receipt=order.get("receipt"),
                status=order["status"],
                created_at=order["created_at"],
                notes=order.get("notes", {}),
                discount=discount_info,
                original_amount=original_amount if discount_info else None
            )
            
        except BadRequestError as e:
            logger.error(f"Bad request error creating order: {e}")
            raise ValueError(f"Invalid order data: {e}")
        except ServerError as e:
            logger.error(f"Server error creating order: {e}")
            raise RuntimeError(f"Razorpay server error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error creating order: {e}")
            raise RuntimeError(f"Failed to create order: {e}")
    
    async def verify_payment_signature(
        self, 
        order_id: str, 
        payment_id: str, 
        signature: str
    ) -> PaymentVerificationResponse:
        """Verify payment signature"""
        try:
            # Create signature verification string
            message = f"{order_id}|{payment_id}"
            
            # Generate expected signature
            expected_signature = hmac.new(
                settings.razorpay_key_secret.encode(),
                message.encode(),
                hashlib.sha256
            ).hexdigest()
            
            # Verify signature
            is_verified = hmac.compare_digest(expected_signature, signature)
            
            if is_verified:
                logger.info(f"Payment signature verified successfully for payment: {payment_id}")
                
                # Get payment details
                payment_details = await self.get_payment_details(payment_id)
                
                return PaymentVerificationResponse(
                    verified=True,
                    payment_id=payment_id,
                    order_id=order_id,
                    status=PaymentStatus.AUTHORIZED if payment_details.get("status") == "authorized" else PaymentStatus.CAPTURED,
                    message="Payment verified successfully"
                )
            else:
                logger.warning(f"Payment signature verification failed for payment: {payment_id}")
                return PaymentVerificationResponse(
                    verified=False,
                    payment_id=payment_id,
                    order_id=order_id,
                    status=PaymentStatus.FAILED,
                    message="Payment signature verification failed"
                )
                
        except Exception as e:
            logger.error(f"Error verifying payment signature: {e}")
            return PaymentVerificationResponse(
                verified=False,
                payment_id=payment_id,
                order_id=order_id,
                status=PaymentStatus.FAILED,
                message=f"Verification error: {e}"
            )
    
    async def get_payment_details(self, payment_id: str) -> Dict[str, Any]:
        """Get payment details from Razorpay"""
        try:
            payment = self.client.payment.fetch(payment_id)  # type: ignore
            logger.info(f"Retrieved payment details for: {payment_id}")
            return payment
        except Exception as e:
            logger.error(f"Error fetching payment details: {e}")
            raise
    
    async def get_payment_status(self, payment_id: str) -> PaymentStatusResponse:
        """Get detailed payment status"""
        try:
            payment = await self.get_payment_details(payment_id)
            
            # Map Razorpay status to our enum
            status_mapping = {
                "created": PaymentStatus.CREATED,
                "authorized": PaymentStatus.AUTHORIZED,
                "captured": PaymentStatus.CAPTURED,
                "refunded": PaymentStatus.REFUNDED,
                "failed": PaymentStatus.FAILED
            }
            
            status = status_mapping.get(payment.get("status", "failed"), PaymentStatus.FAILED)
            
            return PaymentStatusResponse(
                payment_id=payment["id"],
                order_id=payment.get("order_id", ""),
                status=status,
                amount=payment["amount"],
                currency=payment["currency"],
                method=payment.get("method"),
                description=payment.get("description"),
                created_at=payment["created_at"],
                notes=payment.get("notes", {})
            )
            
        except Exception as e:
            logger.error(f"Error getting payment status: {e}")
            raise
    
    async def verify_webhook_signature(self, payload: str, signature: str) -> bool:
        """Verify webhook signature"""
        try:
            expected_signature = hmac.new(
                settings.razorpay_webhook_secret.encode(),
                payload.encode(),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(expected_signature, signature)
        except Exception as e:
            logger.error(f"Error verifying webhook signature: {e}")
            return False

# Global service instance
razorpay_service = RazorpayService()
