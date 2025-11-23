"""
SmartWaste - Script de Lancement Automatique
Lance tout le système pour la démonstration
"""

import subprocess
import time
import sys
import os

def print_banner():
    print("\n" + "="*70)
    print("  ██████╗ ███╗   ███╗ █████╗ ██████╗ ████████╗██╗    ██╗ █████╗ ███████╗████████╗███████╗")
    print("  ██╔════╝ ████╗ ████║██╔══██╗██╔══██╗╚══██╔══╝██║    ██║██╔══██╗██╔════╝╚══██╔══╝██╔════╝")
    print("  ╚█████╗  ██╔████╔██║███████║██████╔╝   ██║   ██║ █╗ ██║███████║███████╗   ██║   █████╗")
    print("  ╚═══██║ ██║╚██╔╝██║██╔══██║██╔══██╗   ██║   ██║███╗██║██╔══██║╚════██║   ██║   ██╔══╝")
    print("  ██████╔╝██║ ╚═╝ ██║██║  ██║██║  ██║   ██║   ╚███╔███╔╝██║  ██║███████║   ██║   ███████╗")
    print("  ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝    ╚══╝╚══╝ ╚═╝  ╚═╝╚══════╝   ╚═╝   ╚══════╝")
    print("\n  Système de Gestion Intelligente des Déchets Urbains")
    print("="*70 + "\n")

def main():
    print_banner()
    
    print("🚀 Démarrage du système SmartWaste...\n")
    
    processes = []
    
    try:
        # 1. Démarrer le serveur
        print("📡 Démarrage du serveur central...")
        server_process = subprocess.Popen(
            [sys.executable, 'server.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT
        )
        processes.append(("Serveur", server_process))
        time.sleep(2)
        print("   ✓ Serveur démarré\n")
        
        # 2. Démarrer plusieurs capteurs
        num_sensors = 5
        print(f"🗑️  Démarrage de {num_sensors} capteurs IoT...")
        
        locations = [
            (36.8065, 10.1815),  # Tunis Centre
            (36.8105, 10.1825),
            (36.8025, 10.1805),
            (36.8085, 10.1835),
            (36.8045, 10.1795)
        ]
        
        for i in range(num_sensors):
            bin_id = f"BIN_{i+1:03d}"
            lat, lon = locations[i]
            
            sensor_process = subprocess.Popen(
                [sys.executable, 'sensor_client.py', bin_id, str(lat), str(lon)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT
            )
            processes.append((f"Capteur {bin_id}", sensor_process))
            print(f"   ✓ Capteur {bin_id} démarré")
            time.sleep(0.5)
        
        print("\n👷 Démarrage de l'application agent...")
        time.sleep(1)
        
        # 3. Démarrer le client agent (interactif)
        print("\n" + "="*70)
        print("ℹ️  Le système est maintenant opérationnel!")
        print("="*70)
        print("\n📊 Composants actifs:")
        print("   • Serveur central (TCP: 5000, UDP: 5001)")
        print(f"   • {num_sensors} capteurs IoT simulés")
        print("   • Application agent municipal prête\n")
        
        print("🎯 Pour tester le système:")
        print("   1. Ouvrez un NOUVEAU terminal")
        print("   2. Exécutez: python agent_client.py")
        print("   3. Utilisez les commandes dans l'interface agent\n")
        
        print("💡 Commandes agent disponibles:")
        print("   [r] - Demander un itinéraire de collecte")
        print("   [s] - Voir le statut du système")
        print("   [a] - Voir les alertes reçues")
        print("   [q] - Quitter\n")
        
        print("⏳ Les capteurs envoient des données toutes les 10 secondes...")
        print("⚠️  Des alertes UDP seront envoyées si une poubelle dépasse 80%\n")
        
        print("Appuyez sur Ctrl+C pour arrêter tout le système\n")
        print("="*70 + "\n")
        
        # Garder le script actif
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt du système en cours...\n")
        
        for name, process in processes:
            print(f"   • Arrêt {name}...")
            process.terminate()
            time.sleep(0.2)
        
        print("\n✓ Système SmartWaste arrêté\n")
        sys.exit(0)

if __name__ == '__main__':
    main()