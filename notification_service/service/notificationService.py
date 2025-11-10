import asyncio
import json
import os
import cv2
from kafka import KafkaConsumer
import numpy as np
from shared.model.notification.notification import Notification
from repository.notificationRepository import NotificationRepository
from shared.database.users_db import get_users_db







KAFKA_BROKER = "localhost:9092"
KAFKA_TOPIC = "notification_topic"
# THE IMAGE PATH WHERE THE IMAGES WILL BE SAVED
IMAGES_PATH = "../notification_service/frames_with_detection/"

# RUN KAFKA CONSUMER IN A SEPARATE THREAD
async def run_kafka_consumer(loop, connected_clients):
    # Run Kafka consumer in a separate thread to not block the event loop
    await loop.run_in_executor(None, lambda: consume_kafka_messages(loop, connected_clients))

# CONSUME KAFKA MESSAGES IN A SEPARATE THREAD
def consume_kafka_messages(loop, connected_clients):
    consumer = KafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        value_deserializer=lambda x: json.loads(x.decode('utf-8')),
        auto_offset_reset="latest",
        group_id="notification_service",  # Add consumer group ID
        enable_auto_commit=True,
    )
    
    print(f"Kafka consumer started, listening on topic: {KAFKA_TOPIC}")
    
    for message in consumer:
        data = message.value
        print(f"Received message: {data.get('frame_id')}")
        
        # Process the message in the event loop
        asyncio.run_coroutine_threadsafe(process_message(data, connected_clients, loop), loop)

# PROCESS KAFKA MESSAGE
async def process_message(data, connected_clients, loop):
    try:
        # Save the image once - synchronously
        image_path = save_image(
            data.get("frame"),
            data.get("sector_id"),
            data.get("frame_id")
        )
        
        # If the image wasn't saved successfully, stop processing
        if image_path is None:
            print(f"Failed to save image for frame_id: {data.get('frame_id')}")
            return
            
        # Convert absolute path to relative path for web access - fix path format
        web_path = image_path.replace(IMAGES_PATH, "frames_with_detection/")
        
        # Remove any leading slash to avoid double slashes
        if web_path.startswith('/'):
            web_path = web_path[1:]
            
        print(f"Web path for image: {web_path}")
        
        # Add the web path to the data
        data["image_path"] = web_path
        
        # Save notification to database
        await save_notification_to_db(data)
        
        # Broadcast to all connected WebSocket clients
        await broadcast_to_clients(data, connected_clients)
        
    except Exception as e:
        print(f"Error processing message: {e}")




# SAVE NOTIFICATION TO THE DATABASE
async def save_notification_to_db(data):

    try:
        db_gen = get_users_db()
        db = await anext(db_gen)
        repository = NotificationRepository(db)

        # Convert confidence to string if it's a float
        confidence = data.get("confidence")
        if isinstance(confidence, float):
            confidence = str(confidence)

        notification = Notification(
            detection_time=data.get("detection_date"),
            camera_id=int(data.get("camera_id")),
            sector_id=data.get("sector_id"),
            frame_id=data.get("frame_id"),
            label=data.get("label"),
            confidence=confidence, 
            camera_reference=data.get("reference"),
            image_path=data.get("image_path"),
        )

        await repository.create(notification)
        print(f"Notification saved to database: {notification.frame_id}")
    except Exception as e:
        print(f"Error saving notification to database: {e}")
    finally:
        if db is not None:
            await db.close()

# SEND NOTIFICATION THROUGH THE WEBSOCKET TO THE CLIENTS
async def broadcast_to_clients(data, connected_clients):
    disconnected = []
    
    for client in connected_clients:
        try:
            await client.send_json({
                "detection_date": data.get("detection_date"),
                "camera_id": data.get("camera_id"),
                "frame_sent_time": data.get("frame_sent_time"),
                "sector_id": data.get("sector_id"),
                "frame_id": data.get("frame_id"),
                "label": data.get("label"),
                "confidence": data.get("confidence"),
                "image_path": data.get("image_path"),
                "reference": data.get("reference"),
            })
            print(f"Notification sent to client")
        except Exception as e:
            print(f"Error sending notification to client: {e}")
            disconnected.append(client)
    
    # Remove disconnected clients
    for client in disconnected:
        if client in connected_clients:
            connected_clients.remove(client)

# SAVE THE IMAGE TO THE SERVER AND RETURN THE IMAGE PATH - Synchronous version
def save_image(image_hex_string, sector_id, frame_id):
    if not image_hex_string:
        print("No image data provided")
        return None
        
    # Create the directory if it doesn't exist
    sector_dir = os.path.join(IMAGES_PATH, str(sector_id))
    os.makedirs(sector_dir, exist_ok=True)
    
    try:
        # Define full image path
        image_path = os.path.join(sector_dir, f"{frame_id}.jpg")
        
        # Convert hex string back to bytes
        image_bytes = bytes.fromhex(image_hex_string)
        
        # Convert bytes to NumPy array
        np_arr = np.frombuffer(image_bytes, np.uint8)
        
        # Decode image
        image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if image is None:
            print("Failed to decode image.")
            return None
        
        # Save image directly (synchronous)
        success = cv2.imwrite(image_path, image)
        if not success:
            print("Failed to write image to disk.")
            return None
            
        print(f"Image saved to {image_path}")
        return image_path
    except Exception as e:
        print(f"Error saving image: {e}")
        return None
