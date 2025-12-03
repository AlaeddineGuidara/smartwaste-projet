import threading
import socket
import json
import random
import time
from datetime import datetime
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 5000


class SmartBinSensor:
    def __init__(self, bin_id, location):
        self.bin_id = bin_id
        self.location = location
        self.fill_level = random.randint(0, 50)
        self.running = True
        self.logger = logging.getLogger(f'Capteur-{bin_id}')
        
        # ✅ Ajouter le lock
        self.lock = threading.Lock()
        
    def simulate_filling(self):
        """Thread 1: Simule le remplissage"""
        self.logger.info(f"Démarrage simulation pour {self.bin_id}")
        
        while self.running:
            increase = random.uniform(0.5, 3.0)
            
            # ✅ Protéger la modification
            with self.lock:
                self.fill_level = min(100, self.fill_level + increase)
                
                # Vidage occasionnel
                if random.random() < 0.05:
                    self.logger.info(f"{self.bin_id} a été vidée!")
                    self.fill_level = random.randint(0, 10)
            
            time.sleep(5)
    
    def send_data(self):
        """Thread 2: Envoie les données"""
        self.logger.info(f"Démarrage envoi pour {self.bin_id}")
        
        while self.running:
            try:
                # ✅ Protéger la lecture
                with self.lock:
                    current_level = self.fill_level
                
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect((SERVER_HOST, SERVER_PORT))
                
                message = {
                    'type': 'sensor_data',
                    'bin_id': self.bin_id,
                    'fill_level': round(current_level, 2),
                    'location': self.location,
                    'timestamp': datetime.now().isoformat()
                }
                
                sock.sendall(json.dumps(message).encode())
                response = sock.recv(1024)
                
                if response:
                    resp_data = json.loads(response.decode())
                    if resp_data['status'] == 'ok':
                        self.logger.info(
                            f"{self.bin_id}: {current_level:.1f}% - Envoyé ✓"
                        )
                
                sock.close()
                
            except Exception as e:
                self.logger.error(f"Erreur envoi: {e}")
            
            time.sleep(10)
    
    def monitor_status(self):
        """Thread 3: Surveille l'état"""
        self.logger.info(f"Démarrage surveillance pour {self.bin_id}")
        
        while self.running:
            # ✅ Protéger la lecture
            with self.lock:
                level = self.fill_level
            
            if level > 90:
                self.logger.warning(f"⚠️  {self.bin_id} CRITIQUE: {level:.1f}%")
            elif level > 70:
                self.logger.warning(f"⚠️  {self.bin_id} Attention: {level:.1f}%")
            
            time.sleep(15)
    
    def start(self):
        """Démarre tous les threads"""
        self.logger.info(f"Démarrage du capteur {self.bin_id}")
        
        t1 = threading.Thread(target=self.simulate_filling, daemon=True)
        t2 = threading.Thread(target=self.send_data, daemon=True)
        t3 = threading.Thread(target=self.monitor_status, daemon=True)
        
        t1.start()
        t2.start()
        t3.start()
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("Arrêt du capteur...")
            self.running = False


def main():
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python sensor_client.py <bin_id> [lat] [lon]")
        sys.exit(1)
    
    bin_id = sys.argv[1]
    lat = float(sys.argv[2]) if len(sys.argv) > 2 else random.uniform(36.80, 36.82)
    lon = float(sys.argv[3]) if len(sys.argv) > 3 else random.uniform(10.18, 10.20)
    
    location = {'lat': lat, 'lon': lon}
    
    sensor = SmartBinSensor(bin_id, location)
    sensor.start()


if __name__ == '__main__':
    main()