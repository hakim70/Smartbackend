# import asyncio
# from datetime import datetime
# import os
# import cv2
# from ultralytics import YOLO
# import json
# import time
# import torch
# import numpy as np
# import httpx
# from fastapi import FastAPI
# from kafka import KafkaConsumer, KafkaProducer
# import uvicorn
# from concurrent.futures import ThreadPoolExecutor








# app = FastAPI()





# KAFKA_BROKER_URL = "localhost:9092"
# producer = KafkaProducer(bootstrap_servers=KAFKA_BROKER_URL)




# OUTPUT_DIR = "../notification_service/frames_with_detection"
# os.makedirs(OUTPUT_DIR, exist_ok=True)





# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
# model = YOLO('FireShield.pt').to(device)




# executor = ThreadPoolExecutor(max_workers=12)
# tasks = {}







# async def fetch_cameras():
#     async with httpx.AsyncClient() as client:
#         resp = await client.get("http://127.0.0.1:8006/camera/get_all")
#         if resp.status_code == 404:
#             return []  
#         resp.raise_for_status()  
#         return resp.json()


# def process_frames(camera_id):
#     topic_in = f"frame_consumed_{camera_id}"
#     topic_out = f"frames_processed_{camera_id}"
#     notification_topic = "notification_topic"

#     consumer = KafkaConsumer(
#         topic_in,
#         bootstrap_servers=KAFKA_BROKER_URL,
#         value_deserializer=lambda x: json.loads(x.decode('utf-8')),
#         auto_offset_reset='latest',
#         group_id=f"processor_group_{camera_id}"
#     )

#     for message in consumer:
#         try:
#             capture_time = message.value["timestamp"]
#             frame_hex = message.value["frame"]
#             sector_id = message.value["sector_id"]
#             frame_id = message.value["frame_id"]
#             frame_sent_time = message.value["frame_sent_time"]
#             reference = message.value["reference"]

#             frame_bytes = bytes.fromhex(frame_hex)
#             nparr = np.frombuffer(frame_bytes, np.uint8)
#             frame_np = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
#             if frame_np is None:
#                 print(f"Failed to decode image from camera {camera_id}")
#                 continue

#             processing_start = time.time()
#             results = model(frame_np)
#             processing_time = time.time() - processing_start

#             print(f"[Camera {camera_id}] Processing time: {processing_time:.2f}s")
#             if device.type == "cuda":
#                 print(f"CUDA memory: {torch.cuda.memory_allocated() / 1024 ** 2:.2f} MB")

#             names = []
#             label = ""
#             confidence = 0.0

#             for r in results:
#                 names = [r.names[int(cls)] for cls in r.boxes.cls.int()]
#                 for box in r.boxes:
#                     x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
#                     label = r.names[int(box.cls)]
#                     confidence = float(box.conf[0])
#                     cv2.rectangle(frame_np, (x1, y1), (x2, y2), (0, 255, 0), 2)
#                     cv2.putText(frame_np, f"{label} {confidence:.2f}", (x1, y1 - 10),
#                                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

#             ret, buffer = cv2.imencode('.jpg', frame_np)
#             if not ret:
#                 print(f"[Camera {camera_id}] Failed to encode frame")
#                 continue

#             encoded_frame = buffer.tobytes().hex()

#             if names:
#                 producer.send(notification_topic, value=json.dumps({
#                     "camera_id": camera_id,
#                     "sector_id": sector_id,
#                     "frame": encoded_frame,
#                     "frame_id": frame_id,
#                     "timestamp": capture_time,
#                     "frame_sent_time": frame_sent_time,
#                     "detections": names,
#                     "label": label,
#                     "confidence": confidence,
#                     "detection_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#                     "processing_time": processing_time,
#                     "reference": reference,
#                 }).encode('utf-8'))
#                 print(f"frame sent time: {frame_sent_time}")

#             producer.send(topic_out, value=json.dumps({
#                 "camera_id": camera_id,
#                 "frame": encoded_frame,
#                 "frame_id": frame_id,
#                 "timestamp": capture_time,
#                 "detections": names,
#                 "processing_time": processing_time,
#                 "camera_reference": reference,
#             }).encode('utf-8'))

#             torch.cuda.empty_cache()

#         except Exception as e:
#             print(f"[Camera {camera_id}] Error: {e}")


# async def start_camera_processing(camera_id: str):
#     loop = asyncio.get_event_loop()
#     await loop.run_in_executor(executor, process_frames, camera_id)


# @app.on_event("startup")
# async def startup_event():
#     cameras = await fetch_cameras()
#     for cam in cameras:
#         camera_id = str(cam["id"])
#         tasks[camera_id] = asyncio.create_task(start_camera_processing(camera_id))


# @app.get("/process/{camera_id}")
# async def process(camera_id: int):
#     camera_id_str = str(camera_id)
#     if camera_id_str not in tasks:
#         tasks[camera_id_str] = asyncio.create_task(start_camera_processing(camera_id_str))
#         return {"message": f"Async processing started for camera {camera_id}"}
#     return {"message": f"Camera {camera_id} is already processing"}





# @app.get("/health")
# async def status():
#     return {"message": "Processor is up and running"}





# if __name__ == "__main__":
#     print(f"CUDA Version: {torch.version.cuda}")
#     uvicorn.run("processor:app", host="0.0.0.0", port=8002, reload=True)



