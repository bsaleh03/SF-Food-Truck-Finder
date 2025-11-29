from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class FoodTruckBase(BaseModel):
    """Base schema for food truck data"""
    locationid: Optional[str] = None
    applicant: Optional[str] = None
    facility_type: Optional[str] = None
    location_description: Optional[str] = None
    address: Optional[str] = None
    block: Optional[str] = None
    lot: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    status: Optional[str] = None
    food_items: Optional[str] = None
    schedule: Optional[str] = None
    days_hours: Optional[str] = None
    permit: Optional[str] = None
    cnn: Optional[str] = None


class FoodTruckResponse(FoodTruckBase):
    """Schema for food truck response (includes database fields)"""
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class FoodTruckListResponse(BaseModel):
    """Schema for list of food trucks"""
    count: int
    trucks: list[FoodTruckResponse]
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "count": 2,
                "trucks": [
                    {
                        "id": 1,
                        "locationid": "1234567",
                        "applicant": "Tacos El Patron",
                        "address": "355 MARKET ST",
                        "latitude": 37.7899,
                        "longitude": -122.4016,
                        "status": "APPROVED"
                    }
                ]
            }
        }
    )

