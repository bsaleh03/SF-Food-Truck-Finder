from enum import Enum
from typing import List

class FoodTruckStatus(str, Enum):
    """Status values for food trucks in db"""
    REQUESTED = "REQUESTED"
    APPROVED = "APPROVED"
    EXPIRED = "EXPIRED"
    SUSPEND = "SUSPEND"

# Simple access to all statuses
ALL_STATUSES: List[FoodTruckStatus] = list(FoodTruckStatus)
