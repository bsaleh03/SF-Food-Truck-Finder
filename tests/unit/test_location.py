"""Unit tests for location search endpoint"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from src.app.routers.location import find_nearest_food_trucks
from src.app.database import get_db


@pytest.mark.unit
class TestLocationEndpoint:
    """Unit tests for /search/location endpoint"""

    def test_location_search_success(self, client, mocker, multiple_food_trucks):
        """Test successful location search with mocked database"""
        # Mock the database dependency
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_order = mock_filter.order_by.return_value
        mock_order.limit.return_value.all.return_value = multiple_food_trucks[:3]
        
        # Mock OSRM API call
        mock_osrm_response = MagicMock()
        mock_osrm_response.json.return_value = {
            'code': 'Ok',
            'distances': [[0, 1000, 1500, 2000]]
        }
        
        # Override the database dependency
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        with patch('src.app.routers.location.requests.get', return_value=mock_osrm_response):
            response = client.get("/search/location?latitude=37.7749&longitude=-122.4194")
        
        # Cleanup
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert "trucks" in data
        assert "count" in data
        assert data["count"] > 0

    def test_location_search_with_status_filter(self, client, mocker, multiple_food_trucks):
        """Test location search with status filter"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_order = mock_filter.order_by.return_value
        
        # Return only APPROVED trucks
        approved_trucks = [t for t in multiple_food_trucks if t.status == "APPROVED"]
        mock_order.limit.return_value.all.return_value = approved_trucks
        
        mock_osrm_response = MagicMock()
        mock_osrm_response.json.return_value = {
            'code': 'Ok',
            'distances': [[0, 1000, 1500]]
        }
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        with patch('src.app.routers.location.requests.get', return_value=mock_osrm_response):
            response = client.get("/search/location?latitude=37.7749&longitude=-122.4194&status=APPROVED")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        for truck in data["trucks"]:
            assert truck["status"] == "APPROVED"

    def test_location_search_invalid_latitude(self, client):
        """Test validation rejects invalid latitude"""
        response = client.get("/search/location?latitude=999&longitude=-122.4194")
        assert response.status_code == 422

    def test_location_search_invalid_longitude(self, client):
        """Test validation rejects invalid longitude"""
        response = client.get("/search/location?latitude=37.7749&longitude=999")
        assert response.status_code == 422

    def test_location_search_no_results(self, client, mocker):
        """Test location search returns empty when no trucks found"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_order = mock_filter.order_by.return_value
        mock_order.limit.return_value.all.return_value = []
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/location?latitude=37.7749&longitude=-122.4194")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 0
        assert data["trucks"] == []

    def test_location_search_osrm_fallback(self, client, mocker, multiple_food_trucks):
        """Test that OSRM failure falls back to straight-line distance"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_order = mock_filter.order_by.return_value
        mock_order.limit.return_value.all.return_value = multiple_food_trucks
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        # Mock OSRM to raise an exception
        with patch('src.app.routers.location.requests.get', side_effect=Exception("Network error")):
            response = client.get("/search/location?latitude=37.7749&longitude=-122.4194")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        # Should return first 5 trucks from the 20 candidates
        assert data["count"] == 5

    def test_location_search_osrm_invalid_response(self, client, mocker, multiple_food_trucks):
        """Test handling of invalid OSRM response"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_order = mock_filter.order_by.return_value
        mock_order.limit.return_value.all.return_value = multiple_food_trucks
        
        mock_osrm_response = MagicMock()
        mock_osrm_response.json.return_value = {'code': 'NoRoute'}
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        with patch('src.app.routers.location.requests.get', return_value=mock_osrm_response):
            response = client.get("/search/location?latitude=37.7749&longitude=-122.4194")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        # Should fall back to straight-line distance
        assert data["count"] == 5

    def test_location_search_database_error(self, client, mocker):
        """Test handling of database errors"""
        from sqlalchemy.exc import SQLAlchemyError
        
        mock_db = MagicMock()
        mock_db.query.side_effect = SQLAlchemyError("Database connection failed")
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/location?latitude=37.7749&longitude=-122.4194")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 500
        assert "database error" in response.json()["detail"].lower()

