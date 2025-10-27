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
from app.coupons_config import COUPON_TO_OFFER_MAPPING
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
        Validate coupon code by checking if it maps to a Razorpay offer_id.
        Returns the offer_id that will be passed to Razorpay when creating the order.
        Note: Actual discount calculation is done by Razorpay at checkout.
        """
        coupon_code = coupon_request.coupon_code.strip().upper()
        
        # Check if coupon code maps to a Razorpay offer_id
        offer_id = COUPON_TO_OFFER_MAPPING.get(coupon_code)
        
        if not offer_id or offer_id == "offer_your_id_here":
            raise ValueError(
                f"Invalid coupon code: {coupon_code}. "
                f"Please add the Razorpay offer_id for this coupon in app/coupons_config.py"
            )
        
        logger.info(f"Coupon {coupon_code} validated, will use Razorpay offer: {offer_id}")
        
        # Return response indicating coupon is valid
        # Note: Actual discount is calculated by Razorpay at checkout
        return ApplyCouponResponse(
            valid=True,
            coupon_code=coupon_code,
            discount_amount=0,  # Razorpay will calculate this
            discount_percent=None,
            final_amount=coupon_request.amount,  # Razorpay will apply discount
            original_amount=coupon_request.amount,
            description=f"Coupon {coupon_code} will be applied at checkout",
            message=f"Coupon {coupon_code} is valid! Discount will be applied by Razorpay during payment."
        )
    
    async def create_order(self, order_request: CreateOrderRequest) -> OrderResponse:
        """Create a payment order with Razorpay"""
        try:
            original_amount = order_request.amount
            final_amount = order_request.amount
            discount_info = None
            
            # Get Razorpay offer_id if coupon code is provided
            razorpay_offer_id = None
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
                        # Get the Razorpay offer_id for this coupon
                        razorpay_offer_id = COUPON_TO_OFFER_MAPPING.get(
                            order_request.coupon_code.strip().upper()
                        )
                        
                        # Note: Actual discount will be applied by Razorpay
                        # We store the coupon info in notes for tracking
                        discount_info = DiscountInfo(
                            code=coupon_validation.coupon_code,
                            discount_amount=0,  # Will be calculated by Razorpay
                            discount_percent=None,
                            description=f"Razorpay Offer: {razorpay_offer_id}"
                        )
                        logger.info(f"Will apply Razorpay offer: {razorpay_offer_id}")
                
                except ValueError as e:
                    logger.warning(f"Coupon validation failed: {e}")
                    raise ValueError(f"Coupon validation failed: {e}")
            
            order_data = {
                "amount": original_amount,  # Always use original amount, Razorpay applies discount
                "currency": order_request.currency,
                "receipt": order_request.receipt or f"order_{original_amount}_{order_request.currency}",
                "notes": order_request.notes or {}
            }
            
            # Add Razorpay offer_id if coupon is provided
            if razorpay_offer_id:
                order_data["offers"] = [razorpay_offer_id]
                order_data["notes"]["coupon_code"] = discount_info.code if discount_info else order_request.coupon_code
                order_data["notes"]["razorpay_offer_id"] = razorpay_offer_id
                logger.info(f"Adding Razorpay offer to order: {razorpay_offer_id}")
            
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
