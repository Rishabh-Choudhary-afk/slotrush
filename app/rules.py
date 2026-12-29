"""The booking rules in one place, so changing one means editing one line."""

from datetime import time, timedelta
from zoneinfo import ZoneInfo

CAMPUS_TIMEZONE = ZoneInfo("Asia/Kolkata")

SLOT_LENGTH = timedelta(hours=1)
FIRST_SLOT_HOUR = 6  # 6 AM
LAST_SLOT_HOUR = 20  # 8 PM, so the courts close at 9 PM

# Slots open for booking at this time on the day before.
BOOKING_OPENS_AT = time(hour=20)
