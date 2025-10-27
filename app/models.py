"""
Pydantic models for request/response validation
"""

from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum

class PaymentStatus(str, Enum):
    """Payment status enumeration"""
    CREATED = "created"
    AUTHORIZED = "authorized"
    CAPTURED = "captured"
    REFUNDED = "refunded"
    FAILED = "failed"

class CreateOrderRequest(BaseModel):
    """Request model for creating a payment order"""
    amount: int = Field(..., description="Amount in smallest currency unit (paise for INR)", gt=0)
    currency: str = Field(default="INR", description="Currency code")
    receipt: Optional[str] = Field(None, description="Receipt identifier")
    notes: Optional[Dict[str, str]] = Field(None, description="Additional notes")
    customer_id: Optional[str] = Field(None, description="Customer identifier")
    customer_email: Optional[str] = Field(None, description="Customer email")
    customer_phone: Optional[str] = Field(None, description="Customer phone")
    coupon_code: Optional[str] = Field(None, description="Coupon code to apply discount")

class DiscountInfo(BaseModel):
    """Discount information"""
    code: str = Field(..., description="Coupon code")
    discount_amount: int = Field(..., description="Discount amount in smallest currency unit")
    discount_percent: Optional[int] = Field(None, description="Discount percentage if applicable")
    description: str = Field(..., description="Discount description")

class OrderResponse(BaseModel):
    """Response model for order creation"""
    id: str
    amount: int
    currency: str
    receipt: Optional[str]
    status: str
    created_at: int
    notes: Optional[Dict[str, str]]
    discount: Optional[DiscountInfo] = Field(None, description="Applied discount information")
    original_amount: Optional[int] = Field(None, description="Original amount before discount")

class VerifyPaymentRequest(BaseModel):
    """Request model for payment verification"""
    razorpay_order_id: str = Field(..., description="Razorpay order ID")
    razorpay_payment_id: str = Field(..., description="Razorpay payment ID")
    razorpay_signature: str = Field(..., description="Razorpay signature for verification")

class PaymentVerificationResponse(BaseModel):
    """Response model for payment verification"""
    verified: bool
    payment_id: str
    order_id: str
    status: PaymentStatus
    message: str

class PaymentStatusResponse(BaseModel):
    """Response model for payment status"""
    payment_id: str
    order_id: str
    status: PaymentStatus
    amount: int
    currency: str
    method: Optional[str]
    description: Optional[str]
    created_at: int
    notes: Optional[Dict[str, str]]

class WebhookResponse(BaseModel):
    """Response model for webhook processing"""
    event: str
    processed: bool
    message: str

class ApplyCouponRequest(BaseModel):
    """Request model for applying coupon code"""
    coupon_code: str = Field(..., description="Coupon code to validate")
    amount: int = Field(..., description="Order amount in smallest currency unit", gt=0)
    currency: str = Field(default="INR", description="Currency code")
    customer_email: Optional[str] = Field(None, description="Customer email for eligibility check")

class ApplyCouponResponse(BaseModel):
    """Response model for coupon validation"""
    valid: bool = Field(..., description="Whether the coupon is valid")
    coupon_code: str = Field(..., description="Applied coupon code")
    discount_amount: int = Field(..., description="Discount amount in smallest currency unit")
    discount_percent: Optional[int] = Field(None, description="Discount percentage if applicable")
    final_amount: int = Field(..., description="Final amount after discount")
    original_amount: int = Field(..., description="Original amount before discount")
    description: str = Field(..., description="Coupon description")
    message: str = Field(..., description="Validation message")

class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
