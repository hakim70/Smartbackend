# from fastapi import FastAPI, WebSocket, WebSocketDisconnect
# from aiokafka import AIOKafkaConsumer
# import json
# from contextlib import asynccontextmanager
# import uvicorn 
# from fastapi.middleware.cors import CORSMiddleware


# # Kafka Configuration
# KAFKA_BROKER = "localhost:9092"
# CAMERA_TOPICS = [f"frames_processed_{i}" for i in range(10)] 

# # Dictionary to store Kafka consumers
# consumers = {}

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     """Initialize Kafka consumers on startup and clean up on shutdown."""
#     global consumers
#     try:
#         print("Initializing Kafka consumers...")
#         consumers = {
#             topic: AIOKafkaConsumer(
#                 topic,
#                 bootstrap_servers=KAFKA_BROKER,
#                 value_deserializer=lambda x: json.loads(x.decode('utf-8')),
#                 auto_offset_reset="latest",
#                 group_id=f"consumer_{topic}"
#             )
#             for topic in CAMERA_TOPICS
#         }

#         print("Starting Kafka consumers...")
#         for consumer in consumers.values():
#             await consumer.start()

#         yield
#     except Exception as e:
#         print(f"Error during lifespan initialization: {e}")
#     finally:
#         print("Stopping Kafka consumers...")
#         for consumer in consumers.values():
#             await consumer.stop()

# app = FastAPI(lifespan=lifespan)



# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )



# @app.websocket("/ws/stream/{frame_processed_id}")
# async def websocket_stream(websocket: WebSocket, frame_processed_id: str):
#     """WebSocket endpoint to stream video frames."""
#     topic = f"frames_processed_{frame_processed_id}"
#     if topic not in consumers:
#         await websocket.close(reason=f"Topic {topic} not found")
#         return

#     consumer = consumers[topic]
#     await websocket.accept()

#     try:
#         async for message in consumer:
#             frame = message.value.get("frame", None)
#             if not frame:
#                 continue

#             # Send the frame as binary data over WebSocket
#             frame_bytes = bytes.fromhex(frame)
#             await websocket.send_bytes(frame_bytes)
#     except WebSocketDisconnect:
#         print(f"WebSocket disconnected for topic: {topic}")
#     except Exception as e:
#         print(f"Error streaming topic {topic}: {e}")





# @app.get("/health")
# def status():
#     return {"message": "Streamer is up and running"}



# if __name__ == "__main__":
#     uvicorn.run("streamer:app", host="0.0.0.0", port=8003, reload=True)


from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from aiokafka import AIOKafkaConsumer
import json
import logging
import sys
from contextlib import asynccontextmanager
import uvicorn 
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Set, Optional, List
import asyncio
from dataclasses import dataclass, field
from datetime import datetime
import httpx

# Configuration du logging (compatible Windows)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('streamer_debug.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# Kafka Configuration
KAFKA_BROKER = "localhost:9092"

@dataclass
class StreamerStats:
    """Statistiques de streaming par caméra"""
    total_frames_received: int = 0
    total_frames_sent: int = 0
    failed_sends: int = 0
    active_connections: int = 0
    last_frame_time: Optional[datetime] = None
    avg_frame_size_mb: float = 0.0
    total_frame_size_mb: float = 0.0
    fps_actual: float = 0.0
    last_10_intervals: List[float] = field(default_factory=list)

# Variables globales
consumers: Dict[str, AIOKafkaConsumer] = {}
active_connections: Dict[str, Set[WebSocket]] = {}
streamer_stats: Dict[str, StreamerStats] = {}

