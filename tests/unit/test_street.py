"""Unit tests for street search endpoint"""
import pytest
from unittest.mock import MagicMock
from src.app.database import get_db


@pytest.mark.unit
class TestStreetEndpoint:
    """Unit tests for /search/street endpoint"""

    def test_street_search_success(self, client, sample_food_truck):
        """Test successful street search"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_filter.all.return_value = [sample_food_truck]
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/street?street=Test Street")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1
        assert "Test Street" in data["trucks"][0]["address"]

    def test_street_search_case_insensitive(self, client, sample_food_truck):
        """Test case-insensitive street search"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_filter.all.return_value = [sample_food_truck]
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/street?street=test street")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1

    def test_street_search_partial_match(self, client, multiple_food_trucks):
        """Test partial street name matching"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        market_trucks = [t for t in multiple_food_trucks if "Market" in t.address]
        mock_filter.all.return_value = market_trucks
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/street?street=Market") 
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] > 0
        for truck in data["trucks"]:
            assert "Market" in truck["address"]

    def test_street_search_no_results(self, client):
        """Test search with no matching streets"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_filter.all.return_value = []
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/street?street=Nonexistent Avenue")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 0
        assert data["trucks"] == []

    def test_street_search_with_status_filter(self, client, multiple_food_trucks):
        """Test street search with status filter"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        
        # Return only APPROVED trucks
        approved_trucks = [t for t in multiple_food_trucks if t.status == "APPROVED"]
        mock_filter.all.return_value = approved_trucks
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/street?street=Market&status=APPROVED")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        for truck in data["trucks"]:
            assert truck["status"] == "APPROVED"

    def test_street_search_multiple_statuses(self, client, multiple_food_trucks):
        """Test street search with multiple status values"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_filter.all.return_value = multiple_food_trucks
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/street?street=Market&status=APPROVED&status=REQUESTED")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] > 0

    def test_street_search_database_error(self, client):
        """Test handling of database errors"""
        from sqlalchemy.exc import SQLAlchemyError
        
        mock_db = MagicMock()
        mock_db.query.side_effect = SQLAlchemyError("Database connection failed")
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/street?street=Market")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 500
        assert "database error" in response.json()["detail"].lower()

    def test_street_search_returns_multiple_trucks(self, client, multiple_food_trucks):
        """Test that street search can return multiple trucks"""
        mock_db = MagicMock()
        mock_query = mock_db.query.return_value
        mock_filter = mock_query.filter.return_value
        mock_filter.all.return_value = multiple_food_trucks
        
        client.app.dependency_overrides[get_db] = lambda: mock_db
        
        response = client.get("/search/street?street=Market")
        
        client.app.dependency_overrides.clear()
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == len(multiple_food_trucks)
        assert len(data["trucks"]) == len(multiple_food_trucks)

