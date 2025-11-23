"""
SmartWaste - Serveur Central
Gestion intelligente des déchets urbains
"""

import asyncio
import json
import socket
from datetime import datetime
from multiprocessing import Process, Queue, Manager
import time
import logging

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('SmartWaste-Server')

# Configuration
TCP_HOST = '127.0.0.1'
TCP_PORT = 5000
UDP_PORT = 5001
FILL_THRESHOLD = 70  # Seuil de remplissage pour collecte


class SmartWasteServer:
    def __init__(self):
        self.manager = Manager()
        self.bins_data = self.manager.dict()  # Données partagées entre processus
        self.route_queue = Queue()  # File pour calculs d'itinéraires
        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.clients = []  # Liste des agents connectés
        
    async def handle_client(self, reader, writer):
        """Gère les connexions TCP des clients (capteurs et agents)"""
        addr = writer.get_extra_info('peername')
        logger.info(f"Nouvelle connexion de {addr}")
        
        try:
            while True:
                data = await reader.read(1024)
                if not data:
                    break
                
                try:
                    message = json.loads(data.decode())
                    await self.process_message(message, writer, addr)
                except json.JSONDecodeError:
                    logger.error(f"Message invalide de {addr}")
                    
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Erreur avec {addr}: {e}")
        finally:
            logger.info(f"Déconnexion de {addr}")
            writer.close()
            await writer.wait_closed()
    
    async def process_message(self, message, writer, addr):
        """Traite les messages reçus"""
        msg_type = message.get('type')
        
        if msg_type == 'sensor_data':
            # Données d'un capteur
            bin_id = message['bin_id']
            fill_level = message['fill_level']
            location = message['location']
            timestamp = message['timestamp']
            
            # Stocker les données
            self.bins_data[bin_id] = {
                'fill_level': fill_level,
                'location': location,
                'timestamp': timestamp,
                'addr': addr
            }
            
            logger.info(f"Poubelle {bin_id}: {fill_level}% pleine")
            
            # Envoyer alerte UDP si > 80%
            if fill_level > 80:
                await self.send_udp_alert(bin_id, fill_level, location)
            
            # Réponse au capteur
            response = {
                'status': 'ok',
                'message': 'Données reçues'
            }
            writer.write(json.dumps(response).encode())
            await writer.drain()
            
        elif msg_type == 'request_route':
            # Un agent demande un itinéraire
            logger.info(f"Demande d'itinéraire de {addr}")
            
            # Ajouter l'agent à la liste
            if addr not in self.clients:
                self.clients.append(addr)
            
            # Calculer l'itinéraire (appel multiprocessing)
            route = self.calculate_route_sync()
            
            response = {
                'type': 'route_response',
                'route': route,
                'timestamp': datetime.now().isoformat()
            }
            
            writer.write(json.dumps(response).encode())
            await writer.drain()
            
        elif msg_type == 'get_status':
            # Demande de statut global
            status = self.get_system_status()
            writer.write(json.dumps(status).encode())
            await writer.drain()
    
    async def send_udp_alert(self, bin_id, fill_level, location):
        """Envoie une alerte UDP aux agents"""
        alert = {
            'type': 'alert',
            'bin_id': bin_id,
            'fill_level': fill_level,
            'location': location,
            'message': f'ALERTE: Poubelle {bin_id} à {fill_level}%',
            'timestamp': datetime.now().isoformat()
        }
        
        # Broadcast sur le réseau local
        message = json.dumps(alert).encode()
        self.udp_socket.sendto(message, ('127.0.0.1', UDP_PORT))
        logger.warning(f"Alerte UDP envoyée pour {bin_id}")
    
    def calculate_route_sync(self):
        """Calcule l'itinéraire de manière synchrone (simule multiprocessing)"""
        # Filtrer les poubelles au-dessus du seuil
        bins_to_collect = []
        for bin_id, data in self.bins_data.items():
            if data['fill_level'] >= FILL_THRESHOLD:
                bins_to_collect.append({
                    'bin_id': bin_id,
                    'fill_level': data['fill_level'],
                    'location': data['location']
                })
        
        # Trier par niveau de remplissage (priorité)
        bins_to_collect.sort(key=lambda x: x['fill_level'], reverse=True)
        
        # Algorithme simple du plus proche voisin
        if not bins_to_collect:
            return []
        
        route = []
        current_location = {'lat': 36.8065, 'lon': 10.1815}  # Point de départ (dépôt)
        remaining = bins_to_collect.copy()
        
        while remaining:
            # Trouver le plus proche
            nearest = min(remaining, key=lambda b: self.calculate_distance(
                current_location, b['location']
            ))
            route.append(nearest)
            current_location = nearest['location']
            remaining.remove(nearest)
        
        logger.info(f"Itinéraire calculé: {len(route)} poubelles")
        return route
    
    @staticmethod
    def calculate_distance(loc1, loc2):
        """Calcule la distance euclidienne entre deux points"""
        return ((loc1['lat'] - loc2['lat'])**2 + 
                (loc1['lon'] - loc2['lon'])**2)**0.5
    
    def get_system_status(self):
        """Retourne le statut du système"""
        total_bins = len(self.bins_data)
        critical_bins = sum(1 for data in self.bins_data.values() 
                           if data['fill_level'] > 80)
        full_bins = sum(1 for data in self.bins_data.values() 
                       if data['fill_level'] >= FILL_THRESHOLD)
        
        return {
            'type': 'status',
            'total_bins': total_bins,
            'critical_bins': critical_bins,
            'bins_to_collect': full_bins,
            'timestamp': datetime.now().isoformat()
        }
    
    async def start(self):
        """Démarre le serveur"""
        server = await asyncio.start_server(
            self.handle_client, TCP_HOST, TCP_PORT
        )
        
        addr = server.sockets[0].getsockname()
        logger.info(f"Serveur TCP démarré sur {addr}")
        logger.info(f"Port UDP pour alertes: {UDP_PORT}")
        logger.info("En attente de connexions...")
        
        async with server:
            await server.serve_forever()


def main():
    """Point d'entrée principal"""
    server = SmartWasteServer()
    try:
        asyncio.run(server.start())
    except KeyboardInterrupt:
        logger.info("Arrêt du serveur...")


if __name__ == '__main__':
    main()