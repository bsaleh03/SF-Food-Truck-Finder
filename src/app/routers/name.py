from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from ..schemas.enums import FoodTruckStatus, ALL_STATUSES
from ..database import get_db
from ..models.food_truck import FoodTruck
from ..schemas.food_truck import (
    FoodTruckListResponse
)


router = APIRouter(prefix="/search", tags=["name"])


@router.get("/name", response_model=FoodTruckListResponse)
def search_by_name(name: str, status: List[FoodTruckStatus] = Query(default=ALL_STATUSES), db: Session = Depends(get_db)):
    """
    Search for food trucks by name.  If no status is provided, trucks of any status will be returned.
    """
    #TODO: add validation for name
    #check if exact match exists before searching for partial matches
    try:
        trucks = db.query(FoodTruck).filter(
            func.lower(FoodTruck.applicant) == name.lower(),
            FoodTruck.status.in_([s.value for s in status])
        ).all()
        if not trucks:
            trucks = db.query(FoodTruck).filter(
                FoodTruck.applicant.ilike(f"%{name}%"),
                FoodTruck.status.in_([s.value for s in status])
            ).all()
        return {"trucks": trucks, "count": len(trucks)}
    except SQLAlchemyError as e:
        print(f"Database error: {e}")
        raise HTTPException(status_code=500, detail="Database error occurred")
    except Exception as e:
        print(f"Error searching by name: {e}")
        raise HTTPException(status_code=500, detail="Error searching by name")