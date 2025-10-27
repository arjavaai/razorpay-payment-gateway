"""
Coupon Code to Razorpay Offer ID Mapping Configuration

How to add a new coupon:
1. Create the offer in your Razorpay Dashboard
2. Copy the offer_id (e.g., offer_ANZoaxsOww2X53)
3. Add a new entry below with your coupon code and offer_id
4. Restart the server

Format:
"YOUR_COUPON_CODE": "offer_id_from_razorpay_dashboard"
"""

COUPON_TO_OFFER_MAPPING = {
    "NEW30": "offer_your_id_here",
    "WELCOME10": "offer_your_id_here",
    "SAVE20": "offer_your_id_here",
}