async def fetch_cameras():
    """Récupérer la liste des caméras dynamiquement"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            logger.info("FETCH_CAMERAS: Récupération des caméras...")
            resp = await client.get("http://127.0.0.1:8006/camera/get_all")
            
            if resp.status_code == 404:
                logger.warning("WARNING: Aucune caméra trouvée (404)")
                return []
            
            resp.raise_for_status()
            cameras = resp.json()
            logger.info(f"SUCCESS: {len(cameras)} caméras récupérées")
            return cameras
            
    except Exception as e:
        logger.error(f"ERROR: Erreur récupération caméras: {e}")
        return []

def get_camera_topics() -> List[str]:
    """Générer la liste des topics basée sur les caméras disponibles"""
    # Pour le moment, on garde une approche statique étendue
    # En production, vous pourriez utiliser fetch_cameras() pour être dynamique
    return [f"frames_processed_{i}" for i in range(1, 21)]  # Support jusqu'à 20 caméras

def update_streaming_stats(camera_id: str, frame_size_mb: float, sent_successfully: bool):
    """Mettre à jour les statistiques de streaming"""
    if camera_id not in streamer_stats:
        streamer_stats[camera_id] = StreamerStats()
    
    stats = streamer_stats[camera_id]
    stats.total_frames_received += 1
    
    if sent_successfully:
        stats.total_frames_sent += 1
        stats.total_frame_size_mb += frame_size_mb
        stats.avg_frame_size_mb = stats.total_frame_size_mb / stats.total_frames_sent
        
        # Calcul FPS
        current_time = datetime.now()
        if stats.last_frame_time:
            interval = (current_time - stats.last_frame_time).total_seconds()
            stats.last_10_intervals.append(interval)
            if len(stats.last_10_intervals) > 10:
                stats.last_10_intervals.pop(0)
            avg_interval = sum(stats.last_10_intervals) / len(stats.last_10_intervals)
            stats.fps_actual = 1 / avg_interval if avg_interval > 0 else 0
        
        stats.last_frame_time = current_time
    else:
        stats.failed_sends += 1

async def create_kafka_consumer(topic: str) -> AIOKafkaConsumer:
    """Créer un consumer Kafka avec configuration optimisée pour Version 2"""
    try:
        consumer = AIOKafkaConsumer(
            topic,
            bootstrap_servers=KAFKA_BROKER,
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),
            auto_offset_reset="latest",
            group_id=f"streamer_consumer_{topic}",
            # Configuration optimisée pour les 25 FPS de la Version 2
            fetch_max_wait_ms=100,  # Réduction du délai pour plus de réactivité
            fetch_max_bytes=10485760,  # 10MB pour gérer les frames optimisées
            max_partition_fetch_bytes=5242880,  # 5MB par partition
            session_timeout_ms=30000,
            heartbeat_interval_ms=10000,
            # Optimisations pour le streaming temps réel
            enable_auto_commit=True,
            auto_commit_interval_ms=1000
        )
        
        await consumer.start()
        logger.info(f"SUCCESS: Consumer créé pour topic: {topic}")
        return consumer
        
    except Exception as e:
        logger.error(f"ERROR: Erreur création consumer pour {topic}: {e}")
        raise

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize Kafka consumers on startup and clean up on shutdown."""
    global consumers, active_connections
    
    logger.info("APP_START: Initialisation du service de streaming")
    
    try:
        # Génération dynamique des topics
        camera_topics = get_camera_topics()
        logger.info(f"TOPICS: Initialisation de {len(camera_topics)} topics")
        
        # Initialisation des consumers
        logger.info("KAFKA_INIT: Initialisation des consumers Kafka...")
        for topic in camera_topics:
            try:
                consumer = await create_kafka_consumer(topic)
                consumers[topic] = consumer
                active_connections[topic] = set()
                
                # Initialisation des stats
                camera_id = topic.replace("frames_processed_", "")
                streamer_stats[camera_id] = StreamerStats()
                
            except Exception as e:
                logger.error(f"ERROR: Échec initialisation consumer {topic}: {e}")
                continue

        logger.info(f"SUCCESS: {len(consumers)} consumers Kafka démarrés")
        yield
        
    except Exception as e:
        logger.error(f"ERROR: Erreur durant l'initialisation: {e}")
        yield
    finally:
        logger.info("APP_STOP: Arrêt des consumers Kafka...")
        for topic, consumer in consumers.items():
            try:
                await consumer.stop()
                logger.info(f"STOPPED: Consumer {topic} arrêté")
            except Exception as e:
                logger.error(f"ERROR: Erreur arrêt consumer {topic}: {e}")

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def process_and_stream_frame(message, websockets: Set[WebSocket], camera_id: str):
    """Traiter et diffuser une frame vers les WebSockets connectées"""
    try:
        frame_data = message.value
        
        # Validation des champs requis (compatible Version 2)
        required_fields = ["frame", "camera_id"]
        if not all(field in frame_data for field in required_fields):
            logger.warning(f"WARNING: Champs manquants dans message camera {camera_id}")
            return
        
        frame_hex = frame_data.get("frame")
        if not frame_hex:
            logger.warning(f"WARNING: Frame vide pour camera {camera_id}")
            return
        
        # Extraction des métadonnées Version 2 (optionnelles)
        frame_id = frame_data.get("frame_id", "unknown")
        processing_time = frame_data.get("processing_time", 0)
        detections = frame_data.get("detections", [])
        has_detections = frame_data.get("has_detections", False)
        detection_count = frame_data.get("detection_count", 0)
        
        # Calcul de la taille de frame
        frame_size_bytes = len(frame_hex) // 2  # hex to bytes
        frame_size_mb = frame_size_bytes / (1024 * 1024)
        
        # Log périodique pour le monitoring
        if int(frame_id) % 50 == 0:  # Log toutes les 50 frames
            detection_info = f" - {detection_count} détection(s)" if has_detections else ""
            logger.info(f"STREAMING: Camera {camera_id} Frame {frame_id} - "
                       f"Taille: {frame_size_mb:.3f}MB{detection_info}")
        
        # Conversion hex vers bytes
        try:
            frame_bytes = bytes.fromhex(frame_hex)
        except ValueError as e:
            logger.error(f"ERROR: Erreur conversion hex camera {camera_id}: {e}")
            update_streaming_stats(camera_id, frame_size_mb, False)
            return
        
        # Diffusion vers tous les WebSockets connectés
        disconnected_websockets = set()
        successful_sends = 0
        
        for websocket in websockets.copy():  # Copie pour éviter la modification pendant l'itération
            try:
                # Création du message avec métadonnées enrichies
                message_data = {
                    "frame_id": frame_id,
                    "camera_id": int(camera_id),
                    "timestamp": frame_data.get("timestamp", datetime.now().timestamp()),
                    "processing_time": processing_time,
                    "frame_size_mb": round(frame_size_mb, 3),
                    "has_detections": has_detections,
                    "detection_count": detection_count,
                    "detections": detections[:5]  # Limite à 5 détections pour éviter la surcharge
                }
                
                # Envoi des métadonnées
                await websocket.send_text(json.dumps(message_data))
                
                # Envoi de la frame binaire
                await websocket.send_bytes(frame_bytes)
                
                successful_sends += 1
                
            except WebSocketDisconnect:
                logger.info(f"DISCONNECT: WebSocket déconnecté pour camera {camera_id}")
                disconnected_websockets.add(websocket)
            except Exception as e:
                logger.error(f"ERROR: Erreur envoi WebSocket camera {camera_id}: {e}")
                disconnected_websockets.add(websocket)
        
        # Nettoyage des connexions fermées
        for websocket in disconnected_websockets:
            websockets.discard(websocket)
            
        # Mise à jour des statistiques
        if camera_id in streamer_stats:
            streamer_stats[camera_id].active_connections = len(websockets)
            
        update_streaming_stats(camera_id, frame_size_mb, successful_sends > 0)
        
        # Log détaillé si aucune connexion active
        if len(websockets) == 0 and int(frame_id) % 100 == 0:
            logger.warning(f"WARNING: Aucune connexion WebSocket active pour camera {camera_id}")
    
    except Exception as e:
        logger.error(f"ERROR: Erreur traitement frame camera {camera_id}: {e}")

