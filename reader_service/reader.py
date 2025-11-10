# from datetime import datetime
# import cv2
# import json
# import time
# import threading
# import requests
# from fastapi import Depends, FastAPI, HTTPException
# from kafka import KafkaProducer
# from sqlalchemy.orm import Session
# from sqlalchemy.future import select
# import uvicorn
# from contextlib import asynccontextmanager
# from fastapi.middleware.cors import CORSMiddleware
# from shared.database.users_db import get_users_db
# from shared.model.camera.camera import Camera
# from sqlalchemy.ext.asyncio import AsyncSession
# import httpx
# import subprocess
# import socket

# # Import des modèles Sector et Agent
# from shared.model.sector.sector import Sector
# from shared.model.agent.agent import Agent

# # Configuration Kafka
# KAFKA_BROKER_URL = 'localhost:9092'

# # Création du producteur Kafka avec gestion d'erreurs
# try:
#     producer = KafkaProducer(
#         bootstrap_servers=KAFKA_BROKER_URL,
#         value_serializer=lambda v: json.dumps(v).encode('utf-8'),
#         # Paramètres pour une meilleure fiabilité
#         max_block_ms=5000,  # Timeout pour l'envoi
#         request_timeout_ms=10000,  # Timeout de requête
#         retries=3,  # Nombre de tentatives
#     )
#     print("✅ Producteur Kafka initialisé avec succès")
# except Exception as e:
#     print(f"❌ Erreur d'initialisation Kafka: {e}")
#     producer = None

# # Fonction de diagnostic réseau
# def check_network_connectivity(url):
#     """
#     Vérifie la connectivité réseau vers une URL
#     """
#     try:
#         # Extraire l'host de l'URL
#         if '://' in url:
#             host = url.split('://')[1].split('/')[0].split(':')[0]
#         else:
#             host = url.split('/')[0].split(':')[0]
        
#         # Test de ping (pour systèmes Unix/Linux)
#         try:
#             result = subprocess.run(['ping', '-c', '1', '-W', '3', host], 
#                                   capture_output=True, text=True, timeout=5)
#             if result.returncode == 0:
#                 print(f"🟢 Ping vers {host}: SUCCESS")
#                 return True
#             else:
#                 print(f"🔴 Ping vers {host}: FAILED")
#         except:
#             pass
        
#         # Test de connexion socket
#         try:
#             # Extraire le port (défaut: 80 pour http, 443 pour https, 554 pour RTSP)
#             if ':' in url.split('://')[-1]:
#                 port = int(url.split('://')[-1].split(':')[1].split('/')[0])
#             elif url.startswith('https'):
#                 port = 443
#             elif url.startswith('rtsp'):
#                 port = 554
#             else:
#                 port = 80
                
#             sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#             sock.settimeout(5)
#             result = sock.connect_ex((host, port))
#             sock.close()
            
#             if result == 0:
#                 print(f"🟢 Connexion socket vers {host}:{port}: SUCCESS")
#                 return True
#             else:
#                 print(f"🔴 Connexion socket vers {host}:{port}: FAILED")
#                 return False
#         except Exception as e:
#             print(f"🔴 Erreur test socket vers {host}: {e}")
#             return False
            
#     except Exception as e:
#         print(f"🔴 Erreur diagnostic réseau pour {url}: {e}")
#         return False

# # Fonction améliorée de test Kafka
# def test_kafka_connection(camera_id):
#     """
#     Teste la connexion Kafka pour une caméra
#     """
#     if producer is None:
#         print(f"❌ Caméra {camera_id}: Producteur Kafka non disponible")
#         return False
        
#     try:
#         topic = f"frame_consumed_{camera_id}"
#         test_message = {
#             "test": True,
#             "camera_id": camera_id,
#             "timestamp": time.time(),
#             "message": "Test de connectivité Kafka"
#         }
        
#         # Envoi du message de test
#         future = producer.send(topic, value=test_message)
#         producer.flush()
        
#         # Vérifier le résultat
#         record_metadata = future.get(timeout=10)
#         print(f"✅ Caméra {camera_id}: Test Kafka SUCCESS - Topic: {record_metadata.topic}, Partition: {record_metadata.partition}")
#         return True
        
#     except Exception as e:
#         print(f"❌ Caméra {camera_id}: Test Kafka FAILED - {e}")
#         return False

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     print("🚀 Démarrage du service de lecture caméra...")
    
#     # Vérification de la connectivité Kafka
#     if producer is None:
#         print("⚠️  ATTENTION: Service Kafka non disponible")
#     else:
#         print("✅ Service Kafka opérationnel")
    
#     async with httpx.AsyncClient(timeout=30.0) as client:
#         try:
#             resp = await client.get("http://127.0.0.1:8006/camera/get_all")
#             cameras = resp.json()
#             print(f"📹 {len(cameras)} caméra(s) trouvée(s)")
#         except Exception as e:
#             print(f"❌ Erreur récupération caméras: {e}")
#             cameras = []

#     # Diagnostic et démarrage des caméras
#     for camera in cameras:
#         camera_id = camera["id"]
#         camera_url = camera["url"]
        
#         print(f"\n🔍 DIAGNOSTIC CAMÉRA {camera_id}:")
#         print(f"   URL: {camera_url}")
        
#         # Test de connectivité réseau
#         network_ok = check_network_connectivity(camera_url)
        
#         # Test de connectivité Kafka
#         kafka_ok = test_kafka_connection(camera_id)
        
#         if network_ok and kafka_ok:
#             print(f"✅ Caméra {camera_id}: Tous les tests passés - Démarrage du thread")
#             threading.Thread(
#                 target=read_and_send_frames,
#                 args=(camera["id"], camera["url"], camera["sector_id"], camera["referance"]),
#                 daemon=True
#             ).start()
#         else:
#             print(f"❌ Caméra {camera_id}: Tests échoués - Thread non démarré")
#             print(f"   - Réseau: {'✅' if network_ok else '❌'}")
#             print(f"   - Kafka: {'✅' if kafka_ok else '❌'}")

#     yield

# app = FastAPI(lifespan=lifespan)

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # ------------------------ Lecteur de frames de caméra avec support VPN ------------------------

# def read_and_send_frames(camera_id, camera_url, sector_id=None, reference=None):
#     """
#     Fonction principale pour lire les frames d'une caméra et les envoyer via Kafka
#     Avec support amélioré pour les caméras VPN
#     """
    
#     print(f"🎬 Initialisation du stream caméra {camera_id}")
    
