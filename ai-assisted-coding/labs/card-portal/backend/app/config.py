"""Settings and business policy constants.

Policy numbers live here so that services read them from one place. The meaning of each policy is
documented in docs/BUSINESS_RULES.md.
"""
import os

DATABASE_URL = os.environ.get("CARD_PORTAL_DB", "sqlite:///./card_portal.db")

# Merchant categories the card network sends us. Anything else is stored as "other".
MERCHANT_CATEGORIES = (
    "dining",
    "groceries",
    "travel",
    "fuel",
    "entertainment",
    "gambling",
    "utilities",
    "other",
)

# Rewards: points per dollar of posted purchases, by category.
REWARDS_MULTIPLIERS = {"dining": 3, "groceries": 2}
DEFAULT_REWARDS_MULTIPLIER = 1

# Statements
PAYMENT_DUE_DAYS = 25            # due date = statement period end + 25 days
MIN_PAYMENT_FLOOR_CENTS = 2500   # minimum payment is at least $25 (capped at the balance)
MIN_PAYMENT_PERCENT = 1          # plus 1% of the closing balance
DAYS_IN_YEAR = 365

# Disputes
DISPUTE_WINDOW_DAYS = 60

# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
