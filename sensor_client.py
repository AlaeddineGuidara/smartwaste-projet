"""
SmartWaste - Client Capteur (Simulateur)
Simule un capteur IoT dans une poubelle
Utilise threading pour gérer 3 tâches parallèles
"""

import socket
import json
import random
import time
import threading
from datetime import datetime
import logging

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Configuration
SERVER_HOST = '127.0.0.1'
SERVER_PORT = 5000


class SmartBinSensor:
    def __init__(self, bin_id, location):
        self.bin_id = bin_id
        self.location = location
        self.fill_level = random.randint(0, 50)  # Niveau initial
        self.running = True
        self.logger = logging.getLogger(f'Capteur-{bin_id}')
        
    def simulate_filling(self):
        """Thread 1: Simule le remplissage progressif de la poubelle"""
        self.logger.info(f"Démarrage simulation remplissage pour {self.bin_id}")
        
        while self.running:
            # Augmente aléatoirement le niveau
            increase = random.uniform(0.5, 3.0)
            self.fill_level = min(100, self.fill_level + increase)
            
            # Parfois, la poubelle est vidée
            if random.random() < 0.05:  # 5% de chance
                self.logger.info(f"{self.bin_id} a été vidée!")
                self.fill_level = random.randint(0, 10)
            
            time.sleep(5)  # Mise à jour toutes les 5 secondes
    
    def send_data(self):
        """Thread 2: Envoie les données au serveur"""
        self.logger.info(f"Démarrage envoi données pour {self.bin_id}")
        
        while self.running:
            try:
                # Connexion au serveur
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect((SERVER_HOST, SERVER_PORT))
                
                # Préparer le message
                message = {
                    'type': 'sensor_data',
                    'bin_id': self.bin_id,
                    'fill_level': round(self.fill_level, 2),
                    'location': self.location,
                    'timestamp': datetime.now().isoformat()
                }
                
                # Envoyer
                sock.sendall(json.dumps(message).encode())
                
                # Recevoir réponse
                response = sock.recv(1024)
                if response:
                    resp_data = json.loads(response.decode())
                    if resp_data['status'] == 'ok':
                        self.logger.info(
                            f"{self.bin_id}: {self.fill_level:.1f}% - Envoyé ✓"
                        )
                
                sock.close()
                
            except Exception as e:
                self.logger.error(f"Erreur envoi: {e}")
            
            time.sleep(10)  # Envoie toutes les 10 secondes
    
    def monitor_status(self):
        """Thread 3: Surveille l'état local et alerte si critique"""
        self.logger.info(f"Démarrage surveillance pour {self.bin_id}")
        
        while self.running:
            if self.fill_level > 90:
                self.logger.warning(
                    f"⚠️  {self.bin_id} CRITIQUE: {self.fill_level:.1f}%"
                )
            elif self.fill_level > 70:
                self.logger.warning(
                    f"⚠️  {self.bin_id} Attention: {self.fill_level:.1f}%"
                )
            
            time.sleep(15)  # Vérification toutes les 15 secondes
    
    def start(self):
        """Démarre tous les threads"""
        self.logger.info(f"Démarrage du capteur {self.bin_id}")
        
        # Créer et démarrer les threads
        t1 = threading.Thread(target=self.simulate_filling, daemon=True)
        t2 = threading.Thread(target=self.send_data, daemon=True)
        t3 = threading.Thread(target=self.monitor_status, daemon=True)
        
        t1.start()
        t2.start()
        t3.start()
        
        # Attendre
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("Arrêt du capteur...")
            self.running = False


def main():
    """Point d'entrée - peut lancer plusieurs capteurs"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python sensor_client.py <bin_id> [lat] [lon]")
        print("Exemple: python sensor_client.py BIN_001 36.8065 10.1815")
        sys.exit(1)
    
    bin_id = sys.argv[1]
    lat = float(sys.argv[2]) if len(sys.argv) > 2 else random.uniform(36.80, 36.82)
    lon = float(sys.argv[3]) if len(sys.argv) > 3 else random.uniform(10.18, 10.20)
    
    location = {'lat': lat, 'lon': lon}
    
    sensor = SmartBinSensor(bin_id, location)
    sensor.start()


if __name__ == '__main__':
    main()