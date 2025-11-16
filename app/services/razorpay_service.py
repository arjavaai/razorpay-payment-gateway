"""
Razorpay service for handling payment operations
"""

import hashlib
import hmac
import logging
from typing import Dict, Any, Optional

from app.config import settings
from app.models import (
    CreateOrderRequest, 
    OrderResponse, 
    PaymentVerificationResponse,
    PaymentStatus,
    PaymentStatusResponse
)

logger = logging.getLogger(__name__)

class RazorpayService:
    """Service class for Razorpay operations"""
    
    def __init__(self):
        """Initialize Razorpay client"""
        try:
            import razorpay  # lazy import to avoid serverless cold-start crash if missing
            from razorpay.errors import BadRequestError as _BadRequestError, ServerError as _ServerError
            self._razorpay_module = razorpay
            self._BadRequestError = _BadRequestError
            self._ServerError = _ServerError
        except Exception as import_error:
            # Defer raising a clear error message if SDK is missing
            raise RuntimeError(f"Razorpay SDK import failed: {import_error}") from import_error
        
        if not settings.validate_razorpay_config():
            logger.error("Razorpay credentials not configured properly")
            raise ValueError("Razorpay API credentials are required")
        
        self.client = self._razorpay_module.Client(
            auth=(settings.razorpay_key_id, settings.razorpay_key_secret)
        )
        logger.info("Razorpay client initialized successfully")
    
    async def create_order(self, order_request: CreateOrderRequest) -> OrderResponse:
        """Create a payment order with Razorpay"""
        try:
            # Prepare order data
            order_data = {
                "amount": order_request.amount,
                "currency": order_request.currency,
                "receipt": order_request.receipt or f"order_{order_request.amount}_{order_request.currency}",
                "notes": order_request.notes or {}
            }
            
            # Add customer information if provided
            if order_request.customer_id or order_request.customer_email or order_request.customer_phone:
                customer_data = {}
                if order_request.customer_id:
                    customer_data["customer_id"] = order_request.customer_id
                if order_request.customer_email:
                    customer_data["customer_email"] = order_request.customer_email
                if order_request.customer_phone:
                    customer_data["customer_phone"] = order_request.customer_phone
                
                order_data["notes"].update(customer_data)
            
            logger.info(f"Creating order with amount: {order_request.amount} {order_request.currency}")
            
            # Create order with Razorpay
            order = self.client.order.create(data=order_data)  # type: ignore
            
            logger.info(f"Order created successfully: {order['id']}")
            
            return OrderResponse(
                id=order["id"],
                amount=order["amount"],
                currency=order["currency"],
                receipt=order.get("receipt"),
                status=order["status"],
                created_at=order["created_at"],
                notes=order.get("notes", {})
            )
            
        except self._BadRequestError as e:
            logger.error(f"Bad request error creating order: {e}")
            raise ValueError(f"Invalid order data: {e}")
        except self._ServerError as e:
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

# Lazy singleton accessor to avoid importing SDK at module import time
_service_instance: Optional[RazorpayService] = None

def get_razorpay_service() -> RazorpayService:
    global _service_instance
    if _service_instance is None:
        _service_instance = RazorpayService()
    return _service_instance