@app.websocket("/ws/stream/{camera_id}")
async def websocket_stream(websocket: WebSocket, camera_id: str):
    """WebSocket endpoint pour streamer les frames vidéo avec support Version 2"""
    topic = f"frames_processed_{camera_id}"
    
    if topic not in consumers:
        logger.error(f"ERROR: Topic {topic} non trouvé")
        await websocket.close(reason=f"Topic {topic} not found")
        return

    consumer = consumers[topic]
    
    # Accepter la connexion WebSocket
    try:
        await websocket.accept()
        logger.info(f"WEBSOCKET_CONNECT: Nouvelle connexion pour camera {camera_id}")
    except Exception as e:
        logger.error(f"ERROR: Erreur acceptation WebSocket camera {camera_id}: {e}")
        return
    
    # Ajouter cette connexion à la liste active
    if topic not in active_connections:
        active_connections[topic] = set()
    active_connections[topic].add(websocket)
    
    # Mise à jour des stats
    if camera_id in streamer_stats:
        streamer_stats[camera_id].active_connections = len(active_connections[topic])

    try:
        # Écoute des messages Kafka et streaming
        async for message in consumer:
            await process_and_stream_frame(message, active_connections[topic], camera_id)
            
    except WebSocketDisconnect:
        logger.info(f"WEBSOCKET_DISCONNECT: Connexion fermée pour camera {camera_id}")
    except Exception as e:
        logger.error(f"ERROR: Erreur streaming camera {camera_id}: {e}")
    finally:
        # Nettoyage à la déconnexion
        if topic in active_connections:
            active_connections[topic].discard(websocket)
            if camera_id in streamer_stats:
                streamer_stats[camera_id].active_connections = len(active_connections[topic])
        logger.info(f"WEBSOCKET_CLEANUP: Nettoyage connexion camera {camera_id}")

