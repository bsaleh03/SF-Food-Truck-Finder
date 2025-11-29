"""Unit tests for name search endpoint"""
import pytest
from unittest.mock import MagicMock
from src.app.database import get_db


@pytest.mark.unit
class TestNameEndpoint:
    """Unit tests for /search/name endpoint"""

    def test_name_search_exact_match(self, client, sample_food_truck):
        """Test exact name match"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_filter.all.return_value = [sample_food_truck]
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/name?name=Test Taco Truck")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1
        assert data["trucks"][0]["applicant"] == "Test Taco Truck"

    def test_name_search_case_insensitive(self, client, sample_food_truck):
        """Test case-insensitive name search"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_filter.all.return_value = [sample_food_truck]
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/name?name=test taco truck")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1

    def test_name_search_partial_match(self, client, sample_food_truck):
        """Test partial name matching"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        
        # First call (exact match) returns empty
        # Second call (partial match) returns the truck
        mock_filter.all.side_effect = [[], [sample_food_truck]]
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/name?name=Taco")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1

    def test_name_search_no_results(self, client):
        """Test search with no matching trucks"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_filter.all.return_value = []
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/name?name=Nonexistent")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 0
        assert data["trucks"] == []

    def test_name_search_with_status_filter(self, client, multiple_food_trucks):
        """Test name search with status filter"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        
        # Return only APPROVED trucks
        approved_trucks = [t for t in multiple_food_trucks if t.status == "APPROVED"]
        mock_filter.all.return_value = approved_trucks
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/name?name=Truck&status=APPROVED")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        for truck in data["trucks"]:
            assert truck["status"] == "APPROVED"

    def test_name_search_multiple_statuses(self, client, multiple_food_trucks):
        """Test name search with multiple status values"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_filter.all.return_value = multiple_food_trucks
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/name?name=Truck&status=APPROVED&status=REQUESTED")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] > 0

    def test_name_search_database_error(self, client):
        """Test handling of database errors"""
        from sqlalchemy.exc import SQLAlchemyError
        
        mock_db = MagicMock()
        mock_db.query.side_effect = SQLAlchemyError("Database error")
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/name?name=Test")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 500
        assert "database error" in response.json()["detail"].lower()

    def test_name_search_with_all_statuses(self, client, multiple_food_trucks):
        """Test name search returns all statuses by default"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_filter.all.return_value = multiple_food_trucks
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/name?name=Truck")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        # Should include trucks with different statuses
        statuses = {truck["status"] for truck in data["trucks"]}
        assert len(statuses) > 1