# import asyncio
# from datetime import datetime
# import os
# import cv2
# from ultralytics import YOLO
# import json
# import time
# import torch
# import numpy as np
# import httpx
# import logging
# import sys
# from typing import Dict, Optional, List
# from fastapi import FastAPI
# from kafka import KafkaConsumer, KafkaProducer
# import uvicorn
# from concurrent.futures import ThreadPoolExecutor
# from dataclasses import dataclass
# from contextlib import asynccontextmanager

# # Configuration du logging pour le processeur
# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#     handlers=[
#         logging.StreamHandler(sys.stdout),
#         logging.FileHandler('camera_processor_debug.log')
#     ]
# )
# logger = logging.getLogger(__name__)

# @dataclass
# class ProcessingStats:
#     """Statistiques de traitement par caméra"""
#     total_frames: int = 0
#     processed_frames: int = 0
#     failed_frames: int = 0
#     detections_count: int = 0
#     avg_processing_time: float = 0.0
#     last_processing_time: float = 0.0
#     total_processing_time: float = 0.0
#     last_frame_time: Optional[datetime] = None
#     fps_actual: float = 0.0

# # Variables globales pour le monitoring
# processing_stats: Dict[str, ProcessingStats] = {}

# # Configuration Kafka avec gestion d'erreurs robuste
# KAFKA_BROKER_URL = "localhost:9092"

# def create_kafka_producer():
#     """Créer un producteur Kafka robuste"""
#     try:
#         producer = KafkaProducer(
#             bootstrap_servers=KAFKA_BROKER_URL,
#             value_serializer=lambda v: json.dumps(v, default=str).encode('utf-8'),
#             acks="all",
#             retries=3,
#             retry_backoff_ms=1000,
#             request_timeout_ms=30000,
#             max_block_ms=10000
#         )
#         logger.info("✅ Producteur Kafka créé avec succès")
#         return producer
#     except Exception as e:
#         logger.error(f"❌ Erreur création producteur Kafka: {e}")
#         return None

# producer = create_kafka_producer()

# # Configuration des répertoires
# OUTPUT_DIR = "../notification_service/frames_with_detection"
# os.makedirs(OUTPUT_DIR, exist_ok=True)

# # Configuration du modèle YOLO avec gestion GPU optimisée
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
# logger.info(f"🔧 Device utilisé: {device}")

# try:
#     model = YOLO('FireShield.pt').to(device)
#     logger.info("✅ Modèle YOLO FireShield chargé avec succès")
    
#     # Optimisation du modèle pour la production
#     if device.type == "cuda":
#         model.model.eval()  # Mode évaluation
#         torch.backends.cudnn.benchmark = True  # Optimisation cuDNN
#         logger.info(f"🚀 Optimisations CUDA activées - VRAM disponible: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f}GB")
# except Exception as e:
#     logger.error(f"❌ Erreur chargement modèle YOLO: {e}")
#     model = None

# # Configuration ThreadPool avec plus de workers pour la version 2 (25 FPS)
# executor = ThreadPoolExecutor(max_workers=16, thread_name_prefix="Processor")
# tasks = {}

# def update_processing_stats(camera_id: str, processing_time: float, success: bool, has_detections: bool):
#     """Mettre à jour les statistiques de traitement"""
#     if camera_id not in processing_stats:
#         processing_stats[camera_id] = ProcessingStats()
    
#     stats = processing_stats[camera_id]
#     stats.total_frames += 1
#     stats.last_processing_time = processing_time
    
#     if success:
#         stats.processed_frames += 1
#         stats.total_processing_time += processing_time
#         stats.avg_processing_time = stats.total_processing_time / stats.processed_frames
        
#         if has_detections:
#             stats.detections_count += 1
        
#         # Calcul FPS
#         current_time = datetime.now()
#         if stats.last_frame_time:
#             time_diff = (current_time - stats.last_frame_time).total_seconds()
#             if time_diff > 0:
#                 stats.fps_actual = 1.0 / time_diff
#         stats.last_frame_time = current_time
#     else:
#         stats.failed_frames += 1

# async def fetch_cameras():
#     """Récupérer la liste des caméras avec gestion d'erreurs améliorée"""
#     try:
#         async with httpx.AsyncClient(timeout=30.0) as client:
#             logger.info("📡 Récupération des caméras...")
#             resp = await client.get("http://127.0.0.1:8006/camera/get_all")
            
#             if resp.status_code == 404:
#                 logger.warning("⚠️ Aucune caméra trouvée (404)")
#                 return []
            
#             resp.raise_for_status()
#             cameras = resp.json()
#             logger.info(f"✅ {len(cameras)} caméras récupérées")
#             return cameras
            
#     except Exception as e:
#         logger.error(f"❌ Erreur récupération caméras: {e}")
#         return []

# def decode_frame_with_validation(frame_hex: str, camera_id: str) -> Optional[np.ndarray]:
#     """Décoder une frame avec validation et gestion d'erreurs"""
#     try:
#         # Validation de la taille hex (doit être paire)
#         if len(frame_hex) % 2 != 0:
#             logger.warning(f"⚠️ Camera {camera_id}: Taille frame hex invalide ({len(frame_hex)})")
#             return None
        
#         # Décodage hex vers bytes
#         frame_bytes = bytes.fromhex(frame_hex)
#         frame_size_mb = len(frame_bytes) / (1024 * 1024)
        
