import pytest
from fastapi.testclient import TestClient
from app.utils.auth_utils import create_access_token

def test_websocket_missing_token(client: TestClient, test_user):
    # Should fail with 403 or disconnect
    # TestClient raises WebSocketDisconnect if connection is closed during handshake or immediately
    with pytest.raises(Exception): 
        with client.websocket_connect(f"/ws/learning-updates/{test_user.id}/1") as websocket:
            pass

def test_websocket_valid_token(client: TestClient, test_user):
    token = create_access_token(data={"sub": test_user.email, "user_id": test_user.id})
    # Should connect successfully
    with client.websocket_connect(f"/ws/learning-updates/{test_user.id}/1?token={token}") as websocket:
        pass

def test_websocket_wrong_user(client: TestClient, test_user):
    token = create_access_token(data={"sub": test_user.email, "user_id": test_user.id})
    wrong_user_id = test_user.id + 1
    # Should fail because token user_id doesn't match path user_id
    with pytest.raises(Exception):
        with client.websocket_connect(f"/ws/learning-updates/{wrong_user_id}/1?token={token}") as websocket:
            pass

def test_websocket_invalid_token(client: TestClient, test_user):
    token = "invalid_token"
    with pytest.raises(Exception):
        with client.websocket_connect(f"/ws/learning-updates/{test_user.id}/1?token={token}") as websocket:
            pass