#     # Vérification préalable du producteur Kafka
#     if producer is None:
#         print(f"❌ Caméra {camera_id}: Producteur Kafka indisponible - Arrêt du thread")
#         return
    
#     # CONFIGURATION OPENCV POUR VPN
#     # Paramètres optimisés pour les connexions VPN/réseau instable
#     cap = cv2.VideoCapture(camera_url)
    
#     # Configuration des buffers et timeouts pour VPN
#     cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Buffer minimal pour réduire la latence
#     cap.set(cv2.CAP_PROP_FPS, 30)  # FPS souhaité
    
#     # Tentatives de connexion multiples
#     max_connection_attempts = 5
#     connection_attempt = 0
    
#     while connection_attempt < max_connection_attempts:
#         if cap.isOpened():
#             break
        
#         connection_attempt += 1
#         print(f"🔄 Caméra {camera_id}: Tentative de connexion {connection_attempt}/{max_connection_attempts}")
        
#         cap.release()
#         time.sleep(2)  # Pause entre tentatives
#         cap = cv2.VideoCapture(camera_url)
    
#     if not cap.isOpened():
#         print(f"❌ Caméra {camera_id}: Impossible d'établir la connexion après {max_connection_attempts} tentatives")
#         return

#     # Vérification de la qualité de connexion
#     ret, test_frame = cap.read()
#     if not ret or test_frame is None:
#         print(f"❌ Caméra {camera_id}: Impossible de lire une frame de test")
#         cap.release()
#         return
    
#     print(f"✅ Caméra {camera_id}: Connexion établie - Résolution: {test_frame.shape}")

#     # CRÉATION DU TOPIC KAFKA
#     topic = f"frame_consumed_{camera_id}"
#     frame_id_counter = 1
    
#     # Configuration FPS avec adaptation dynamique
#     target_fps = 3
#     frame_interval = 1 / target_fps
#     consecutive_failures = 0
#     max_consecutive_failures = 10
    
#     print(f"🎯 Caméra {camera_id}: Démarrage à {target_fps} FPS")
    
#     # Statistiques de performance
#     frames_sent = 0
#     errors_count = 0
#     last_stats_time = time.time()
    
#     try:
#         while cap.isOpened():
#             loop_start_time = time.time()
            
#             # LECTURE DE FRAME AVEC GESTION VPN
#             ret, frame = cap.read()
            
#             # GESTION AMÉLIORÉE DES DÉCONNEXIONS VPN
#             if not ret or frame is None:
#                 consecutive_failures += 1
#                 print(f"⚠️  Caméra {camera_id}: Échec lecture frame (#{consecutive_failures})")
                
#                 if consecutive_failures >= max_consecutive_failures:
#                     print(f"🔄 Caméra {camera_id}: Trop d'échecs consécutifs - Tentative de reconnexion")
                    
#                     # Diagnostic réseau avant reconnexion
#                     if not check_network_connectivity(camera_url):
#                         print(f"🔴 Caméra {camera_id}: Connectivité réseau perdue - Attente de récupération")
#                         time.sleep(10)  # Attente plus longue pour VPN
#                         continue
                    
#                     # Reconnexion
#                     cap.release()
#                     time.sleep(5)  # Pause plus longue pour VPN
#                     cap = cv2.VideoCapture(camera_url)
#                     cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    
#                     if not cap.isOpened():
#                         print(f"❌ Caméra {camera_id}: Échec de reconnexion - Arrêt du stream")
#                         break
                    
#                     consecutive_failures = 0
#                     continue
                
#                 time.sleep(1)
#                 continue
            
#             # Reset du compteur d'échecs lors d'une lecture réussie
#             if consecutive_failures > 0:
#                 print(f"✅ Caméra {camera_id}: Connexion récupérée")
#                 consecutive_failures = 0
            
#             # ENCODAGE DE LA FRAME
#             encode_start = time.time()
#             ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
#             if not ret:
#                 errors_count += 1
#                 print(f"❌ Caméra {camera_id}: Échec d'encodage frame")
#                 continue
            
#             # PRÉPARATION DU MESSAGE KAFKA
#             message = {
#                 "timestamp": loop_start_time,
#                 "frame": buffer.tobytes().hex(),
#                 "camera_id": camera_id,
#                 "frame_sent_time": datetime.now().isoformat(),
#                 "sector_id": sector_id,
#                 "frame_id": frame_id_counter,
#                 "reference": reference,
#                 "frame_size": len(buffer),
#                 "encoding_time": time.time() - encode_start
#             }
            
#             # ENVOI KAFKA AVEC GESTION D'ERREURS
#             try:
#                 kafka_start = time.time()
#                 producer.send(topic, value=message)
#                 producer.flush()
#                 kafka_time = time.time() - kafka_start
                
#                 frames_sent += 1
#                 frame_id_counter += 1
                
#                 # Statistiques périodiques
#                 if time.time() - last_stats_time >= 30:  # Toutes les 30 secondes
#                     print(f"📊 Caméra {camera_id}: {frames_sent} frames envoyées, {errors_count} erreurs")
#                     last_stats_time = time.time()
                
#                 # Log détaillé (moins fréquent pour éviter le spam)
#                 if frame_id_counter % 30 == 0:  # Tous les 10 frames
#                     print(f"📤 Caméra {camera_id}: Frame {frame_id_counter} envoyée (Kafka: {kafka_time:.3f}s)")
                
#             except Exception as kafka_error:
#                 errors_count += 1
#                 print(f"❌ Caméra {camera_id}: Erreur Kafka pour frame {frame_id_counter}: {kafka_error}")
                
#                 # Test de reconnexion Kafka si trop d'erreurs
#                 if errors_count % 10 == 0:
#                     print(f"🔄 Caméra {camera_id}: Test de connectivité Kafka...")
#                     test_kafka_connection(camera_id)
            
#             # GESTION DU TIMING
#             process_time = time.time() - loop_start_time
#             remaining_time = frame_interval - process_time
            
#             if remaining_time > 0:
#                 time.sleep(remaining_time)
#             elif process_time > frame_interval * 2:  # Si trop lent
#                 print(f"⚠️  Caméra {camera_id}: Traitement lent ({process_time:.3f}s)")
            
#             # VIDAGE DU BUFFER (ajusté pour VPN)
#             # Moins agressif pour éviter de surcharger la connexion VPN
#             for _ in range(2):
#                 cap.read()
    
#     except Exception as e:
#         print(f"💥 Erreur critique caméra {camera_id}: {str(e)}")
#     finally:
#         cap.release()
#         print(f"🏁 Caméra {camera_id}: Stream arrêté - {frames_sent} frames envoyées, {errors_count} erreurs")