#         if frame_size_mb > 50:  # Limite de sécurité
#             logger.warning(f"⚠️ Camera {camera_id}: Frame très volumineuse ({frame_size_mb:.2f}MB)")
        
#         # Décodage vers numpy array
#         nparr = np.frombuffer(frame_bytes, np.uint8)
#         frame_np = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
#         if frame_np is None:
#             logger.error(f"❌ Camera {camera_id}: Échec décodage image")
#             return None
        
#         logger.debug(f"✅ Camera {camera_id}: Frame décodée - Taille: {frame_size_mb:.3f}MB, Résolution: {frame_np.shape}")
#         return frame_np
        
#     except ValueError as e:
#         logger.error(f"❌ Camera {camera_id}: Erreur format hex: {e}")
#         return None
#     except Exception as e:
#         logger.error(f"❌ Camera {camera_id}: Erreur décodage frame: {e}")
#         return None

# def process_frames(camera_id: str):
#     """Traitement principal des frames avec gestion Version 2"""
#     thread_name = f"Processor-{camera_id}"
#     logger.info(f"🎬 [{thread_name}] Démarrage traitement caméra {camera_id}")
    
#     topic_in = f"frame_consumed_{camera_id}"
#     topic_out = f"frames_processed_{camera_id}"
#     notification_topic = "notification_topic"
    
#     logger.info(f"📥 [{thread_name}] Topic input: {topic_in}")
#     logger.info(f"📤 [{thread_name}] Topic output: {topic_out}")

#     try:
#         consumer = KafkaConsumer(
#             topic_in,
#             bootstrap_servers=KAFKA_BROKER_URL,
#             value_deserializer=lambda x: json.loads(x.decode('utf-8')),
#             auto_offset_reset='latest',
#             group_id=f"processor_group_{camera_id}",
#             # Configuration optimisée pour Version 2
#             fetch_max_wait_ms=500,  # Réduction du délai
#             max_poll_records=10,    # Traitement par batch
#             session_timeout_ms=30000,
#             heartbeat_interval_ms=10000
#         )
#         logger.info(f"✅ [{thread_name}] Consumer Kafka configuré")
#     except Exception as e:
#         logger.error(f"❌ [{thread_name}] Erreur création consumer: {e}")
#         return

#     frames_processed = 0
    
#     try:
#         for message in consumer:
#             try:
#                 # Récupération des données du message (compatible Version 2)
#                 message_data = message.value
                
#                 # Validation des champs requis
#                 required_fields = ["timestamp", "frame", "camera_id", "frame_id"]
#                 missing_fields = [field for field in required_fields if field not in message_data]
#                 if missing_fields:
#                     logger.error(f"❌ [{thread_name}] Champs manquants: {missing_fields}")
#                     update_processing_stats(camera_id, 0, False, False)
#                     continue
                
#                 # Extraction des données (avec support des nouveaux champs Version 2)
#                 capture_time = message_data["timestamp"]
#                 frame_hex = message_data["frame"]
#                 sector_id = message_data.get("sector_id")
#                 frame_id = message_data["frame_id"]
#                 frame_sent_time = message_data["frame_sent_time"]
#                 reference = message_data.get("reference")
                
#                 # Nouveaux champs Version 2 (optionnels)
#                 frame_size_bytes = message_data.get("frame_size_bytes")
#                 frame_size_mb = message_data.get("frame_size_mb")
#                 resolution = message_data.get("resolution")
#                 encoding_time = message_data.get("encoding_time")
                
#                 logger.debug(f"📥 [{thread_name}] Frame {frame_id} reçue - Taille: {frame_size_mb or 'N/A'}MB")

#                 # Décodage de la frame avec validation
#                 frame_np = decode_frame_with_validation(frame_hex, camera_id)
#                 if frame_np is None:
#                     update_processing_stats(camera_id, 0, False, False)
#                     continue

#                 # Traitement YOLO avec mesure de performance
#                 if model is None:
#                     logger.error(f"❌ [{thread_name}] Modèle YOLO non disponible")
#                     update_processing_stats(camera_id, 0, False, False)
#                     continue

#                 processing_start = time.time()
                
#                 # Optimisation mémoire GPU avant traitement
#                 if device.type == "cuda":
#                     torch.cuda.empty_cache()
                
#                 results = model(frame_np, verbose=False)  # Désactiver verbose pour réduire les logs
#                 processing_time = time.time() - processing_start

#                 # Logging performance avec fréquence réduite
#                 if frames_processed % 25 == 0:  # Log toutes les 25 frames
#                     logger.info(f"🔄 [{thread_name}] Frame {frame_id} traitée en {processing_time:.3f}s")
#                     if device.type == "cuda":
#                         gpu_memory = torch.cuda.memory_allocated() / 1024 ** 2
#                         logger.info(f"🖥️  [{thread_name}] VRAM utilisée: {gpu_memory:.1f}MB")

#                 # Traitement des détections
#                 names = []
#                 label = ""
#                 confidence = 0.0
#                 detections_data = []

#                 for r in results:
#                     if r.boxes is not None and len(r.boxes) > 0:
#                         names = [r.names[int(cls)] for cls in r.boxes.cls.int()]
                        
#                         for box in r.boxes:
#                             x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
#                             label = r.names[int(box.cls)]
#                             confidence = float(box.conf[0])
                            
#                             # Ajout des détections détaillées
#                             detections_data.append({
#                                 "label": label,
#                                 "confidence": confidence,
#                                 "bbox": [x1, y1, x2, y2]
#                             })
                            
