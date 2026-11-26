from typing import List, Dict
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status
from app.utils.logger import logger
from app.utils.auth_utils import decode_access_token
import json
import asyncio
from app.redis_client import REDIS_AVAILABLE, redis_client_instance

router = APIRouter(prefix="/ws", tags=["WebSockets"])

class ConnectionManager:
    def __init__(self):
        # Map user_id -> List[WebSocket]
        self.active_connections: Dict[str, List[WebSocket]] = {}
        self.redis_pubsub = None

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
        logger.info(f"WebSocket connected for user {user_id}")

    def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        logger.info(f"WebSocket disconnected for user {user_id}")

    async def send_personal_message(self, message: dict, user_id: str):
        if user_id in self.active_connections:
            # Broadcast to all connections for this user (e.g. multiple tabs)
            dead_connections = []
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"Error sending WS message: {e}")
                    dead_connections.append(connection)
            
            # Cleanup dead connections
            for dead in dead_connections:
                self.disconnect(dead, user_id)

    async def broadcast_event(self, user_id: str, event_type: str, data: dict):
        """
        Broadcast an event to a user.
        If Redis is available, publish to Redis.
        Otherwise, send directly to local connections.
        """
        message = {"type": event_type, "data": data}
        
        if REDIS_AVAILABLE and redis_client_instance:
            try:
                # Publish to Redis channel
                channel = f"learning_updates:{user_id}"
                redis_client_instance.publish(channel, json.dumps(message))
            except Exception as e:
                logger.error(f"Redis publish failed: {e}. Falling back to local broadcast.")
                await self.send_personal_message(message, user_id)
        else:
            # Local broadcast
            await self.send_personal_message(message, user_id)

manager = ConnectionManager()

# Background task to listen to Redis if available
async def redis_listener():
    if not REDIS_AVAILABLE or not redis_client_instance:
        return

    pubsub = redis_client_instance.pubsub()
    # Subscribe to a pattern to catch all user updates? 
    # Or we just subscribe to all active users?
    # Pattern subscription is easier: learning_updates:*
    pubsub.psubscribe("learning_updates:*")
    
    logger.info("Started Redis PubSub listener for WebSockets")
    
    try:
        while True:
            message = pubsub.get_message(ignore_subscribe_messages=True)
            if message:
                channel = message['channel'] # e.g. learning_updates:123
                data = message['data']
                
                # Extract user_id from channel
                # channel might be bytes or str depending on decode_responses
                if isinstance(channel, bytes):
                    channel = channel.decode('utf-8')
                if isinstance(data, bytes):
                    data = data.decode('utf-8')
                
                user_id = channel.split(":")[-1]
                
                try:
                    parsed_data = json.loads(data)
                    # Send to local connections
                    await manager.send_personal_message(parsed_data, user_id)
                except json.JSONDecodeError:
                    logger.error(f"Invalid JSON from Redis: {data}")
            
            await asyncio.sleep(0.01) # Prevent CPU hogging
    except Exception as e:
        logger.error(f"Redis listener error: {e}")

@router.websocket("/learning-updates/{user_id}/{roadmap_id}")
async def websocket_endpoint(
    websocket: WebSocket, 
    user_id: str, 
    roadmap_id: str,
    token: str = Query(None)
):
    # Authenticate WebSocket connection
    if not token:
        logger.warning(f"WebSocket connection attempt without token for user {user_id}")
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    try:
        payload = decode_access_token(token)
        token_user_id = str(payload.get("user_id"))
        
        if token_user_id != user_id:
            logger.warning(f"WebSocket auth mismatch: Token user {token_user_id} tried to connect as {user_id}")
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
            
    except Exception as e:
        logger.error(f"WebSocket auth failed: {e}")
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await manager.connect(websocket, user_id)
    try:
        while True:
            # Keep connection alive, maybe handle incoming messages if needed
            # For now, just wait for disconnect
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket, user_id)