# # ------------------------ Points de terminaison API ------------------------

# @app.get("/camera/{camera_id}/start")
# def start_camera(camera_id: int, db: AsyncSession = Depends(get_users_db)):
#     """
#     Démarre le streaming d'une caméra avec diagnostic préalable
#     """
#     camera = db.query(Camera).filter(Camera.id == camera_id).first()
#     if not camera:
#         raise HTTPException(status_code=404, detail="Caméra non trouvée")

#     print(f"\n🎬 DÉMARRAGE MANUEL CAMÉRA {camera_id}")
    
#     # Diagnostic préalable
#     print("🔍 Diagnostic de connectivité...")
#     network_ok = check_network_connectivity(camera.url)
#     kafka_ok = test_kafka_connection(camera_id)
    
#     if not network_ok:
#         raise HTTPException(status_code=503, detail="Caméra non accessible réseau")
    
#     if not kafka_ok:
#         raise HTTPException(status_code=503, detail="Service Kafka indisponible")
    
#     # Démarrage du thread
#     threading.Thread(
#         target=read_and_send_frames,
#         args=(camera.id, camera.url, camera.sector_id),
#         daemon=True
#     ).start()

#     time.sleep(3)  # Pause plus longue pour initialisation
    
#     try:
#         response = requests.get(f"http://127.0.0.1:8002/process/{camera_id}", timeout=10)
#         print("🔄 Statut caméra avant:", camera.activated)
#         camera.activated = True
#         db.commit()
#         db.refresh(camera)
#         print("✅ Statut caméra après:", camera.activated)
#         print(f"📡 Réponse service traitement: {response.status_code}")
#     except requests.exceptions.Timeout:
#         print("⏰ Timeout lors de l'appel au service de traitement")
#     except Exception as e:
#         print(f"❌ Erreur service traitement: {str(e)}")

#     return {"message": f"Caméra {camera_id} démarrée avec succès"}

# @app.get("/camera/{camera_id}/diagnostic")
# def diagnostic_camera(camera_id: int, db: AsyncSession = Depends(get_users_db)):
#     """
#     Effectue un diagnostic complet d'une caméra
#     """
#     camera = db.query(Camera).filter(Camera.id == camera_id).first()
#     if not camera:
#         raise HTTPException(status_code=404, detail="Caméra non trouvée")
    
#     # Tests de diagnostic
#     network_test = check_network_connectivity(camera.url)
#     kafka_test = test_kafka_connection(camera_id)
    
#     # Test de capture vidéo
#     cap_test = False
#     try:
#         cap = cv2.VideoCapture(camera.url)
#         if cap.isOpened():
#             ret, frame = cap.read()
#             cap_test = ret and frame is not None
#         cap.release()
#     except:
#         pass
    
#     return {
#         "camera_id": camera_id,
#         "url": camera.url,
#         "tests": {
#             "network_connectivity": network_test,
#             "kafka_connectivity": kafka_test, 
#             "video_capture": cap_test
#         },
#         "status": "OK" if all([network_test, kafka_test, cap_test]) else "FAILED"
#     }

# @app.get("/health")
# def status():
#     """
#     Endpoint de santé avec vérification Kafka
#     """
#     kafka_status = "OK" if producer is not None else "FAILED"
    
#     return {
#         "message": "Service de lecture caméra opérationnel",
#         "kafka_status": kafka_status,
#         "timestamp": datetime.now().isoformat()
#     }

# # ------------------------ Point d'entrée ------------------------

# if __name__ == "__main__":
#     print("🚀 Démarrage du service de lecture caméra avec support VPN...")
#     uvicorn.run(
#         "reader:app",
#         host="0.0.0.0",
#         port=8001,
#         reload=True,
#         log_level="info"
#     )



# from datetime import datetime
# import cv2
# import json
# import time
# import threading
# import requests
# import logging
# import sys
# from typing import Optional
# from fastapi import Depends, FastAPI, HTTPException
# from kafka import KafkaProducer, KafkaConsumer
# from sqlalchemy.orm import Session
# from sqlalchemy.future import select
# import uvicorn
# from contextlib import asynccontextmanager
# from fastapi.middleware.cors import CORSMiddleware
# from shared.database.users_db import get_users_db
# from shared.model.camera.camera import Camera
# from sqlalchemy.ext.asyncio import AsyncSession
# import httpx


# # IMPORTANT : DO NOT DELETE THOSE IMPORTS
# from shared.model.sector.sector import Sector
# from shared.model.agent.agent import Agent

# # Configuration du logging pour debugging
# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#     handlers=[
#         logging.StreamHandler(sys.stdout),
#         logging.FileHandler('camera_reader_debug.log')
#     ]
# )
# logger = logging.getLogger(__name__)

# # Kafka config
# KAFKA_BROKER_URL = 'localhost:9092'

# def create_kafka_producer():
#     """Créer un producteur Kafka avec gestion d'erreurs"""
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

# def test_kafka_connection():
#     """Tester la connexion Kafka"""
#     try:
#         if producer:
#             # Test d'envoi d'un message simple
#             producer.send('test_topic', value={'test': 'connection'})
#             producer.flush()
#             logger.info("✅ Test connexion Kafka réussi")
#             return True
#     except Exception as e:
#         logger.error(f"❌ Test connexion Kafka échoué: {e}")
#     return False

# def check_kafka_topic_messages(topic: str, timeout: int = 5):
#     """Vérifier les messages dans un topic Kafka"""
#     try:
#         consumer = KafkaConsumer(
#             topic,
#             bootstrap_servers=KAFKA_BROKER_URL,
#             auto_offset_reset='latest',
#             consumer_timeout_ms=timeout * 1000,
#             value_deserializer=lambda m: json.loads(m.decode('utf-8'))
#         )
        
#         messages = []
#         for message in consumer:
#             messages.append({
#                 'topic': message.topic,
#                 'partition': message.partition,
#                 'offset': message.offset,
#                 'timestamp': message.timestamp,
#                 'value_keys': list(message.value.keys()) if isinstance(message.value, dict) else None,
#                 'frame_size': len(message.value.get('frame', '')) // 2 if message.value.get('frame') else 0  # hex to bytes
#             })
#             if len(messages) >= 10:  # Limite à 10 messages pour le debug
#                 break
        
#         consumer.close()
#         return messages
#     except Exception as e:
#         logger.error(f"❌ Erreur vérification topic {topic}: {e}")
#         return []

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     logger.info("🚀 Démarrage de l'application")
    