#                             # Annotation de la frame
#                             cv2.rectangle(frame_np, (x1, y1), (x2, y2), (0, 255, 0), 2)
#                             cv2.putText(frame_np, f"{label} {confidence:.2f}", (x1, y1 - 10),
#                                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

#                 # Encodage de la frame traitée
#                 ret, buffer = cv2.imencode('.jpg', frame_np, [cv2.IMWRITE_JPEG_QUALITY, 85])
#                 if not ret:
#                     logger.error(f"❌ [{thread_name}] Échec encodage frame {frame_id}")
#                     update_processing_stats(camera_id, processing_time, False, False)
#                     continue

#                 encoded_frame = buffer.tobytes().hex()
#                 has_detections = bool(names)

#                 # Envoi notification si détections trouvées
#                 if has_detections and producer:
#                     try:
#                         notification_message = {
#                             "camera_id": int(camera_id),
#                             "sector_id": sector_id,
#                             "frame": encoded_frame,
#                             "frame_id": frame_id,
#                             "timestamp": capture_time,
#                             "frame_sent_time": frame_sent_time,
#                             "detections": names,
#                             "detections_detailed": detections_data,
#                             "label": label,
#                             "confidence": confidence,
#                             "detection_date": datetime.now().isoformat(),
#                             "processing_time": processing_time,
#                             "reference": reference,
#                             # Nouveaux champs Version 2
#                             "original_frame_size_mb": frame_size_mb,
#                             "original_resolution": resolution,
#                             "encoding_time": encoding_time
#                         }
                        
#                         future = producer.send(notification_topic, value=notification_message)
#                         producer.flush()
                        
#                         logger.info(f"🚨 [{thread_name}] Détection envoyée - {label} ({confidence:.2f})")
                        
#                     except Exception as e:
#                         logger.error(f"❌ [{thread_name}] Erreur envoi notification: {e}")

#                 # Envoi frame traitée
#                 if producer:
#                     try:
#                         processed_message = {
#                             "camera_id": int(camera_id),
#                             "frame": encoded_frame,
#                             "frame_id": frame_id,
#                             "timestamp": capture_time,
#                             "detections": names,
#                             "detections_detailed": detections_data,
#                             "processing_time": processing_time,
#                             "camera_reference": reference,
#                             # Statistiques de traitement
#                             "has_detections": has_detections,
#                             "detection_count": len(detections_data)
#                         }
                        
#                         producer.send(topic_out, value=processed_message)
                        
#                     except Exception as e:
#                         logger.error(f"❌ [{thread_name}] Erreur envoi frame traitée: {e}")

#                 # Nettoyage mémoire GPU
#                 if device.type == "cuda":
#                     torch.cuda.empty_cache()

#                 # Mise à jour des statistiques
#                 update_processing_stats(camera_id, processing_time, True, has_detections)
#                 frames_processed += 1

#                 # Log statistiques périodiques
#                 if frames_processed % 100 == 0:
#                     stats = processing_stats.get(camera_id)
#                     if stats:
#                         logger.info(f"📊 [{thread_name}] Stats: {stats.processed_frames} frames, "
#                                   f"{stats.detections_count} détections, "
#                                   f"FPS: {stats.fps_actual:.1f}, "
#                                   f"Temps moy: {stats.avg_processing_time:.3f}s")

#             except Exception as e:
#                 logger.error(f"❌ [{thread_name}] Erreur traitement frame {frame_id}: {e}")
#                 update_processing_stats(camera_id, 0, False, False)
#                 continue

#     except Exception as e:
#         logger.error(f"💥 [{thread_name}] Erreur fatale consumer: {e}")
#     finally:
#         logger.info(f"🛑 [{thread_name}] Arrêt traitement - {frames_processed} frames traitées")
#         try:
#             consumer.close()
#         except:
#             pass

# async def start_camera_processing(camera_id: str):
#     """Démarrer le traitement pour une caméra"""
#     loop = asyncio.get_event_loop()
#     try:
#         await loop.run_in_executor(executor, process_frames, camera_id)
#     except Exception as e:
#         logger.error(f"❌ Erreur démarrage traitement caméra {camera_id}: {e}")

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     """Gestion du cycle de vie de l'application"""
#     logger.info("🚀 Démarrage du processeur de détection")
    
#     # Vérification des composants
#     if model is None:
#         logger.error("❌ Modèle YOLO non chargé - Arrêt")
#         return
    
#     if producer is None:
#         logger.warning("⚠️ Producteur Kafka indisponible")
    
#     # Démarrage des tâches de traitement
#     cameras = await fetch_cameras()
#     for cam in cameras:
#         camera_id = str(cam["id"])
#         logger.info(f"🎥 Démarrage traitement caméra {camera_id}")
#         tasks[camera_id] = asyncio.create_task(start_camera_processing(camera_id))
#         await asyncio.sleep(0.5)  # Délai entre démarrages
    
#     logger.info(f"✅ {len(tasks)} tâches de traitement démarrées")
#     yield
    
#     # Nettoyage à l'arrêt
#     logger.info("🛑 Arrêt du processeur")
#     for task in tasks.values():
#         task.cancel()

# app = FastAPI(lifespan=lifespan)

# @app.get("/process/{camera_id}")
# async def process_camera(camera_id: int):
#     """Démarrer le traitement pour une caméra spécifique"""
#     camera_id_str = str(camera_id)
#     logger.info(f"🎬 Demande traitement caméra {camera_id}")
    
