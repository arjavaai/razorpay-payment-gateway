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
    
    class Config:
        env_file = ".env"
        case_sensitive = False

    def validate_razorpay_config(self) -> bool:
        """Validate that required Razorpay credentials are present"""
        return bool(self.razorpay_key_id and self.razorpay_key_secret)

# Global settings instance
settings = Settings()