#     # Test de la connexion Kafka
#     kafka_ok = test_kafka_connection()
#     if not kafka_ok:
#         logger.warning("⚠️ Problème connexion Kafka, mais continuation...")
    
#     # Récupération des caméras
#     try:
#         async with httpx.AsyncClient(timeout=30.0) as client:
#             logger.info("📡 Récupération des caméras depuis l'API...")
#             resp = await client.get("http://127.0.0.1:8006/camera/get_all")
#             resp.raise_for_status()
#             cameras = resp.json()
#             logger.info(f"✅ {len(cameras)} caméras récupérées")
#     except Exception as e:
#         logger.error(f"❌ Erreur récupération caméras: {e}")
#         cameras = []

#     # Démarrage des threads caméras
#     active_threads = []
#     for camera in cameras:
#         logger.info(f"🎥 Démarrage caméra {camera['id']}: {camera.get('url', 'URL manquante')}")
#         thread = threading.Thread(
#             target=read_and_send_frames,
#             args=(camera["id"], camera["url"], camera.get("sector_id"), camera.get("referance")),
#             daemon=True,
#             name=f"Camera-{camera['id']}"
#         )
#         thread.start()
#         active_threads.append(thread)
#         time.sleep(1)  # Délai entre les démarrages

#     logger.info(f"✅ {len(active_threads)} threads caméras démarrés")
#     yield
#     logger.info("🛑 Arrêt de l'application")

# app = FastAPI(lifespan=lifespan)

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Variables globales pour le monitoring
# camera_stats = {}
# camera_locks = {}

# def get_frame_size_mb(frame_hex: str) -> float:
#     """Calculer la taille d'une frame en MB"""
#     return len(frame_hex) / 2 / (1024 * 1024)  # hex to bytes to MB

# def update_camera_stats(camera_id: int, frame_size_mb: float, success: bool):
#     """Mettre à jour les statistiques d'une caméra"""
#     if camera_id not in camera_stats:
#         camera_stats[camera_id] = {
#             'total_frames': 0,
#             'successful_frames': 0,
#             'failed_frames': 0,
#             'total_size_mb': 0,
#             'avg_size_mb': 0,
#             'last_frame_time': None,
#             'fps_actual': 0,
#             'last_10_times': []
#         }
    
#     stats = camera_stats[camera_id]
#     stats['total_frames'] += 1
    
#     if success:
#         stats['successful_frames'] += 1
#         stats['total_size_mb'] += frame_size_mb
#         stats['avg_size_mb'] = stats['total_size_mb'] / stats['successful_frames']
        
#         # Calcul FPS réel
#         current_time = time.time()
#         if stats['last_frame_time']:
#             frame_interval = current_time - stats['last_frame_time']
#             stats['last_10_times'].append(frame_interval)
#             if len(stats['last_10_times']) > 10:
#                 stats['last_10_times'].pop(0)
#             avg_interval = sum(stats['last_10_times']) / len(stats['last_10_times'])
#             stats['fps_actual'] = 1 / avg_interval if avg_interval > 0 else 0
        
#         stats['last_frame_time'] = current_time
#     else:
#         stats['failed_frames'] += 1

# def read_and_send_frames(camera_id: int, camera_url: str, sector_id: Optional[int] = None, reference: Optional[str] = None):
#     """Lecture et envoi des frames avec debugging complet"""
    
#     thread_name = threading.current_thread().name
#     logger.info(f"🎬 [{thread_name}] Démarrage stream caméra {camera_id}")
#     logger.info(f"📍 [{thread_name}] URL: {camera_url}")
#     logger.info(f"🏢 [{thread_name}] Secteur: {sector_id}, Référence: {reference}")
    
#     # Initialisation du lock pour cette caméra
#     if camera_id not in camera_locks:
#         camera_locks[camera_id] = threading.Lock()
    
#     # INIT THE CAMERA
#     logger.info(f"📹 [{thread_name}] Initialisation capture caméra...")
#     cap = cv2.VideoCapture(camera_url)
    
#     # Configuration de la caméra
#     cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Réduire le buffer
#     cap.set(cv2.CAP_PROP_FPS, 25)
    
#     # CHECK IF THE CAMERA IS OPENED
#     if not cap.isOpened():
#         logger.error(f"❌ [{thread_name}] Impossible d'ouvrir la caméra {camera_id} à l'URL {camera_url}")
#         return
    
#     # Informations sur la caméra
#     width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     fps_set = cap.get(cv2.CAP_PROP_FPS)
#     logger.info(f"📐 [{thread_name}] Résolution: {width}x{height}, FPS configuré: {fps_set}")

#     # CREATE A KAFKA TOPIC FOR THE CAMERA
#     topic = f"frame_consumed_{camera_id}"
#     logger.info(f"📤 [{thread_name}] Topic Kafka: {topic}")
    
#     # START THE CAMERA ID COUNTER
#     frame_id_counter = 1
    
#     # Set target frame rate
#     target_fps = 25
#     frame_interval = 1 / target_fps
#     logger.info(f"⏱️ [{thread_name}] FPS cible: {target_fps} (intervalle: {frame_interval:.3f}s)")
    
#     consecutive_failures = 0
#     max_failures = 10
    
#     try:
#         while cap.isOpened():
#             # SET A TIMER
#             start_time = time.time()
            
#             # READ A FRAME FROM THE CAMERA
#             ret, frame = cap.read()
            
#             # HANDLE CAMERA DISCONNECTION
#             if not ret:
#                 consecutive_failures += 1
#                 logger.warning(f"⚠️ [{thread_name}] Échec lecture frame {frame_id_counter} (tentative {consecutive_failures}/{max_failures})")
                
#                 update_camera_stats(camera_id, 0, False)
                
#                 if consecutive_failures >= max_failures:
#                     logger.error(f"❌ [{thread_name}] Trop d'échecs consécutifs, arrêt de la caméra {camera_id}")
#                     break
                
#                 # TRY TO RECONNECT
#                 logger.info(f"🔄 [{thread_name}] Tentative de reconnexion...")
#                 time.sleep(2)
#                 cap.release()
#                 cap = cv2.VideoCapture(camera_url)
#                 if not cap.isOpened():
#                     logger.error(f"❌ [{thread_name}] Échec reconnexion caméra {camera_id}")
#                     break
#                 continue
            
#             consecutive_failures = 0  # Reset sur succès
            
