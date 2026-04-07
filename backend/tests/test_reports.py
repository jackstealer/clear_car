"""Tests for reports router."""
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_root():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_create_report_invalid_vehicle_number():
    """Test creating report with invalid vehicle number."""
    response = client.post(
        "/api/v1/report/create",
        json={"vehicle_number": "INVALID"}
    )
    assert response.status_code in [400, 422]
