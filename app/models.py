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

class OrderResponse(BaseModel):
    """Response model for order creation"""
    id: str
    amount: int
    currency: str
    receipt: Optional[str]
    status: str
    created_at: int
    notes: Optional[Dict[str, str]]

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

class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None