#             # ENCODE THE FRAME avec optimisation de taille
#             logger.debug(f"🔄 [{thread_name}] Encodage frame {frame_id_counter}...")
            
#             # Redimensionner si la résolution est trop grande
#             if width > 1280 or height > 720:
#                 scale_factor = min(1280/width, 720/height)
#                 new_width = int(width * scale_factor)
#                 new_height = int(height * scale_factor)
#                 frame = cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)
#                 logger.debug(f"📏 [{thread_name}] Frame redimensionnée: {width}x{height} -> {new_width}x{new_height}")
            
#             # Encodage avec qualité adaptative basée sur la taille cible
#             quality = 60  # Qualité de base
#             max_size_kb = 800  # Taille max souhaitée en KB
            
#             for attempt in range(3):  # 3 tentatives maximum
#                 encode_params = [cv2.IMWRITE_JPEG_QUALITY, quality]
#                 ret_encode, buffer = cv2.imencode('.jpg', frame, encode_params)
                
#                 if not ret_encode:
#                     logger.error(f"❌ [{thread_name}] Échec encodage frame {frame_id_counter}")
#                     update_camera_stats(camera_id, 0, False)
#                     break
                
#                 frame_size_bytes = len(buffer.tobytes())
#                 frame_size_kb = frame_size_bytes / 1024
                
#                 # Si la taille est acceptable, on continue
#                 if frame_size_kb <= max_size_kb:
#                     break
                
#                 # Sinon, on réduit la qualité
#                 quality = max(20, quality - 15)  # Minimum 20% de qualité
#                 logger.debug(f"🔄 [{thread_name}] Taille trop grande ({frame_size_kb:.1f}KB), réduction qualité à {quality}%")
            
#             if not ret_encode:
#                 continue
            
#             # Vérification finale de la taille
#             frame_size_bytes = len(buffer.tobytes())
#             frame_size_mb = frame_size_bytes / (1024 * 1024)
            
#             # Alerte si la frame est encore trop grande
#             if frame_size_mb > 8:  # 8 MB limite d'alerte
#                 logger.warning(f"⚠️ [{thread_name}] Frame très volumineuse: {frame_size_mb:.2f}MB")
            
#             frame_hex = buffer.tobytes().hex()
            
#             # INIT THE KAFKA MESSAGE
#             message = {
#                 "timestamp": start_time,
#                 "frame": frame_hex,
#                 "camera_id": camera_id,
#                 "frame_sent_time": datetime.now().isoformat(),
#                 "sector_id": sector_id,
#                 "frame_id": frame_id_counter,
#                 "reference": reference,
#                 "frame_size_bytes": frame_size_bytes,
#                 "frame_size_mb": round(frame_size_mb, 3),
#                 "resolution": f"{width}x{height}"
#             }
            
#             # SEND THE MESSAGE TO KAFKA
#             kafka_success = False
#             try:
#                 if producer:
#                     future = producer.send(topic, value=message)
#                     producer.flush()
#                     kafka_success = True
                    
#                     if frame_id_counter % 25 == 0:  # Log toutes les 25 frames (1 par seconde à 25 FPS)
#                         logger.info(f"📤 [{thread_name}] Frame {frame_id_counter} envoyée - Taille: {frame_size_mb:.3f}MB")
#                 else:
#                     logger.error(f"❌ [{thread_name}] Producteur Kafka indisponible")
                    
#             except Exception as e:
#                 logger.error(f"❌ [{thread_name}] Erreur envoi Kafka frame {frame_id_counter}: {e}")
            
#             # Mise à jour des statistiques
#             update_camera_stats(camera_id, frame_size_mb, kafka_success)
            
#             # INCREMENT THE FRAME ID FOR THE NEXT FRAME
#             frame_id_counter += 1
            
#             # CALCULATE THE TIME TAKEN TO PROCESS THE FRAME
#             process_time = time.time() - start_time
            
#             # Calculate remaining time to maintain target FPS
#             remaining_time = frame_interval - process_time
#             if remaining_time > 0:
#                 time.sleep(remaining_time)
#             else:
#                 logger.debug(f"⚠️ [{thread_name}] Traitement long: {process_time:.3f}s > {frame_interval:.3f}s")
            
#             # CLEAR THE CAMERA BUFFER (réduire pour éviter les délais)
#             for _ in range(2):  # Réduit de 5 à 2
#                 cap.read()
    
#     except Exception as e:
#         logger.error(f"💥 [{thread_name}] Erreur fatale caméra {camera_id}: {str(e)}")
#     finally:
#         cap.release()
#         logger.info(f"🛑 [{thread_name}] Stream caméra {camera_id} arrêté")

# # ------------------------ API Endpoints ------------------------

# @app.get("/camera/{camera_id}/start")
# async def start_camera(camera_id: int, db: AsyncSession = Depends(get_users_db)):
#     """Démarrer une caméra avec debugging"""
#     logger.info(f"🚀 Demande démarrage caméra {camera_id}")
    
#     # Vérification existence caméra
#     try:
#         camera = await db.execute(select(Camera).filter(Camera.id == camera_id))
#         camera = camera.scalars().first()
        
#         if not camera:
#             logger.error(f"❌ Caméra {camera_id} non trouvée en base")
#             raise HTTPException(status_code=404, detail="Camera not found")
        
#         logger.info(f"✅ Caméra trouvée: {camera.url}")
#     except Exception as e:
#         logger.error(f"❌ Erreur base de données: {e}")
#         raise HTTPException(status_code=500, detail="Database error")

#     # Démarrage du thread
#     try:
#         thread = threading.Thread(
#             target=read_and_send_frames,
#             args=(camera.id, camera.url, camera.sector_id, camera.referance),
#             daemon=True,
#             name=f"Camera-{camera.id}-Manual"
#         )
#         thread.start()
#         logger.info(f"✅ Thread caméra {camera_id} démarré")
        
#         # Attendre un peu pour le démarrage
#         time.sleep(3)
        
#         # Appel au service de traitement
#         try:
#             logger.info(f"📡 Appel service traitement pour caméra {camera_id}")
#             response = requests.get(f"http://127.0.0.1:8002/process/{camera_id}", timeout=10)
#             response.raise_for_status()
#             logger.info(f"✅ Service traitement répondu: {response.status_code}")
            
#             # Mise à jour statut caméra
#             camera.activated = True
#             await db.commit()
#             await db.refresh(camera)
#             logger.info(f"✅ Caméra {camera_id} marquée comme activée")
            
