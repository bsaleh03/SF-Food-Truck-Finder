#!/usr/bin/env python3
"""
Optimized cron job using PostgreSQL UPSERT for efficient bulk updates.
"""
import sys
import requests
import hashlib
import json
from pathlib import Path
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import insert
import os
from src.app.database import SessionLocal, init_db
from src.app.models.food_truck import FoodTruck

# Add this function call in main() before line 201
def init_db_if_not_exists():
    """Ensure database tables are created"""
    try:
        init_db()
    except Exception as e:
        print(f"Warning during table creation: {e}")

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.app.database import SessionLocal
from src.app.models.food_truck import FoodTruck

API_URL = "https://data.sfgov.org/api/v3/views/rqzj-sfat/query.json"
FALLBACK_API_URL = "https://data.sfgov.org/resource/rqzj-sfat.json"
STATE_FILE = "/app/data/api_state.json"


def get_api_data():
    """Fetch data from SF Gov API"""    
    # Try primary API
    try:
        response = requests.get(API_URL, timeout=30)
        response.raise_for_status()
        return response.json(), "SODA3"
    except requests.exceptions.HTTPError as e:
        print(f"Primary API HTTP error ({e.response.status_code}): {e}")
    except Exception as e:
        print(f"Primary API unexpected error: {e}")

    print(f"Attempting fallback API: {FALLBACK_API_URL}")
    try:
        response = requests.get(FALLBACK_API_URL, timeout=30)
        response.raise_for_status()
        return response.json(), "SODA2"
    except Exception as e:
        print(f"Fallback API unexpected error: {e}")
        return None


def calculate_hash(data):
    """Calculate hash of API data to detect changes"""
    data_str = json.dumps(data, sort_keys=True)
    return hashlib.sha256(data_str.encode()).hexdigest()


def get_last_state():
    """Get last known API state"""
    try:
        if Path(STATE_FILE).exists():
            with open(STATE_FILE, 'r') as f:
                return json.load(f)
    except Exception as e:
        return None # No state. Update db


def save_state(data_hash, record_count):
    """Save current API state"""
    try:
        Path(STATE_FILE).parent.mkdir(parents=True, exist_ok=True)
        state = {
            "hash": data_hash,
            "record_count": record_count,
            "last_updated": datetime.now().isoformat()
        }
        with open(STATE_FILE, 'w') as f:
            json.dump(state, f, indent=2)
        print(f"State saved: {record_count} records")
    except Exception as e:
        print(f"WARNING: Could not save state: {e}")


def has_changes(current_data):
    """Check if API data has changed"""
    current_hash = calculate_hash(current_data)
    last_state = get_last_state()
    
    if last_state is None:
        print("No previous state - Updating database...")
        return True, current_hash
    
    if current_hash != last_state.get("hash"):
        return True, current_hash
    else:
        return False, current_hash


def map_api_row_to_db(row, SODA_VERSION):
    """Map API row to database columns"""
    if SODA_VERSION == "SODA3":
        return {
            "locationid": row.get("locationid"),
            "applicant": row.get("Applicant"),
            "facility_type": row.get("FacilityType"),
            "cnn": row.get("cnn"),
            "location_description": row.get("LocationDescription"),
            "address": row.get("Address"),
            "block": row.get("block"),
            "lot": row.get("lot"),
            "permit": row.get("permit"),
            "status": row.get("Status"),
            "latitude": float(row["Latitude"]) if row.get("Latitude") else None,
            "longitude": float(row["Longitude"]) if row.get("Longitude") else None,
            "x": float(row["X"]) if row.get("X") else None,
            "y": float(row["Y"]) if row.get("Y") else None,
            "food_items": row.get("FoodItems"),
            "schedule": row.get("Schedule"),
            "days_hours": row.get("dayshours"),
        }
    elif SODA_VERSION == "SODA2":
        return {
            "locationid": row.get("objectid"),
            "applicant": row.get("applicant"),
            "facility_type": row.get("facilitytype"),
            "cnn": row.get("cnn"),
            "location_description": row.get("locationdescription"),
            "address": row.get("address"),
            "block": row.get("block"),
            "lot": row.get("lot"),
            "permit": row.get("permit"),
            "status": row.get("status"),
            "latitude": float(row["latitude"]) if row.get("latitude") else None,
            "longitude": float(row["longitude"]) if row.get("longitude") else None,
            "x": float(row["x"]) if row.get("x") else None,
            "y": float(row["y"]) if row.get("y") else None,
            "food_items": row.get("fooditems"),
            "schedule": row.get("schedule"),
            "days_hours": row.get("dayshours"),
        }


def update_database(api_data, SODA_VERSION):
    """
    Update database using PostgreSQL UPSERT for maximum performance.
    Single bulk operation instead of row-by-row.
    """
    print(f"[{datetime.now()}] Starting UPSERT operation...")
    
    db = SessionLocal()
    try:
        if isinstance(api_data, list):
            rows = api_data
        else:
            rows = api_data.get("data", [])
        
        if not rows:
            print("No data rows in API response")
            return 0
        
        bulk_data = []
        for row in rows:
            try:
                truck_data = map_api_row_to_db(row, SODA_VERSION)
                if truck_data.get("locationid"):
                    bulk_data.append(truck_data)
            except Exception as e:
                print(f"ERROR processing row: {e}")
                continue
        
        if not bulk_data:
            print("No valid data to process")
            return 0
        
        stmt = insert(FoodTruck).values(bulk_data)
        update_dict = {
            c.name: c 
            for c in stmt.excluded 
            if c.name not in ['id', 'created_at']
        }
        
        stmt = stmt.on_conflict_do_update(
            index_elements=['locationid'], 
            set_=update_dict
        )
        
        db.execute(stmt)
        db.commit()        
        return len(bulk_data)
        
    except Exception as e:
        db.rollback()
        print(f"ERROR: Database update failed: {e}")
        raise
    finally:
        db.close()


def main():
    """Main cron job function"""
    print("="*60)
    print(f"Polling API for updates - {datetime.now()}")
    print("="*60)

    init_db_if_not_exists()
    
    api_data, SODA_VERSION = get_api_data()
    if not api_data:
        print("API polling failed. Exiting...")
        sys.exit(1)

    changed, current_hash = has_changes(api_data)
    if not changed:
        print("API polled. No changes detected.")
        sys.exit(0)

    try:
        if isinstance(api_data, list):
            record_count = len(api_data)
        else:
            record_count = len(api_data.get("data", []))
        
        update_database(api_data, SODA_VERSION)
        save_state(current_hash, record_count)
        print(f"API polled. {record_count} records updated.")
        sys.exit(0)
    except Exception as e:
        print(f"API polled. Sync failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()