@app.get("/stats/{camera_id}")
async def get_camera_streaming_stats(camera_id: str):
    """Obtenir les statistiques de streaming d'une caméra"""
    if camera_id not in streamer_stats:
        raise HTTPException(status_code=404, detail="Camera streaming stats not found")
    
    stats = streamer_stats[camera_id]
    
    return {
        "camera_id": camera_id,
        "total_frames_received": stats.total_frames_received,
        "total_frames_sent": stats.total_frames_sent,
        "failed_sends": stats.failed_sends,
        "success_rate": (stats.total_frames_sent / stats.total_frames_received * 100) 
                       if stats.total_frames_received > 0 else 0,
        "active_connections": stats.active_connections,
        "avg_frame_size_mb": stats.avg_frame_size_mb,
        "fps_actual": stats.fps_actual,
        "last_frame_time": stats.last_frame_time.isoformat() if stats.last_frame_time else None
    }

@app.get("/stats")
async def get_all_streaming_stats():
    """Obtenir toutes les statistiques de streaming"""
    all_stats = {}
    total_connections = 0
    
    for camera_id, stats in streamer_stats.items():
        all_stats[camera_id] = {
            "total_frames_received": stats.total_frames_received,
            "total_frames_sent": stats.total_frames_sent,
            "failed_sends": stats.failed_sends,
            "success_rate": (stats.total_frames_sent / stats.total_frames_received * 100) 
                           if stats.total_frames_received > 0 else 0,
            "active_connections": stats.active_connections,
            "avg_frame_size_mb": stats.avg_frame_size_mb,
            "fps_actual": stats.fps_actual
        }
        total_connections += stats.active_connections
    
    return {
        "cameras": all_stats,
        "total_cameras": len(streamer_stats),
        "total_active_connections": total_connections,
        "kafka_consumers_active": len(consumers)
    }

@app.get("/active_connections")
async def get_active_connections():
    """Obtenir les informations sur les connexions actives"""
    connections_info = {}
    total_connections = 0
    
    for topic, websockets in active_connections.items():
        camera_id = topic.replace("frames_processed_", "")
        connections_info[camera_id] = len(websockets)
        total_connections += len(websockets)
    
    return {
        "active_connections_by_camera": connections_info,
        "total_active_connections": total_connections,
        "available_topics": list(consumers.keys())
    }

@app.get("/health")
def status():
    """Health check avec informations détaillées"""
    total_connections = sum(len(websockets) for websockets in active_connections.values())
    
    return {
        "message": "Streamer is up and running",
        "kafka_consumers_active": len(consumers),
        "total_active_websockets": total_connections,
        "supported_cameras": len(consumers),
        "streaming_stats_tracked": len(streamer_stats)
    }

if __name__ == "__main__":
    logger.info("SERVER_START: Démarrage du serveur de streaming")
    uvicorn.run("streamer:app", host="0.0.0.0", port=8003, reload=True)