#         except Exception as e:
#             logger.error(f"⚠️ Erreur appel service traitement: {e}")
#             # Ne pas faire échouer la requête pour cette erreur
            
#     except Exception as e:
#         logger.error(f"❌ Erreur démarrage thread caméra {camera_id}: {e}")
#         raise HTTPException(status_code=500, detail="Failed to start camera")

#     return {"message": f"Camera {camera_id} started successfully"}

# @app.get("/debug/camera/{camera_id}/stats")
# def get_camera_stats(camera_id: int):
#     """Obtenir les statistiques d'une caméra"""
#     if camera_id not in camera_stats:
#         raise HTTPException(status_code=404, detail="Camera stats not found")
    
#     stats = camera_stats[camera_id].copy()
#     stats['success_rate'] = (stats['successful_frames'] / stats['total_frames'] * 100) if stats['total_frames'] > 0 else 0
    
#     return stats

# @app.get("/debug/kafka/test/{camera_id}")
# def test_kafka_for_camera(camera_id: int):
#     """Tester la réception Kafka pour une caméra"""
#     topic = f"frame_consumed_{camera_id}"
#     logger.info(f"🔍 Test réception Kafka pour topic: {topic}")
    
#     messages = check_kafka_topic_messages(topic, timeout=10)
    
#     return {
#         "topic": topic,
#         "messages_found": len(messages),
#         "messages": messages,
#         "kafka_connection": test_kafka_connection()
#     }

# @app.get("/debug/all_stats")
# def get_all_stats():
#     """Obtenir toutes les statistiques"""
#     all_stats = {}
#     for camera_id, stats in camera_stats.items():
#         stats_copy = stats.copy()
#         stats_copy['success_rate'] = (stats['successful_frames'] / stats['total_frames'] * 100) if stats['total_frames'] > 0 else 0
#         all_stats[camera_id] = stats_copy
    
#     return {
#         "camera_stats": all_stats,
#         "kafka_connection": test_kafka_connection(),
#         "active_cameras": list(camera_stats.keys())
#     }

# @app.get("/health")
# def status():
#     """Health check avec informations détaillées"""
#     return {
#         "message": "Reader is up and running",
#         "kafka_connection": test_kafka_connection(),
#         "active_cameras": len(camera_stats),
#         "producer_available": producer is not None
#     }

# # ------------------------ Entry Point ------------------------

# if __name__ == "__main__":
#     logger.info("🚀 Démarrage du serveur de lecture caméras")
#     uvicorn.run("reader:app", host="0.0.0.0", port=8001, reload=True)



from datetime import datetime
import cv2
import json
import time
import threading
import requests
import logging
import sys
from typing import Optional
from fastapi import Depends, FastAPI, HTTPException
from kafka import KafkaProducer, KafkaConsumer
from sqlalchemy.orm import Session
from sqlalchemy.future import select
import uvicorn
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from shared.database.users_db import get_users_db
from shared.model.camera.camera import Camera
from sqlalchemy.ext.asyncio import AsyncSession
import httpx

# IMPORTANT : DO NOT DELETE THOSE IMPORTS
from shared.model.sector.sector import Sector
from shared.model.agent.agent import Agent

# Configuration du logging pour debugging (compatible Windows)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('camera_reader_debug.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# Kafka config
KAFKA_BROKER_URL = 'localhost:9092'

def create_kafka_producer():
    """Créer un producteur Kafka avec gestion d'erreurs"""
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

def test_kafka_connection():
    """Tester la connexion Kafka"""
    try:
        if producer:
            # Test d'envoi d'un message simple
            producer.send('test_topic', value={'test': 'connection'})
            producer.flush()
            logger.info("SUCCESS: Test connexion Kafka réussi")
            return True
    except Exception as e:
        logger.error(f"ERROR: Test connexion Kafka échoué: {e}")
    return False

def check_kafka_topic_messages(topic: str, timeout: int = 5):
    """Vérifier les messages dans un topic Kafka"""
    try:
        consumer = KafkaConsumer(
            topic,
            bootstrap_servers=KAFKA_BROKER_URL,
            auto_offset_reset='latest',
            consumer_timeout_ms=timeout * 1000,
            value_deserializer=lambda m: json.loads(m.decode('utf-8'))
        )
        
        messages = []
        for message in consumer:
            messages.append({
                'topic': message.topic,
                'partition': message.partition,
                'offset': message.offset,
                'timestamp': message.timestamp,
                'value_keys': list(message.value.keys()) if isinstance(message.value, dict) else None,
                'frame_size': len(message.value.get('frame', '')) // 2 if message.value.get('frame') else 0  # hex to bytes
            })
            if len(messages) >= 10:  # Limite à 10 messages pour le debug
                break
        
        consumer.close()
        return messages
    except Exception as e:
        logger.error(f"ERROR: Erreur vérification topic {topic}: {e}")
        return []

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("APP_START: Démarrage de l'application")
    
    # Test de la connexion Kafka
    kafka_ok = test_kafka_connection()
    if not kafka_ok:
        logger.warning("WARNING: Problème connexion Kafka, mais continuation...")
    
    # Récupération des caméras
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            logger.info("FETCH_CAMERAS: Récupération des caméras depuis l'API...")
            resp = await client.get("http://127.0.0.1:8006/camera/get_all")
            resp.raise_for_status()
            cameras = resp.json()
            logger.info(f"SUCCESS: {len(cameras)} caméras récupérées")
    except Exception as e:
        logger.error(f"ERROR: Erreur récupération caméras: {e}")
        cameras = []

    # Démarrage des threads caméras
    active_threads = []
    for camera in cameras:
        logger.info(f"CAMERA_START: Démarrage caméra {camera['id']}: {camera.get('url', 'URL manquante')}")
        thread = threading.Thread(
            target=read_and_send_frames,
            args=(camera["id"], camera["url"], camera.get("sector_id"), camera.get("referance")),
            daemon=True,
            name=f"Camera-{camera['id']}"
        )
        thread.start()
        active_threads.append(thread)
        time.sleep(1)  # Délai entre les démarrages

    logger.info(f"THREADS_STARTED: {len(active_threads)} threads caméras démarrés")
    yield
    logger.info("APP_STOP: Arrêt de l'application")

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Variables globales pour le monitoring
camera_stats = {}
camera_locks = {}

def get_frame_size_mb(frame_hex: str) -> float:
    """Calculer la taille d'une frame en MB"""
    return len(frame_hex) / 2 / (1024 * 1024)  # hex to bytes to MB

