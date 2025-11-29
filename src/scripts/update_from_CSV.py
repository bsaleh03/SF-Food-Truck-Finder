"""
Script to populate the database from SF Food Trucks CSV file.
Handles field mapping between CSV columns and database schema.
"""

import csv
import sys
from pathlib import Path
from sqlalchemy.exc import IntegrityError

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.app.database import SessionLocal, engine, Base
from src.app.models.food_truck import FoodTruck


# CSV to Database field mapping
CSV_TO_DB_MAPPING = {
    "locationid": "locationid",
    "Applicant": "applicant",
    "FacilityType": "facility_type",
    "LocationDescription": "location_description",
    "Address": "address",
    "blocklot": None,  # May need to split
    "block": "block",
    "lot": "lot",
    "permit": "permit",
    "Status": "status",
    "FoodItems": "food_items",
    "X": "x",  # X coordinate
    "Y": "y",   # Y coordinate
    "Latitude": "latitude",
    "Longitude": "longitude",
    "Schedule": "schedule",
    "dayshours": "days_hours",
    "NOISent": None,  # Ignore
    "Approved": None,  # Ignore
    "Received": None,  # Ignore
    "PriorPermit": None,  # Ignore
    "ExpirationDate": None,  # Ignore
    "Location": None,  # Ignore (we have lat/long separately)
    "cnn": "cnn",
}


def clean_value(value):
    """Clean CSV value - handle empty strings, strip whitespace"""
    if value is None:
        return None
    value = str(value).strip()
    return value if value and value.lower() != 'nan' else None


def parse_float(value):
    """Safely parse float value"""
    try:
        return float(value) if value else None
    except (ValueError, TypeError):
        return None


def map_csv_row_to_db(row):
    """
    Map a CSV row to database fields.
    
    Args:
        row: Dictionary with CSV column names as keys
        
    Returns:
        Dictionary with database field names as keys
    """
    db_data = {}
    
    for csv_field, db_field in CSV_TO_DB_MAPPING.items():
        if db_field is None:  # Skip fields we don't want
            continue
            
        if csv_field in row:
            value = clean_value(row[csv_field])
            
            # Special handling for coordinates
            if db_field in ['latitude', 'longitude', 'x', 'y']:
                value = parse_float(value)
            
            db_data[db_field] = value
    
    return db_data


def load_csv_to_database(csv_file_path, skip_duplicates=True):
    """
    Load food truck data from CSV file into database.
    
    Args:
        csv_file_path: Path to CSV file
        skip_duplicates: If True, skip records with existing locationid
        
    Returns:
        Tuple of (added_count, updated_count, skipped_count, error_count)
    """
    db = SessionLocal()
    
    added = 0
    updated = 0
    skipped = 0
    errors = 0
    
    try:
        with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
            # Use DictReader to map columns by name
            reader = csv.DictReader(csvfile)
            
            print(f"📂 Reading CSV file: {csv_file_path}")
            print(f"📋 CSV Columns: {reader.fieldnames}\n")
            
            for row_num, row in enumerate(reader, start=2):  # Start at 2 (after header)
                try:
                    # Map CSV fields to database fields
                    db_data = map_csv_row_to_db(row)
                    
                    # Skip if no locationid
                    if not db_data.get('locationid'):
                        print(f"⚠️  Row {row_num}: Skipping - no locationid")
                        skipped += 1
                        continue
                    
                    # Check if record already exists
                    existing = db.query(FoodTruck).filter(
                        FoodTruck.locationid == db_data['locationid']
                    ).first()
                    
                    if existing:
                        if skip_duplicates:
                            skipped += 1
                            if skipped % 100 == 0:
                                print(f"⏭️  Skipped {skipped} duplicates...")
                        else:
                            # Update existing record
                            for key, value in db_data.items():
                                setattr(existing, key, value)
                            updated += 1
                            if updated % 100 == 0:
                                print(f"🔄 Updated {updated} records...")
                    else:
                        # Create new record
                        new_truck = FoodTruck(**db_data)
                        db.add(new_truck)
                        added += 1
                        
                        if added % 100 == 0:
                            print(f"✅ Added {added} records...")
                            db.commit()  # Commit in batches
                    
                except Exception as e:
                    print(f"❌ Error on row {row_num}: {e}")
                    errors += 1
                    db.rollback()
                    continue
            
            # Final commit
            db.commit()
            
    except FileNotFoundError:
        print(f"❌ Error: CSV file not found: {csv_file_path}")
        return 0, 0, 0, 1
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        db.rollback()
        return 0, 0, 0, 1
    finally:
        db.close()
    
    return added, updated, skipped, errors


def print_summary(added, updated, skipped, errors):
    """Print import summary"""
    print("\n" + "="*50)
    print("📊 IMPORT SUMMARY")
    print("="*50)
    print(f"✅ Added:    {added:,} records")
    print(f"🔄 Updated:  {updated:,} records")
    print(f"⏭️  Skipped:  {skipped:,} records (duplicates)")
    print(f"❌ Errors:   {errors:,} records")
    print(f"📈 Total:    {added + updated + skipped:,} records processed")
    print("="*50)


def main():
    """Main function to run the CSV import"""
    print("🚚 Food Truck Database CSV Importer")
    print("="*50)
    
    # Get CSV file path from command line or use default
    if len(sys.argv) > 1:
        csv_path = sys.argv[1]
    else:
        # Default path - adjust as needed
        csv_path = "data/Mobile_Food_Facility_Permit.csv"
    
    print(f"📂 CSV File: {csv_path}")
    
    # Ask to skip duplicates
    skip_dupes = True
    if len(sys.argv) > 2:
        skip_dupes = sys.argv[2].lower() != 'update'
    
    mode = "Skipping" if skip_dupes else "Updating"
    print(f"🔧 Mode: {mode} duplicates\n")
    
    # Run import
    added, updated, skipped, errors = load_csv_to_database(csv_path, skip_dupes)
    
    # Print summary
    print_summary(added, updated, skipped, errors)
    
    # Verify database
    db = SessionLocal()
    total_count = db.query(FoodTruck).count()
    db.close()
    
    print(f"\n💾 Total records in database: {total_count:,}")
    print("✅ Import complete!\n")


if __name__ == "__main__":
    main()

