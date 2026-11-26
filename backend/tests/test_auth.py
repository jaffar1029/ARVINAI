def test_update_profile(client, auth_headers):
    # Update profile
    update_data = {
        "full_name": "Updated Name",
        "target_role": "Senior Developer"
    }
    response = client.put("/auth/me", json=update_data, headers=auth_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Name"
    assert data["target_role"] == "Senior Developer"

    # Verify persistence
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Name"
    assert data["target_role"] == "Senior Developer"


def test_update_profile_partial(client, auth_headers):
    # Update only full_name
    update_data = {
        "full_name": "Partial Update"
    }
    response = client.put("/auth/me", json=update_data, headers=auth_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Partial Update"
    # target_role should remain unchanged (default is "Developer" from conftest fixture)
    assert data["target_role"] == "Developer"