#     if camera_id_str not in tasks:
#         tasks[camera_id_str] = asyncio.create_task(start_camera_processing(camera_id_str))
#         logger.info(f"✅ Traitement démarré pour caméra {camera_id}")
#         return {"message": f"Async processing started for camera {camera_id}"}
    
#     logger.info(f"ℹ️ Caméra {camera_id} déjà en traitement")
#     return {"message": f"Camera {camera_id} is already processing"}

# @app.get("/stats/{camera_id}")
# async def get_camera_stats(camera_id: str):
#     """Obtenir les statistiques de traitement d'une caméra"""
#     if camera_id not in processing_stats:
#         return {"error": "Camera not found"}
    
#     stats = processing_stats[camera_id]
#     return {
#         "camera_id": camera_id,
#         "total_frames": stats.total_frames,
#         "processed_frames": stats.processed_frames,
#         "failed_frames": stats.failed_frames,
#         "detections_count": stats.detections_count,
#         "success_rate": (stats.processed_frames / stats.total_frames * 100) if stats.total_frames > 0 else 0,
#         "detection_rate": (stats.detections_count / stats.processed_frames * 100) if stats.processed_frames > 0 else 0,
#         "avg_processing_time": stats.avg_processing_time,
#         "last_processing_time": stats.last_processing_time,
#         "fps_actual": stats.fps_actual,
#         "last_frame_time": stats.last_frame_time.isoformat() if stats.last_frame_time else None
#     }

# @app.get("/stats")
# async def get_all_stats():
#     """Obtenir toutes les statistiques de traitement"""
#     all_stats = {}
#     for camera_id, stats in processing_stats.items():
#         all_stats[camera_id] = {
#             "total_frames": stats.total_frames,
#             "processed_frames": stats.processed_frames,
#             "failed_frames": stats.failed_frames,
#             "detections_count": stats.detections_count,
#             "success_rate": (stats.processed_frames / stats.total_frames * 100) if stats.total_frames > 0 else 0,
#             "detection_rate": (stats.detections_count / stats.processed_frames * 100) if stats.processed_frames > 0 else 0,
#             "avg_processing_time": stats.avg_processing_time,
#             "fps_actual": stats.fps_actual
#         }
    
#     return {
#         "cameras": all_stats,
#         "total_cameras": len(processing_stats),
#         "model_loaded": model is not None,
#         "kafka_producer": producer is not None,
#         "device": str(device)
#     }

# @app.get("/health")
# async def status():
#     """Health check avec informations système"""
#     gpu_info = {}
#     if device.type == "cuda":
#         gpu_info = {
#             "gpu_available": True,
#             "gpu_memory_allocated": f"{torch.cuda.memory_allocated() / 1024**2:.1f}MB",
#             "gpu_memory_cached": f"{torch.cuda.memory_reserved() / 1024**2:.1f}MB"
#         }
#     else:
#         gpu_info = {"gpu_available": False}
    
#     return {
#         "message": "Processor is up and running",
#         "model_loaded": model is not None,
#         "kafka_producer": producer is not None,
#         "device": str(device),
#         "active_tasks": len(tasks),
#         "gpu_info": gpu_info,
#         "executor_threads": executor._threads if hasattr(executor, '_threads') else 'N/A'
#     }

# if __name__ == "__main__":
#     logger.info(f"🔧 CUDA Version: {torch.version.cuda}")
#     logger.info(f"🔧 Device: {device}")
#     logger.info(f"🔧 Torch version: {torch.__version__}")
    
#     uvicorn.run("processor:app", host="0.0.0.0", port=8002, reload=True)



import asyncio
from datetime import datetime
import os
import cv2
from ultralytics import YOLO
import json
import time
import torch
import numpy as np
import httpx
import logging
import sys
from typing import Dict, Optional, List
from fastapi import FastAPI
from kafka import KafkaConsumer, KafkaProducer
import uvicorn
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from contextlib import asynccontextmanager

# Configuration du logging pour le processeur (compatible Windows)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('camera_processor_debug.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class ProcessingStats:
    """Statistiques de traitement par caméra"""
    total_frames: int = 0
    processed_frames: int = 0
    failed_frames: int = 0
    detections_count: int = 0
    avg_processing_time: float = 0.0
    last_processing_time: float = 0.0
    total_processing_time: float = 0.0
    last_frame_time: Optional[datetime] = None
    fps_actual: float = 0.0

# Variables globales pour le monitoring
processing_stats: Dict[str, ProcessingStats] = {}

# Configuration Kafka avec gestion d'erreurs robuste
KAFKA_BROKER_URL = "localhost:9092"

def create_kafka_producer():
    """Créer un producteur Kafka robuste"""
    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BROKER_URL,
            value_serializer=lambda v: json.dumps(v, default=str).encode('utf-8'),
            acks="all",
            retries=3,
            retry_backoff_ms=1000,
            request_timeout_ms=30000,
            max_block_ms=10000
        )
        logger.info("SUCCESS: Producteur Kafka créé avec succès")
        return producer
    except Exception as e:
        logger.error(f"ERROR: Erreur création producteur Kafka: {e}")
        return None

producer = create_kafka_producer()

# Configuration des répertoires
OUTPUT_DIR = "../notification_service/frames_with_detection"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Configuration du modèle YOLO avec gestion GPU optimisée
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
logger.info(f"DEVICE: Device utilisé: {device}")

