"""
FastAPI Razorpay Payment Gateway Integration
Main application entry point
"""

import logging
import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

from app.routers import payments
from app.config import settings
from app.utils.logger import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Razorpay Payment Gateway",
    description="FastAPI integration with Razorpay for payment processing",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Mount static files if the directory exists (avoid startup crash on serverless)
if os.path.isdir("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routers
app.include_router(payments.router, prefix="/api/v1", tags=["payments"])

@app.get("/")
async def root():
    """Health check endpoint for deployment"""
    return {
        "status": "healthy",
        "service": "razorpay-payment-gateway",
        "version": "1.0.0",
        "message": "FastAPI Razorpay Payment Gateway is running"
    }

@app.get("/app", response_class=HTMLResponse)
async def serve_app():
    """Serve the main page from Vercel public/** via redirect"""
    return RedirectResponse("/index.html", status_code=307)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "razorpay-payment-gateway"}

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests"""
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response: {response.status_code}")
    return response


