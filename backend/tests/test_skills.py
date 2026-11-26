from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.skill import UserSkill


def test_get_skills_empty(client: TestClient, auth_headers: dict):
    response = client.get("/skills/", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == []


def test_create_skill(client: TestClient, auth_headers: dict):
    data = {"skill_name": "Python", "proficiency_level": 80, "source": "manual"}
    response = client.post("/skills/", json=data, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["skill_name"] == "Python"
    assert response.json()["proficiency_level"] == 80


def test_create_duplicate_skill(client: TestClient, auth_headers: dict):
    data = {"skill_name": "Python", "proficiency_level": 80}
    client.post("/skills/", json=data, headers=auth_headers)
    response = client.post("/skills/", json=data, headers=auth_headers)
    assert response.status_code == 400


def test_update_skill(client: TestClient, auth_headers: dict, db: Session, test_user):
    # Create skill directly in DB
    skill = UserSkill(user_id=test_user.id, skill_name="Java", proficiency_level=50)
    db.add(skill)
    db.commit()
    db.refresh(skill)

    data = {"proficiency_level": 90}
    response = client.put(f"/skills/{skill.id}", json=data, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["proficiency_level"] == 90


def test_delete_skill(client: TestClient, auth_headers: dict, db: Session, test_user):
    skill = UserSkill(user_id=test_user.id, skill_name="C++", proficiency_level=50)
    db.add(skill)
    db.commit()
    db.refresh(skill)

    response = client.delete(f"/skills/{skill.id}", headers=auth_headers)
    assert response.status_code == 204

    # Verify deletion
    response = client.get("/skills/", headers=auth_headers)
    assert len(response.json()) == 0