try:
    model = YOLO('FireShield.pt').to(device)
    logger.info("SUCCESS: Modèle YOLO FireShield chargé avec succès")
    
    # Optimisation du modèle pour la production
    if device.type == "cuda":
        model.model.eval()  # Mode évaluation
        torch.backends.cudnn.benchmark = True  # Optimisation cuDNN
        total_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
        logger.info(f"GPU_OPTIMIZE: Optimisations CUDA activées - VRAM disponible: {total_memory:.1f}GB")
except Exception as e:
    logger.error(f"ERROR: Erreur chargement modèle YOLO: {e}")
    model = None

# Configuration ThreadPool avec plus de workers pour la version 2 (25 FPS)
executor = ThreadPoolExecutor(max_workers=16, thread_name_prefix="Processor")
tasks = {}

def update_processing_stats(camera_id: str, processing_time: float, success: bool, has_detections: bool):
    """Mettre à jour les statistiques de traitement"""
    if camera_id not in processing_stats:
        processing_stats[camera_id] = ProcessingStats()
    
    stats = processing_stats[camera_id]
    stats.total_frames += 1
    stats.last_processing_time = processing_time
    
    if success:
        stats.processed_frames += 1
        stats.total_processing_time += processing_time
        stats.avg_processing_time = stats.total_processing_time / stats.processed_frames
        
        if has_detections:
            stats.detections_count += 1
        
        # Calcul FPS
        current_time = datetime.now()
        if stats.last_frame_time:
            time_diff = (current_time - stats.last_frame_time).total_seconds()
            if time_diff > 0:
                stats.fps_actual = 1.0 / time_diff
        stats.last_frame_time = current_time
    else:
        stats.failed_frames += 1

async def fetch_cameras():
    """Récupérer la liste des caméras avec gestion d'erreurs améliorée"""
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

def decode_frame_with_validation(frame_hex: str, camera_id: str) -> Optional[np.ndarray]:
    """Décoder une frame avec validation et gestion d'erreurs"""
    try:
        # Validation de la taille hex (doit être paire)
        if len(frame_hex) % 2 != 0:
            logger.warning(f"WARNING: Camera {camera_id}: Taille frame hex invalide ({len(frame_hex)})")
            return None
        
        # Décodage hex vers bytes
        frame_bytes = bytes.fromhex(frame_hex)
        frame_size_mb = len(frame_bytes) / (1024 * 1024)
        
        if frame_size_mb > 50:  # Limite de sécurité
            logger.warning(f"WARNING: Camera {camera_id}: Frame très volumineuse ({frame_size_mb:.2f}MB)")
        
        # Décodage vers numpy array
        nparr = np.frombuffer(frame_bytes, np.uint8)
        frame_np = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame_np is None:
            logger.error(f"ERROR: Camera {camera_id}: Échec décodage image")
            return None
        
        logger.debug(f"SUCCESS: Camera {camera_id}: Frame décodée - Taille: {frame_size_mb:.3f}MB, Résolution: {frame_np.shape}")
        return frame_np
        
    except ValueError as e:
        logger.error(f"ERROR: Camera {camera_id}: Erreur format hex: {e}")
        return None
    except Exception as e:
        logger.error(f"ERROR: Camera {camera_id}: Erreur décodage frame: {e}")
        return None

