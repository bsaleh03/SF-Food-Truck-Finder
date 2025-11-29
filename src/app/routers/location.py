from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from typing import List
from src.app.schemas.enums import ALL_STATUSES, FoodTruckStatus
import requests
from ..database import get_db
from ..models.food_truck import FoodTruck
from ..schemas.food_truck import (
    FoodTruckListResponse
)


router = APIRouter(prefix="/search", tags=["location"])


@router.get("/location", response_model=FoodTruckListResponse)
def find_nearest_food_trucks(latitude: float =Query(..., ge=-90, le=90, description="Latitude (-90 to 90)"), longitude: float = Query(..., ge=-180, le=180, description="Longitude (-180 to 180)"), status: List[FoodTruckStatus] = Query(default=[FoodTruckStatus.APPROVED]), db: Session = Depends(get_db)):
    """
    Search for the five nearest food trucks by latitude and longitude using actual travel distance powered by OSRM. Will only return trucks that are currently approved if no status is provided.
    """
    try:
        #TODO: factor the curvature of the earth into the distance calculation
        #TODO: bring OSRM distance calculation offline to improve performance
        distance = func.sqrt(func.pow(FoodTruck.latitude - latitude, 2) + func.pow(FoodTruck.longitude - longitude, 2))
        candidate_trucks = db.query(FoodTruck).filter(
            FoodTruck.status.in_([s.value for s in status]),
            FoodTruck.latitude.isnot(None),
            FoodTruck.longitude.isnot(None)
        ).order_by(distance).limit(20).all()
        
        if not candidate_trucks:
            return {"trucks": [], "count": 0}
    except SQLAlchemyError as e:
        print(f"Database error: {e}")
        raise HTTPException(status_code=500, detail="Database error occurred")
    except Exception as e:
        print(f"Error searching by location: {e}")
        raise HTTPException(status_code=500, detail="Error searching by location")
    
    try:
        coords = f"{longitude},{latitude}" 
        for truck in candidate_trucks:
            coords += f";{truck.longitude},{truck.latitude}"
        
        osrm_url = f"http://router.project-osrm.org/table/v1/driving/{coords}"
        params = {
            "sources": "0",  # Ensures only the user's location is used and not the trucks' locations
            "annotations": "distance"
        }
        
        response = requests.get(osrm_url, params=params, timeout=10)
        data = response.json()
        if data.get('code') == 'Ok':
            driving_distances = data['distances'][0][1:]  # First route is always to self. Ignore it
            
            trucks_with_driving_distance = [
                {"truck": truck, "distance": d}
                for truck, d in zip(candidate_trucks, driving_distances)
            ]
            
            trucks_with_driving_distance.sort(key=lambda x: x["distance"])
            nearest_5 = [item["truck"] for item in trucks_with_driving_distance[:5]]
            return {"trucks": nearest_5, "count": len(nearest_5)}
        else:
            return {"trucks": candidate_trucks[:5], "count": 5}
    except Exception as e:
        print(f"OSRM error: {e}")
        return {"trucks": candidate_trucks[:5], "count": 5}

