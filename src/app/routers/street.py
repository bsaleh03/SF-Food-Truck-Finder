from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy.exc import SQLAlchemyError
from src.app.schemas.enums import ALL_STATUSES, FoodTruckStatus
from ..database import get_db
from ..models.food_truck import FoodTruck
from ..schemas.food_truck import (
    FoodTruckListResponse
)


router = APIRouter(prefix="/search", tags=["street"])


@router.get("/street", response_model=FoodTruckListResponse)
def search_by_street_name(street: str, status:List[FoodTruckStatus] = Query(default=ALL_STATUSES), db: Session = Depends(get_db)):
    """
    Search for food trucks on a given street. If no status is provided, trucks of any status will be returned.
    """
    try:
        trucks = db.query(FoodTruck).filter(
            FoodTruck.address.ilike(f"%{street}%"),
            FoodTruck.status.in_([s.value for s in status])
            ).all()
        return {"trucks": trucks, "count": len(trucks)}
    except SQLAlchemyError as e:
        print(f"Database error: {e}")
        raise HTTPException(status_code=500, detail="Database error occurred")
    except Exception as e:
        print(f"Error searching by name: {e}")
        raise HTTPException(status_code=500, detail="Error searching by name")