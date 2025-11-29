from sqlalchemy import Column, Integer, String, Float, DateTime

from sqlalchemy.sql import func
from ..database import Base


class FoodTruck(Base):
    """SQLAlchemy model for food truck data"""
    
    __tablename__ = "food_trucks"

    id = Column(Integer, primary_key=True, index=True)
    
    locationid = Column(String, unique=True, index=True) 
    applicant = Column(String, index=True)  
    facility_type = Column(String) 

    cnn = Column(String) #Some trucks have CNNs of 0
    
    location_description = Column(String)
    address = Column(String, index=True)
    block = Column(String)
    lot = Column(String)
    permit = Column(String)
    status = Column(String, index=True)  
    
    latitude = Column(Float, index=True)
    longitude = Column(Float, index=True)

    x = Column(Float) #Adding these columns for compatibility with other GPS systems
    y = Column(Float)
    
    food_items = Column(String)
    schedule = Column(String)
    days_hours = Column(String) 

       
    def __repr__(self):
        return f"<FoodTruck(id={self.id}, applicant='{self.applicant}', status='{self.status}')>"