def update_camera_stats(camera_id: int, frame_size_mb: float, success: bool):
    """Mettre à jour les statistiques d'une caméra"""
    if camera_id not in camera_stats:
        camera_stats[camera_id] = {
            'total_frames': 0,
            'successful_frames': 0,
            'failed_frames': 0,
            'total_size_mb': 0,
            'avg_size_mb': 0,
            'last_frame_time': None,
            'fps_actual': 0,
            'last_10_times': []
        }
    
    stats = camera_stats[camera_id]
    stats['total_frames'] += 1
    
    if success:
        stats['successful_frames'] += 1
        stats['total_size_mb'] += frame_size_mb
        stats['avg_size_mb'] = stats['total_size_mb'] / stats['successful_frames']
        
        # Calcul FPS réel
        current_time = time.time()
        if stats['last_frame_time']:
            frame_interval = current_time - stats['last_frame_time']
            stats['last_10_times'].append(frame_interval)
            if len(stats['last_10_times']) > 10:
                stats['last_10_times'].pop(0)
            avg_interval = sum(stats['last_10_times']) / len(stats['last_10_times'])
            stats['fps_actual'] = 1 / avg_interval if avg_interval > 0 else 0
        
        stats['last_frame_time'] = current_time
    else:
        stats['failed_frames'] += 1

def read_and_send_frames(camera_id: int, camera_url: str, sector_id: Optional[int] = None, reference: Optional[str] = None):
    """Lecture et envoi des frames avec debugging complet"""
    
    thread_name = threading.current_thread().name
    logger.info(f"STREAM_START: [{thread_name}] Démarrage stream caméra {camera_id}")
    logger.info(f"CAMERA_INFO: [{thread_name}] URL: {camera_url}")
    logger.info(f"SECTOR_INFO: [{thread_name}] Secteur: {sector_id}, Référence: {reference}")
    
    # Initialisation du lock pour cette caméra
    if camera_id not in camera_locks:
        camera_locks[camera_id] = threading.Lock()
    
    # INIT THE CAMERA
    logger.info(f"CAMERA_INIT: [{thread_name}] Initialisation capture caméra...")
    cap = cv2.VideoCapture(camera_url)
    
    # Configuration de la caméra
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Réduire le buffer
    cap.set(cv2.CAP_PROP_FPS, 25)
    
    # CHECK IF THE CAMERA IS OPENED
    if not cap.isOpened():
        logger.error(f"ERROR: [{thread_name}] Impossible d'ouvrir la caméra {camera_id} à l'URL {camera_url}")
        return
    
    # Informations sur la caméra
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps_set = cap.get(cv2.CAP_PROP_FPS)
    logger.info(f"CAMERA_SPECS: [{thread_name}] Résolution: {width}x{height}, FPS configuré: {fps_set}")

    # CREATE A KAFKA TOPIC FOR THE CAMERA
    topic = f"frame_consumed_{camera_id}"
    logger.info(f"KAFKA_TOPIC: [{thread_name}] Topic Kafka: {topic}")
    
    # START THE CAMERA ID COUNTER
    frame_id_counter = 1
    
    # Set target frame rate
    target_fps = 25
    frame_interval = 1 / target_fps
    logger.info(f"FPS_CONFIG: [{thread_name}] FPS cible: {target_fps} (intervalle: {frame_interval:.3f}s)")
    
    consecutive_failures = 0
    max_failures = 10
    
    try:
        while cap.isOpened():
            # SET A TIMER
            start_time = time.time()
            
            # READ A FRAME FROM THE CAMERA
            ret, frame = cap.read()
            
            # HANDLE CAMERA DISCONNECTION
            if not ret:
                consecutive_failures += 1
                logger.warning(f"WARNING: [{thread_name}] Échec lecture frame {frame_id_counter} (tentative {consecutive_failures}/{max_failures})")
                
                update_camera_stats(camera_id, 0, False)
                
                if consecutive_failures >= max_failures:
                    logger.error(f"ERROR: [{thread_name}] Trop d'échecs consécutifs, arrêt de la caméra {camera_id}")
                    break
                
                # TRY TO RECONNECT
                logger.info(f"RECONNECT: [{thread_name}] Tentative de reconnexion...")
                time.sleep(2)
                cap.release()
                cap = cv2.VideoCapture(camera_url)
                if not cap.isOpened():
                    logger.error(f"ERROR: [{thread_name}] Échec reconnexion caméra {camera_id}")
                    break
                continue
            
            consecutive_failures = 0  # Reset sur succès
            
            # ENCODE THE FRAME avec optimisation de taille
            logger.debug(f"ENCODING: [{thread_name}] Encodage frame {frame_id_counter}...")
            
            # Redimensionner si la résolution est trop grande
            if width > 1280 or height > 720:
                scale_factor = min(1280/width, 720/height)
                new_width = int(width * scale_factor)
                new_height = int(height * scale_factor)
                frame = cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)
                logger.debug(f"RESIZE: [{thread_name}] Frame redimensionnée: {width}x{height} -> {new_width}x{new_height}")
            
            # Encodage avec qualité adaptative basée sur la taille cible
            quality = 60  # Qualité de base
            max_size_kb = 800  # Taille max souhaitée en KB
            
            for attempt in range(3):  # 3 tentatives maximum
                encode_params = [cv2.IMWRITE_JPEG_QUALITY, quality]
                ret_encode, buffer = cv2.imencode('.jpg', frame, encode_params)
                
                if not ret_encode:
                    logger.error(f"ERROR: [{thread_name}] Échec encodage frame {frame_id_counter}")
                    update_camera_stats(camera_id, 0, False)
                    break
                
                frame_size_bytes = len(buffer.tobytes())
                frame_size_kb = frame_size_bytes / 1024
                
                # Si la taille est acceptable, on continue
                if frame_size_kb <= max_size_kb:
                    break
                
                # Sinon, on réduit la qualité
                quality = max(20, quality - 15)  # Minimum 20% de qualité
                logger.debug(f"QUALITY_REDUCE: [{thread_name}] Taille trop grande ({frame_size_kb:.1f}KB), réduction qualité à {quality}%")
            
            if not ret_encode:
                continue
            
            # Vérification finale de la taille
            frame_size_bytes = len(buffer.tobytes())
            frame_size_mb = frame_size_bytes / (1024 * 1024)
            
            # Alerte si la frame est encore trop grande
            if frame_size_mb > 8:  # 8 MB limite d'alerte
                logger.warning(f"WARNING: [{thread_name}] Frame très volumineuse: {frame_size_mb:.2f}MB")
            
            frame_hex = buffer.tobytes().hex()
            
            # INIT THE KAFKA MESSAGE
            message = {
                "timestamp": start_time,
                "frame": frame_hex,
                "camera_id": camera_id,
                "frame_sent_time": datetime.now().isoformat(),
                "sector_id": sector_id,
                "frame_id": frame_id_counter,
                "reference": reference,
                "frame_size_bytes": frame_size_bytes,
                "frame_size_mb": round(frame_size_mb, 3),
                "resolution": f"{width}x{height}"
            }
            
            # SEND THE MESSAGE TO KAFKA
            kafka_success = False
            try:
                if producer:
                    future = producer.send(topic, value=message)
                    producer.flush()
                    kafka_success = True
                    
                    if frame_id_counter % 25 == 0:  # Log toutes les 25 frames (1 par seconde à 25 FPS)
                        logger.info(f"KAFKA_SENT: [{thread_name}] Frame {frame_id_counter} envoyée - Taille: {frame_size_mb:.3f}MB")
                else:
                    logger.error(f"ERROR: [{thread_name}] Producteur Kafka indisponible")
                    
            except Exception as e:
                logger.error(f"ERROR: [{thread_name}] Erreur envoi Kafka frame {frame_id_counter}: {e}")
            
            # Mise à jour des statistiques
            update_camera_stats(camera_id, frame_size_mb, kafka_success)
            
            # INCREMENT THE FRAME ID FOR THE NEXT FRAME
            frame_id_counter += 1
            
            # CALCULATE THE TIME TAKEN TO PROCESS THE FRAME
            process_time = time.time() - start_time
            
            # Calculate remaining time to maintain target FPS
            remaining_time = frame_interval - process_time
            if remaining_time > 0:
                time.sleep(remaining_time)
            else:
                logger.debug(f"WARNING: [{thread_name}] Traitement long: {process_time:.3f}s > {frame_interval:.3f}s")
            
            # CLEAR THE CAMERA BUFFER (réduire pour éviter les délais)
            for _ in range(2):  # Réduit de 5 à 2
                cap.read()
    
    except Exception as e:
        logger.error(f"FATAL_ERROR: [{thread_name}] Erreur fatale caméra {camera_id}: {str(e)}")
    finally:
        cap.release()
        logger.info(f"STREAM_END: [{thread_name}] Stream caméra {camera_id} arrêté")