def process_frames(camera_id: str):
    """Traitement principal des frames avec gestion Version 2"""
    thread_name = f"Processor-{camera_id}"
    logger.info(f"PROCESS_START: [{thread_name}] Démarrage traitement caméra {camera_id}")
    
    topic_in = f"frame_consumed_{camera_id}"
    topic_out = f"frames_processed_{camera_id}"
    notification_topic = "notification_topic"
    
    logger.info(f"TOPICS: [{thread_name}] Input: {topic_in}, Output: {topic_out}")

    try:
        consumer = KafkaConsumer(
            topic_in,
            bootstrap_servers=KAFKA_BROKER_URL,
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),
            auto_offset_reset='latest',
            group_id=f"processor_group_{camera_id}",
            # Configuration optimisée pour Version 2
            fetch_max_wait_ms=500,  # Réduction du délai
            max_poll_records=10,    # Traitement par batch
            session_timeout_ms=30000,
            heartbeat_interval_ms=10000
        )
        logger.info(f"CONSUMER_OK: [{thread_name}] Consumer Kafka configuré")
    except Exception as e:
        logger.error(f"ERROR: [{thread_name}] Erreur création consumer: {e}")
        return

    frames_processed = 0
    
    try:
        for message in consumer:
            try:
                # Récupération des données du message (compatible Version 2)
                message_data = message.value
                
                # Validation des champs requis
                required_fields = ["timestamp", "frame", "camera_id", "frame_id"]
                missing_fields = [field for field in required_fields if field not in message_data]
                if missing_fields:
                    logger.error(f"ERROR: [{thread_name}] Champs manquants: {missing_fields}")
                    update_processing_stats(camera_id, 0, False, False)
                    continue
                
                # Extraction des données (avec support des nouveaux champs Version 2)
                capture_time = message_data["timestamp"]
                frame_hex = message_data["frame"]
                sector_id = message_data.get("sector_id")
                frame_id = message_data["frame_id"]
                frame_sent_time = message_data["frame_sent_time"]
                reference = message_data.get("reference")
                
                # Nouveaux champs Version 2 (optionnels)
                frame_size_bytes = message_data.get("frame_size_bytes")
                frame_size_mb = message_data.get("frame_size_mb")
                resolution = message_data.get("resolution")
                encoding_time = message_data.get("encoding_time")
                
                logger.debug(f"FRAME_RECEIVED: [{thread_name}] Frame {frame_id} reçue - Taille: {frame_size_mb or 'N/A'}MB")

                # Décodage de la frame avec validation
                frame_np = decode_frame_with_validation(frame_hex, camera_id)
                if frame_np is None:
                    update_processing_stats(camera_id, 0, False, False)
                    continue

                # Traitement YOLO avec mesure de performance
                if model is None:
                    logger.error(f"ERROR: [{thread_name}] Modèle YOLO non disponible")
                    update_processing_stats(camera_id, 0, False, False)
                    continue

                processing_start = time.time()
                
                # Optimisation mémoire GPU avant traitement
                if device.type == "cuda":
                    torch.cuda.empty_cache()
                
                results = model(frame_np, verbose=False)  # Désactiver verbose pour réduire les logs
                processing_time = time.time() - processing_start

                # Logging performance avec fréquence réduite
                if frames_processed % 25 == 0:  # Log toutes les 25 frames
                    logger.info(f"PROCESSING: [{thread_name}] Frame {frame_id} traitée en {processing_time:.3f}s")
                    if device.type == "cuda":
                        gpu_memory = torch.cuda.memory_allocated() / 1024 ** 2
                        logger.info(f"GPU_MEMORY: [{thread_name}] VRAM utilisée: {gpu_memory:.1f}MB")

                # Traitement des détections
                names = []
                label = ""
                confidence = 0.0
                detections_data = []

                for r in results:
                    if r.boxes is not None and len(r.boxes) > 0:
                        names = [r.names[int(cls)] for cls in r.boxes.cls.int()]
                        
                        for box in r.boxes:
                            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                            label = r.names[int(box.cls)]
                            confidence = float(box.conf[0])
                            
                            # Ajout des détections détaillées
                            detections_data.append({
                                "label": label,
                                "confidence": confidence,
                                "bbox": [x1, y1, x2, y2]
                            })
                            
                            # Annotation de la frame
                            cv2.rectangle(frame_np, (x1, y1), (x2, y2), (0, 255, 0), 2)
                            cv2.putText(frame_np, f"{label} {confidence:.2f}", (x1, y1 - 10),
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

                # Encodage de la frame traitée
                ret, buffer = cv2.imencode('.jpg', frame_np, [cv2.IMWRITE_JPEG_QUALITY, 85])
                if not ret:
                    logger.error(f"ERROR: [{thread_name}] Échec encodage frame {frame_id}")
                    update_processing_stats(camera_id, processing_time, False, False)
                    continue

                encoded_frame = buffer.tobytes().hex()
                has_detections = bool(names)

                # Envoi notification si détections trouvées
                if has_detections and producer:
                    try:
                        notification_message = {
                            "camera_id": int(camera_id),
                            "sector_id": sector_id,
                            "frame": encoded_frame,
                            "frame_id": frame_id,
                            "timestamp": capture_time,
                            "frame_sent_time": frame_sent_time,
                            "detections": names,
                            "detections_detailed": detections_data,
                            "label": label,
                            "confidence": confidence,
                            "detection_date": datetime.now().isoformat(),
                            "processing_time": processing_time,
                            "reference": reference,
                            # Nouveaux champs Version 2
                            "original_frame_size_mb": frame_size_mb,
                            "original_resolution": resolution,
                            "encoding_time": encoding_time
                        }
                        
                        future = producer.send(notification_topic, value=notification_message)
                        producer.flush()
                        
                        logger.info(f"DETECTION_SENT: [{thread_name}] Détection envoyée - {label} ({confidence:.2f})")
                        
                    except Exception as e:
                        logger.error(f"ERROR: [{thread_name}] Erreur envoi notification: {e}")

                # Envoi frame traitée
                if producer:
                    try:
                        processed_message = {
                            "camera_id": int(camera_id),
                            "frame": encoded_frame,
                            "frame_id": frame_id,
                            "timestamp": capture_time,
                            "detections": names,
                            "detections_detailed": detections_data,
                            "processing_time": processing_time,
                            "camera_reference": reference,
                            # Statistiques de traitement
                            "has_detections": has_detections,
                            "detection_count": len(detections_data)
                        }
                        
                        producer.send(topic_out, value=processed_message)
                        
                    except Exception as e:
                        logger.error(f"ERROR: [{thread_name}] Erreur envoi frame traitée: {e}")

                # Nettoyage mémoire GPU
                if device.type == "cuda":
                    torch.cuda.empty_cache()

                # Mise à jour des statistiques
                update_processing_stats(camera_id, processing_time, True, has_detections)
                frames_processed += 1

                # Log statistiques périodiques
                if frames_processed % 100 == 0:
                    stats = processing_stats.get(camera_id)
                    if stats:
                        logger.info(f"STATS: [{thread_name}] {stats.processed_frames} frames, "
                                  f"{stats.detections_count} détections, "
                                  f"FPS: {stats.fps_actual:.1f}, "
                                  f"Temps moy: {stats.avg_processing_time:.3f}s")

            except Exception as e:
                logger.error(f"ERROR: [{thread_name}] Erreur traitement frame {frame_id}: {e}")
                update_processing_stats(camera_id, 0, False, False)
                continue

    except Exception as e:
        logger.error(f"FATAL_ERROR: [{thread_name}] Erreur fatale consumer: {e}")
    finally:
        logger.info(f"PROCESS_END: [{thread_name}] Arrêt traitement - {frames_processed} frames traitées")
        try:
            consumer.close()
        except:
            pass

async def start_camera_processing(camera_id: str):
    """Démarrer le traitement pour une caméra"""
    loop = asyncio.get_event_loop()
    try:
        await loop.run_in_executor(executor, process_frames, camera_id)
    except Exception as e:
        logger.error(f"ERROR: Erreur démarrage traitement caméra {camera_id}: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestion du cycle de vie de l'application"""
    logger.info("APP_START: Démarrage du processeur de détection")
    
    # Vérification des composants
    if model is None:
        logger.error("FATAL_ERROR: Modèle YOLO non chargé - Arrêt")
        return
    
    if producer is None:
        logger.warning("WARNING: Producteur Kafka indisponible")
    
    # Démarrage des tâches de traitement
    cameras = await fetch_cameras()
    for cam in cameras:
        camera_id = str(cam["id"])
        logger.info(f"CAMERA_START: Démarrage traitement caméra {camera_id}")
        tasks[camera_id] = asyncio.create_task(start_camera_processing(camera_id))
        await asyncio.sleep(0.5)  # Délai entre démarrages
    
    logger.info(f"TASKS_STARTED: {len(tasks)} tâches de traitement démarrées")
    yield
    
    # Nettoyage à l'arrêt
    logger.info("APP_STOP: Arrêt du processeur")
    for task in tasks.values():
        task.cancel()

app = FastAPI(lifespan=lifespan)

@app.get("/process/{camera_id}")
async def process_camera(camera_id: int):
    """Démarrer le traitement pour une caméra spécifique"""
    camera_id_str = str(camera_id)
    logger.info(f"API_REQUEST: Demande traitement caméra {camera_id}")
    
    if camera_id_str not in tasks:
        tasks[camera_id_str] = asyncio.create_task(start_camera_processing(camera_id_str))
        logger.info(f"SUCCESS: Traitement démarré pour caméra {camera_id}")
        return {"message": f"Async processing started for camera {camera_id}"}
    
    logger.info(f"INFO: Caméra {camera_id} déjà en traitement")
    return {"message": f"Camera {camera_id} is already processing"}

@app.get("/stats/{camera_id}")
async def get_camera_stats(camera_id: str):
    """Obtenir les statistiques de traitement d'une caméra"""
    if camera_id not in processing_stats:
        return {"error": "Camera not found"}
    
    stats = processing_stats[camera_id]
    return {
        "camera_id": camera_id,
        "total_frames": stats.total_frames,
        "processed_frames": stats.processed_frames,
        "failed_frames": stats.failed_frames,
        "detections_count": stats.detections_count,
        "success_rate": (stats.processed_frames / stats.total_frames * 100) if stats.total_frames > 0 else 0,
        "detection_rate": (stats.detections_count / stats.processed_frames * 100) if stats.processed_frames > 0 else 0,
        "avg_processing_time": stats.avg_processing_time,
        "last_processing_time": stats.last_processing_time,
        "fps_actual": stats.fps_actual,
        "last_frame_time": stats.last_frame_time.isoformat() if stats.last_frame_time else None
    }

@app.get("/stats")
async def get_all_stats():
    """Obtenir toutes les statistiques de traitement"""
    all_stats = {}
    for camera_id, stats in processing_stats.items():
        all_stats[camera_id] = {
            "total_frames": stats.total_frames,
            "processed_frames": stats.processed_frames,
            "failed_frames": stats.failed_frames,
            "detections_count": stats.detections_count,
            "success_rate": (stats.processed_frames / stats.total_frames * 100) if stats.total_frames > 0 else 0,
            "detection_rate": (stats.detections_count / stats.processed_frames * 100) if stats.processed_frames > 0 else 0,
            "avg_processing_time": stats.avg_processing_time,
            "fps_actual": stats.fps_actual
        }
    
    return {
        "cameras": all_stats,
        "total_cameras": len(processing_stats),
        "model_loaded": model is not None,
        "kafka_producer": producer is not None,
        "device": str(device)
    }

@app.get("/health")
async def status():
    """Health check avec informations système"""
    gpu_info = {}
    if device.type == "cuda":
        gpu_info = {
            "gpu_available": True,
            "gpu_memory_allocated": f"{torch.cuda.memory_allocated() / 1024**2:.1f}MB",
            "gpu_memory_cached": f"{torch.cuda.memory_reserved() / 1024**2:.1f}MB"
        }
    else:
        gpu_info = {"gpu_available": False}
    
    return {
        "message": "Processor is up and running",
        "model_loaded": model is not None,
        "kafka_producer": producer is not None,
        "device": str(device),
        "active_tasks": len(tasks),
        "gpu_info": gpu_info,
        "executor_threads": executor._threads if hasattr(executor, '_threads') else 'N/A'
    }

if __name__ == "__main__":
    logger.info(f"CUDA_VERSION: {torch.version.cuda}")
    logger.info(f"DEVICE: {device}")
    logger.info(f"TORCH_VERSION: {torch.__version__}")
    
    uvicorn.run("processor:app", host="0.0.0.0", port=8002, reload=True)