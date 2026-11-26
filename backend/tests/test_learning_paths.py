"""
Tests for learning path API endpoints.
"""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@patch("app.api.learning_paths.run_agent_workflow")
def test_generate_learning_path(mock_run_agent, auth_headers, db):
    """Test generating a learning path."""
    # Mock the agent workflow response
    mock_run_agent.return_value = {
        "learning_path": {
            "total_weeks": 2,
            "weekly_plan": [
                {
                    "week": 1,
                    "skills": ["Python"],
                    "milestones": ["Learn syntax"],
                    "estimated_hours": 10,
                    "resources": [{"title": "Python 101", "url": "http://test.com"}]
                },
                {
                    "week": 2,
                    "skills": ["FastAPI"],
                    "milestones": ["Build API"],
                    "estimated_hours": 10,
                    "resources": []
                }
            ]
        }
    }

    response = client.post(
        "/learning-paths/generate",
        json={
            "target_role": "Backend Developer",
            "current_skills": [{"skill_name": "Python", "proficiency_level": 50}],
            "time_commitment_hours_per_week": 10
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["target_role"] == "Backend Developer"
    assert len(data["milestones"]) == 2
    
    # Check first milestone resources
    m1 = data["milestones"][0]
    assert m1["skill_name"] == "Python"
    assert len(m1["resources"]) == 1
    assert m1["resources"][0]["title"] == "Python 101"


def test_get_learning_paths(auth_headers):
    """Test getting learning paths."""
    response = client.get("/learning-paths/", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)