# ------------------------ API Endpoints ------------------------

@app.get("/camera/{camera_id}/start")
async def start_camera(camera_id: int, db: AsyncSession = Depends(get_users_db)):
    """Démarrer une caméra avec debugging"""
    logger.info(f"API_REQUEST: Demande démarrage caméra {camera_id}")
    
    # Vérification existence caméra
    try:
        camera = await db.execute(select(Camera).filter(Camera.id == camera_id))
        camera = camera.scalars().first()
        
        if not camera:
            logger.error(f"ERROR: Caméra {camera_id} non trouvée en base")
            raise HTTPException(status_code=404, detail="Camera not found")
        
        logger.info(f"SUCCESS: Caméra trouvée: {camera.url}")
    except Exception as e:
        logger.error(f"ERROR: Erreur base de données: {e}")
        raise HTTPException(status_code=500, detail="Database error")

    # Démarrage du thread
    try:
        thread = threading.Thread(
            target=read_and_send_frames,
            args=(camera.id, camera.url, camera.sector_id, camera.referance),
            daemon=True,
            name=f"Camera-{camera.id}-Manual"
        )
        thread.start()
        logger.info(f"SUCCESS: Thread caméra {camera_id} démarré")
        
        # Attendre un peu pour le démarrage
        time.sleep(3)
        
        # Appel au service de traitement
        try:
            logger.info(f"PROCESSOR_CALL: Appel service traitement pour caméra {camera_id}")
            response = requests.get(f"http://127.0.0.1:8002/process/{camera_id}", timeout=10)
            response.raise_for_status()
            logger.info(f"SUCCESS: Service traitement répondu: {response.status_code}")
            
            # Mise à jour statut caméra
            camera.activated = True
            await db.commit()
            await db.refresh(camera)
            logger.info(f"SUCCESS: Caméra {camera_id} marquée comme activée")
            
        except Exception as e:
            logger.error(f"WARNING: Erreur appel service traitement: {e}")
            # Ne pas faire échouer la requête pour cette erreur
            
    except Exception as e:
        logger.error(f"ERROR: Erreur démarrage thread caméra {camera_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to start camera")

    return {"message": f"Camera {camera_id} started successfully"}

@app.get("/debug/camera/{camera_id}/stats")
def get_camera_stats(camera_id: int):
    """Obtenir les statistiques d'une caméra"""
    if camera_id not in camera_stats:
        raise HTTPException(status_code=404, detail="Camera stats not found")
    
    stats = camera_stats[camera_id].copy()
    stats['success_rate'] = (stats['successful_frames'] / stats['total_frames'] * 100) if stats['total_frames'] > 0 else 0
    
    return stats

@app.get("/debug/kafka/test/{camera_id}")
def test_kafka_for_camera(camera_id: int):
    """Tester la réception Kafka pour une caméra"""
    topic = f"frame_consumed_{camera_id}"
    logger.info(f"KAFKA_TEST: Test réception Kafka pour topic: {topic}")
    
    messages = check_kafka_topic_messages(topic, timeout=10)
    
    return {
        "topic": topic,
        "messages_found": len(messages),
        "messages": messages,
        "kafka_connection": test_kafka_connection()
    }

@app.get("/debug/all_stats")
def get_all_stats():
    """Obtenir toutes les statistiques"""
    all_stats = {}
    for camera_id, stats in camera_stats.items():
        stats_copy = stats.copy()
        stats_copy['success_rate'] = (stats['successful_frames'] / stats['total_frames'] * 100) if stats['total_frames'] > 0 else 0
        all_stats[camera_id] = stats_copy
    
    return {
        "camera_stats": all_stats,
        "kafka_connection": test_kafka_connection(),
        "active_cameras": list(camera_stats.keys())
    }

@app.get("/health")
def status():
    """Health check avec informations détaillées"""
    return {
        "message": "Reader is up and running",
        "kafka_connection": test_kafka_connection(),
        "active_cameras": len(camera_stats),
        "producer_available": producer is not None
    }

# ------------------------ Entry Point ------------------------

if __name__ == "__main__":
    logger.info("SERVER_START: Démarrage du serveur de lecture caméras")
    uvicorn.run("reader:app", host="0.0.0.0", port=8001, reload=True)