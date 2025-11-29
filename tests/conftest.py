"""Shared pytest fixtures for all tests"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, MagicMock
from src.app.main import app
from src.app.models.food_truck import FoodTruck


@pytest.fixture
def client():
    """Create a test client for the FastAPI app"""
    return TestClient(app)


@pytest.fixture
def mock_db_session(mocker):
    """Create a mock database session"""
    mock_session = MagicMock()
    return mock_session


@pytest.fixture
def sample_food_truck():
    """Create a sample FoodTruck model instance for testing"""
    return FoodTruck(
        id=1,
        locationid="12345",
        applicant="Test Taco Truck",
        facility_type="Truck",
        cnn="123",
        location_description="Test Location",
        address="123 Test Street",
        block="100",
        lot="001",
        permit="TEST-001",
        status="APPROVED",
        latitude=37.7749,
        longitude=-122.4194,
        x=6000000.0,
        y=2100000.0,
        food_items="Tacos: Burritos: Quesadillas",
        schedule="http://example.com/schedule",
        days_hours="Mo-Fr:10AM-8PM"
    )


@pytest.fixture
def multiple_food_trucks():
    """Create multiple FoodTruck instances for testing"""
    trucks = []
    for i in range(5):
        truck = FoodTruck(
            id=i + 1,
            locationid=f"truck-{i+1}",
            applicant=f"Truck {i+1}",
            facility_type="Truck",
            status="APPROVED" if i % 2 == 0 else "REQUESTED",
            latitude=37.7749 + (i * 0.001),
            longitude=-122.4194 + (i * 0.001),
            address=f"{i*100} Market Street",
            food_items="Food"
        )
        trucks.append(truck)
    return trucks


@pytest.fixture
def mock_osrm_response():
    """Mock a successful OSRM API response"""
    return {
        'code': 'Ok',
        'distances': [[0, 1000, 1500, 2000, 2500, 3000]],
        'durations': [[0, 120, 180, 240, 300, 360]]
    }


@pytest.fixture
def mock_osrm_error_response():
    """Mock a failed OSRM API response"""
    return {
        'code': 'Error',
        'message': 'No route found'
    }

