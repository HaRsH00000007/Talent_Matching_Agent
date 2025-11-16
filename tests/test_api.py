import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_root():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "services" in data

def test_get_all_candidates():
    """Test getting all candidates"""
    response = client.get("/api/candidates")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_candidate_by_id():
    """Test getting specific candidate"""
    # First get all candidates to get a valid ID
    candidates_response = client.get("/api/candidates")
    candidates = candidates_response.json()
    
    if candidates:
        candidate_id = candidates[0]["id"]
        response = client.get(f"/api/candidates/{candidate_id}")
        assert response.status_code == 200
        assert response.json()["id"] == candidate_id

def test_get_candidate_not_found():
    """Test getting non-existent candidate"""
    response = client.get("/api/candidates/invalid_id")
    assert response.status_code == 404

def test_create_candidate():
    """Test creating new candidate"""
    new_candidate = {
        "name": "Test User",
        "position": "Test Developer",
        "skills": ["Python", "Testing"],
        "experience_years": 3,
        "total_ratings": 4.5,
        "projects_completed": 10,
        "availability": "available"
    }
    
    response = client.post("/api/candidates", json=new_candidate)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == new_candidate["name"]
    assert "id" in data

def test_analyze_srs():
    """Test SRS analysis endpoint"""
    request_data = {
        "srs": "Build a web application using Python and React with PostgreSQL database"
    }
    
    response = client.post("/api/analyze-srs", json=request_data)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "analysis" in data

def test_match_candidates():
    """Test matching endpoint"""
    request_data = {
        "srs": "Build a microservices application using Python, FastAPI, and Docker",
        "top_k": 5,
        "min_score": 0.5,
        "include_reasoning": False
    }
    
    response = client.post("/api/match", json=request_data)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "matches" in data
    assert isinstance(data["matches"], list)

def test_match_with_invalid_data():
    """Test matching with invalid request"""
    request_data = {
        "srs": "",  # Empty SRS
        "top_k": 5
    }
    
    response = client.post("/api/match", json=request_data)
    # Should fail validation
    assert response.status_code in [400, 422]

def test_candidate_stats():
    """Test candidate statistics endpoint"""
    response = client.get("/api/candidates/stats/overview")
    assert response.status_code == 200
    data = response.json()
    assert "total_candidates" in data
    assert "avg_experience" in data

def test_filter_candidates_by_skills():
    """Test filtering candidates by skills"""
    response = client.get("/api/candidates?skills=Python,FastAPI")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_filter_candidates_by_availability():
    """Test filtering candidates by availability"""
    response = client.get("/api/candidates?availability=available")
    assert response.status_code == 200
    candidates = response.json()
    for candidate in candidates:
        assert candidate["availability"] == "available"

# Run tests with: pytest tests/test_api.py -v