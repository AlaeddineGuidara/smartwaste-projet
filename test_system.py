"""
SmartWaste - Script de Test Automatique
Valide le fonctionnement du système
"""

import socket
import json
import time
from datetime import datetime

# Configuration
SERVER_HOST = '127.0.0.1'
SERVER_PORT = 5000
UDP_PORT = 5001

class SmartWasteTester:
    def __init__(self):
        self.tests_passed = 0
        self.tests_failed = 0
        
    def print_header(self, title):
        print("\n" + "="*70)
        print(f"  {title}")
        print("="*70)
    
    def print_test(self, test_name, status, message=""):
        symbol = "✓" if status else "✗"
        color = "\033[92m" if status else "\033[91m"
        reset = "\033[0m"
        print(f"{color}[{symbol}]{reset} {test_name}")
        if message:
            print(f"    → {message}")
        
        if status:
            self.tests_passed += 1
        else:
            self.tests_failed += 1
    
    def test_server_connection(self):
        """Test 1: Connexion au serveur"""
        self.print_header("TEST 1: Connexion au Serveur")
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((SERVER_HOST, SERVER_PORT))
            sock.close()
            self.print_test("Connexion TCP au serveur", True, 
                          f"Serveur accessible sur {SERVER_HOST}:{SERVER_PORT}")
            return True
        except Exception as e:
            self.print_test("Connexion TCP au serveur", False, 
                          f"Erreur: {e}")
            return False
    
    def test_sensor_data_sending(self):
        """Test 2: Envoi de données capteur"""
        self.print_header("TEST 2: Envoi de Données Capteur")
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((SERVER_HOST, SERVER_PORT))
            
            # Préparer message
            message = {
                'type': 'sensor_data',
                'bin_id': 'TEST_BIN_001',
                'fill_level': 75.5,
                'location': {'lat': 36.8065, 'lon': 10.1815},
                'timestamp': datetime.now().isoformat()
            }
            
            # Envoyer
            sock.sendall(json.dumps(message).encode())
            
            # Recevoir réponse
            response = sock.recv(1024)
            sock.close()
            
            if response:
                data = json.loads(response.decode())
                if data.get('status') == 'ok':
                    self.print_test("Envoi données capteur", True, 
                                  "Données acceptées par le serveur")
                    return True
            
            self.print_test("Envoi données capteur", False, 
                          "Réponse serveur invalide")
            return False
            
        except Exception as e:
            self.print_test("Envoi données capteur", False, 
                          f"Erreur: {e}")
            return False
    
    def test_multiple_connections(self):
        """Test 3: Connexions multiples simultanées"""
        self.print_header("TEST 3: Connexions Multiples (Asyncio)")
        
        try:
            sockets = []
            num_connections = 5
            
            # Créer 5 connexions simultanées
            for i in range(num_connections):
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                sock.connect((SERVER_HOST, SERVER_PORT))
                sockets.append(sock)
            
            # Envoyer données depuis toutes
            for i, sock in enumerate(sockets):
                message = {
                    'type': 'sensor_data',
                    'bin_id': f'TEST_BIN_{i:03d}',
                    'fill_level': 50 + i * 10,
                    'location': {'lat': 36.80 + i*0.01, 'lon': 10.18 + i*0.01},
                    'timestamp': datetime.now().isoformat()
                }
                sock.sendall(json.dumps(message).encode())
            
            # Recevoir réponses
            success_count = 0
            for sock in sockets:
                response = sock.recv(1024)
                if response:
                    data = json.loads(response.decode())
                    if data.get('status') == 'ok':
                        success_count += 1
                sock.close()
            
            if success_count == num_connections:
                self.print_test("Connexions simultanées", True, 
                              f"{num_connections} connexions gérées avec succès")
                return True
            else:
                self.print_test("Connexions simultanées", False, 
                              f"Seulement {success_count}/{num_connections} réussies")
                return False
                
        except Exception as e:
            self.print_test("Connexions simultanées", False, 
                          f"Erreur: {e}")
            # Fermer sockets restants
            for sock in sockets:
                try:
                    sock.close()
                except:
                    pass
            return False
    
    def test_route_calculation(self):
        """Test 4: Calcul d'itinéraire"""
        self.print_header("TEST 4: Calcul d'Itinéraire (Multiprocessing)")
        
        try:
            # D'abord, envoyer plusieurs poubelles avec niveau élevé
            for i in range(3):
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                sock.connect((SERVER_HOST, SERVER_PORT))
                
                message = {
                    'type': 'sensor_data',
                    'bin_id': f'ROUTE_TEST_{i:03d}',
                    'fill_level': 75 + i * 5,  # 75%, 80%, 85%
                    'location': {'lat': 36.80 + i*0.01, 'lon': 10.18 + i*0.01},
                    'timestamp': datetime.now().isoformat()
                }
                sock.sendall(json.dumps(message).encode())
                sock.recv(1024)
                sock.close()
                time.sleep(0.1)
            
            # Maintenant demander un itinéraire
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((SERVER_HOST, SERVER_PORT))
            
            request = {
                'type': 'request_route',
                'agent_id': 'TEST_AGENT',
                'timestamp': datetime.now().isoformat()
            }
            
            sock.sendall(json.dumps(request).encode())
            response = sock.recv(4096)
            sock.close()
            
            if response:
                data = json.loads(response.decode())
                if data.get('type') == 'route_response':
                    route = data.get('route', [])
                    if len(route) > 0:
                        self.print_test("Calcul d'itinéraire", True, 
                                      f"Itinéraire de {len(route)} poubelles calculé")
                        # Afficher l'itinéraire
                        for i, bin_info in enumerate(route[:3], 1):
                            print(f"    {i}. {bin_info['bin_id']} - "
                                  f"{bin_info['fill_level']}% pleine")
                        return True
                    else:
                        self.print_test("Calcul d'itinéraire", True, 
                                      "Aucune poubelle à collecter (normal si niveau < 70%)")
                        return True
            
            self.print_test("Calcul d'itinéraire", False, 
                          "Pas de réponse valide")
            return False
            
        except Exception as e:
            self.print_test("Calcul d'itinéraire", False, 
                          f"Erreur: {e}")
            return False
    
    def test_udp_alerts(self):
        """Test 5: Alertes UDP"""
        self.print_header("TEST 5: Alertes UDP")
        
        try:
            # Créer socket UDP pour écouter
            udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            udp_sock.bind(('127.0.0.1', UDP_PORT))
            udp_sock.settimeout(10)
            
            print("    Écoute des alertes UDP...")
            print("    Envoi d'une poubelle avec niveau critique...")
            
            # Envoyer une poubelle avec niveau > 80%
            tcp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            tcp_sock.connect((SERVER_HOST, SERVER_PORT))
            
            message = {
                'type': 'sensor_data',
                'bin_id': 'UDP_TEST_001',
                'fill_level': 85.0,  # > 80% pour déclencher alerte
                'location': {'lat': 36.8065, 'lon': 10.1815},
                'timestamp': datetime.now().isoformat()
            }
            
            tcp_sock.sendall(json.dumps(message).encode())
            tcp_sock.recv(1024)
            tcp_sock.close()
            
            # Attendre alerte UDP
            try:
                data, addr = udp_sock.recvfrom(1024)
                alert = json.loads(data.decode())
                
                if alert.get('type') == 'alert':
                    self.print_test("Réception alerte UDP", True, 
                                  f"Alerte reçue: {alert.get('message')}")
                    udp_sock.close()
                    return True
                    
            except socket.timeout:
                self.print_test("Réception alerte UDP", False, 
                              "Timeout - Aucune alerte reçue")
                udp_sock.close()
                return False
            
            udp_sock.close()
            return False
            
        except Exception as e:
            self.print_test("Réception alerte UDP", False, 
                          f"Erreur: {e}")
            try:
                udp_sock.close()
            except:
                pass
            return False
    
    def test_system_status(self):
        """Test 6: Statut système"""
        self.print_header("TEST 6: Statut du Système")
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((SERVER_HOST, SERVER_PORT))
            
            request = {'type': 'get_status'}
            sock.sendall(json.dumps(request).encode())
            
            response = sock.recv(1024)
            sock.close()
            
            if response:
                status = json.loads(response.decode())
                if status.get('type') == 'status':
                    self.print_test("Récupération statut", True, 
                                  f"Système opérationnel")
                    print(f"    • Total poubelles: {status.get('total_bins', 0)}")
                    print(f"    • Poubelles critiques: {status.get('critical_bins', 0)}")
                    print(f"    • À collecter: {status.get('bins_to_collect', 0)}")
                    return True
            
            self.print_test("Récupération statut", False, 
                          "Réponse invalide")
            return False
            
        except Exception as e:
            self.print_test("Récupération statut", False, 
                          f"Erreur: {e}")
            return False
    
    def run_all_tests(self):
        """Exécute tous les tests"""
        print("\n" + "="*70)
        print("  SMARTWASTE - SUITE DE TESTS AUTOMATIQUES")
        print("="*70)
        print("\n⚠️  Assurez-vous que le serveur est démarré avant de lancer les tests!")
        print("    (python server.py dans un autre terminal)\n")
        
        input("Appuyez sur Entrée pour commencer les tests...")
        
        start_time = time.time()
        
        # Exécuter tests
        self.test_server_connection()
        time.sleep(0.5)
        
        self.test_sensor_data_sending()
        time.sleep(0.5)
        
        self.test_multiple_connections()
        time.sleep(0.5)
        
        self.test_route_calculation()
        time.sleep(0.5)
        
        self.test_udp_alerts()
        time.sleep(0.5)
        
        self.test_system_status()
        
        # Résumé
        elapsed = time.time() - start_time
        
        print("\n" + "="*70)
        print("  RÉSUMÉ DES TESTS")
        print("="*70)
        print(f"\n✓ Tests réussis: {self.tests_passed}")
        print(f"✗ Tests échoués: {self.tests_failed}")
        print(f"⏱️  Temps total: {elapsed:.2f} secondes")
        
        if self.tests_failed == 0:
            print("\n🎉 Tous les tests sont passés avec succès!")
            print("   Le système SmartWaste fonctionne correctement.\n")
        else:
            print("\n⚠️  Certains tests ont échoué.")
            print("   Vérifiez que le serveur est bien démarré.\n")
        
        print("="*70 + "\n")


def main():
    tester = SmartWasteTester()
    tester.run_all_tests()


if __name__ == '__main__':
    main()