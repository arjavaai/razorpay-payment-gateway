"""
Configuration management for the Razorpay payment gateway
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings"""
    
    # Razorpay Configuration
    razorpay_key_id: str = os.getenv("RAZORPAY_KEY_ID", "")
    razorpay_key_secret: str = os.getenv("RAZORPAY_KEY_SECRET", "")
    razorpay_webhook_secret: str = os.getenv("RAZORPAY_WEBHOOK_SECRET", "")
    
    # Application Configuration
    app_name: str = "Razorpay Payment Gateway"
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Currency and other settings
    default_currency: str = os.getenv("DEFAULT_CURRENCY", "INR")
    
    # Coupon code to Razorpay offer_id mapping
    # Add your Razorpay offer IDs here
    # Format: "COUPON_CODE": "offer_id_from_razorpay_dashboard"
    coupon_to_offer_mapping: dict = {
        "NEW30": os.getenv("RAZORPAY_OFFER_NEW30", ""),
        "WELCOME10": os.getenv("RAZORPAY_OFFER_WELCOME10", ""),
        "SAVE20": os.getenv("RAZORPAY_OFFER_SAVE20", ""),
    }
    
    class Config:
        env_file = ".env"
        case_sensitive = False

    def validate_razorpay_config(self) -> bool:
        """Validate that required Razorpay credentials are present"""
        return bool(self.razorpay_key_id and self.razorpay_key_secret)

# Global settings instance
settings = Settings()
