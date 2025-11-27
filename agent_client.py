"""
SmartWaste - Client Agent Municipal
Application pour les agents de collecte
"""

import socket
import json
import threading
import time
from datetime import datetime
import logging

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('Agent-Municipal')

# Configuration
SERVER_HOST = '127.0.0.1'
SERVER_PORT = 5000
UDP_PORT = 5001


class MunicipalAgentClient:
    def __init__(self, agent_id):
        self.agent_id = agent_id
        self.running = True
        self.current_route = []
        self.alerts = []
        
    def receive_udp_alerts(self):
        """Thread 1: Écoute les alertes UDP du serveur"""
        logger.info("Démarrage écoute alertes UDP...")
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(('127.0.0.1', UDP_PORT))
        sock.settimeout(1.0)
        
        while self.running:
            try:
                data, addr = sock.recvfrom(1024)
                alert = json.loads(data.decode())
                
                if alert['type'] == 'alert':
                    self.alerts.append(alert)
                    logger.warning(
                        f"🚨 ALERTE: {alert['bin_id']} - "
                        f"{alert['fill_level']}% pleine"
                    )
                    self.display_alert(alert)
                    
            except socket.timeout:
                continue
            except Exception as e:
                logger.error(f"Erreur UDP: {e}")
        
        sock.close()
    
    def request_route(self):
        """Thread 2: Demande périodiquement un itinéraire au serveur"""
        logger.info("Démarrage demandes d'itinéraires...")
        
        while self.running:
            try:
                # Utiliser create_connection avec timeout pour éviter de bloquer
                sock = socket.create_connection((SERVER_HOST, SERVER_PORT), timeout=5)
                sock.settimeout(5)
                
                # Demander un itinéraire
                request = {
                    'type': 'request_route',
                    'agent_id': self.agent_id,
                    'timestamp': datetime.now().isoformat()
                }
                
                sock.sendall(json.dumps(request).encode())
                
                # Recevoir la réponse
                response = sock.recv(4096)
                if response:
                    data = json.loads(response.decode())
                    if data['type'] == 'route_response':
                        self.current_route = data['route']
                        self.display_route()
                
                sock.close()
                
            except Exception as e:
                logger.error(f"Erreur demande itinéraire: {e}")
            
            time.sleep(30)  # Demande toutes les 30 secondes
    
    def display_interface(self):
        """Thread 3: Interface utilisateur simple (CLI)"""
        logger.info("Démarrage interface agent...")
        
        print("\n" + "="*60)
        print(f"  SMARTWASTE - Agent {self.agent_id}")
        print("="*60)
        print("\nCommandes disponibles:")
        print("  [r] - Demander itinéraire")
        print("  [s] - Afficher statut système")
        print("  [a] - Afficher alertes")
        print("  [q] - Quitter")
        print("="*60 + "\n")
        
        while self.running:
            try:
                cmd = input("Commande > ").strip().lower()
                
                if cmd == 'r':
                    self.force_route_request()
                elif cmd == 's':
                    self.request_system_status()
                elif cmd == 'a':
                    self.display_all_alerts()
                elif cmd == 'q':
                    logger.info("Arrêt de l'application...")
                    self.running = False
                else:
                    print("Commande inconnue")
                    
            except EOFError:
                break
            except Exception as e:
                logger.error(f"Erreur interface: {e}")
    
    def display_route(self):
        """Affiche l'itinéraire reçu"""
        if not self.current_route:
            print("\n📍 Aucune poubelle à collecter pour le moment")
            return
        
        print("\n" + "="*60)
        print(f"📍 ITINÉRAIRE DE COLLECTE ({len(self.current_route)} poubelles)")
        print("="*60)
        
        for i, bin_info in enumerate(self.current_route, 1):
            print(f"{i}. {bin_info['bin_id']} - "
                  f"{bin_info['fill_level']}% pleine - "
                  f"Position: ({bin_info['location']['lat']:.4f}, "
                  f"{bin_info['location']['lon']:.4f})")
        
        print("="*60 + "\n")
    
    def display_alert(self, alert):
        """Affiche une alerte reçue"""
        print(f"\n🚨 [{alert['timestamp']}] {alert['message']}")
    
    def display_all_alerts(self):
        """Affiche toutes les alertes"""
        if not self.alerts:
            print("\n📭 Aucune alerte")
            return
        
        print("\n" + "="*60)
        print(f"🚨 ALERTES REÇUES ({len(self.alerts)})")
        print("="*60)
        
        for alert in self.alerts[-10:]:  # 10 dernières
            print(f"• {alert['bin_id']} - {alert['fill_level']}% - "
                  f"{alert['timestamp']}")
        
        print("="*60 + "\n")
    
    def force_route_request(self):
        """Force une demande d'itinéraire immédiate"""
        try:
            # Connexion rapide avec timeout pour ne pas bloquer l'interface
            sock = socket.create_connection((SERVER_HOST, SERVER_PORT), timeout=5)
            sock.settimeout(5)
            
            request = {
                'type': 'request_route',
                'agent_id': self.agent_id,
                'timestamp': datetime.now().isoformat()
            }
            
            sock.sendall(json.dumps(request).encode())
            response = sock.recv(4096)
            
            if response:
                data = json.loads(response.decode())
                if data['type'] == 'route_response':
                    self.current_route = data['route']
                    self.display_route()
            
            sock.close()
            
        except Exception as e:
            logger.error(f"Erreur: {e}")
    
    def request_system_status(self):
        """Demande le statut du système"""
        try:
            sock = socket.create_connection((SERVER_HOST, SERVER_PORT), timeout=5)
            sock.settimeout(5)
            
            request = {'type': 'get_status'}
            sock.sendall(json.dumps(request).encode())
            
            response = sock.recv(1024)
            if response:
                status = json.loads(response.decode())
                print("\n" + "="*60)
                print("📊 STATUT DU SYSTÈME")
                print("="*60)
                print(f"Total poubelles: {status['total_bins']}")
                print(f"Poubelles critiques (>80%): {status['critical_bins']}")
                print(f"Poubelles à collecter (>70%): {status['bins_to_collect']}")
                print("="*60 + "\n")
            
            sock.close()
            
        except Exception as e:
            logger.error(f"Erreur: {e}")
    
    def start(self):
        """Démarre l'application agent"""
        logger.info(f"Démarrage Agent {self.agent_id}")
        
        # Créer et démarrer les threads
        t1 = threading.Thread(target=self.receive_udp_alerts, daemon=True)
        t2 = threading.Thread(target=self.request_route, daemon=True)
        
        t1.start()
        t2.start()
        
        # Interface dans le thread principal
        self.display_interface()


def main():
    """Point d'entrée"""
    import sys
    
    agent_id = sys.argv[1] if len(sys.argv) > 1 else "AGENT_001"
    
    agent = MunicipalAgentClient(agent_id)
    try:
        agent.start()
    except KeyboardInterrupt:
        logger.info("Arrêt de l'agent...")


if __name__ == '__main__':
    main()