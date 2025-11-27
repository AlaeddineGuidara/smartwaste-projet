"""
SmartWaste - Interface Serveur avec Tkinter
Dashboard de monitoring en temps réel
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import asyncio
import json
import socket
from datetime import datetime
from multiprocessing import Manager
import threading
import time
from collections import deque


class SmartWasteServerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SmartWaste - Serveur Central")
        self.root.geometry("1200x800")
        self.root.configure(bg='#1e1e2e')
        
        # Configuration
        self.TCP_HOST = '127.0.0.1'
        self.TCP_PORT = 5000
        self.UDP_PORT = 5001
        self.FILL_THRESHOLD = 70
        
        # Données
        self.manager = Manager()
        self.bins_data = self.manager.dict()
        self.log_messages = deque(maxlen=100)
        self.server_running = False
        self.udp_socket = None
        
        # Statistiques
        self.stats = {
            'total_connections': 0,
            'total_alerts': 0,
            'total_routes': 0
        }
        
        self.create_ui()
        
    def create_ui(self):
        """Crée l'interface utilisateur"""
        
        # ============ HEADER ============
        header_frame = tk.Frame(self.root, bg='#2d2d44', height=80)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🗑️ SMARTWASTE",
            font=('Arial', 24, 'bold'),
            bg='#2d2d44',
            fg='#00ff88'
        )
        title_label.pack(side='left', padx=20, pady=15)
        
        subtitle_label = tk.Label(
            header_frame,
            text="Serveur Central de Gestion",
            font=('Arial', 12),
            bg='#2d2d44',
            fg='#aaaaaa'
        )
        subtitle_label.pack(side='left', padx=0, pady=15)
        
        # Bouton Start/Stop
        self.control_button = tk.Button(
            header_frame,
            text="▶ DÉMARRER SERVEUR",
            font=('Arial', 12, 'bold'),
            bg='#00ff88',
            fg='#1e1e2e',
            command=self.toggle_server,
            relief='flat',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        self.control_button.pack(side='right', padx=20, pady=15)
        
        # Status indicator
        self.status_label = tk.Label(
            header_frame,
            text="● ARRÊTÉ",
            font=('Arial', 11),
            bg='#2d2d44',
            fg='#ff5555'
        )
        self.status_label.pack(side='right', padx=10, pady=15)
        
        # ============ MAIN CONTAINER ============
        main_container = tk.Frame(self.root, bg='#1e1e2e')
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # ============ LEFT PANEL - STATS & BINS ============
        left_panel = tk.Frame(main_container, bg='#1e1e2e')
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        # Stats Cards
        stats_frame = tk.Frame(left_panel, bg='#1e1e2e')
        stats_frame.pack(fill='x', pady=(0, 10))
        
        self.create_stat_card(stats_frame, "Poubelles Actives", "0", "#00ff88", 0)
        self.create_stat_card(stats_frame, "Alertes Critiques", "0", "#ff5555", 1)
        self.create_stat_card(stats_frame, "À Collecter", "0", "#ffaa00", 2)
        self.create_stat_card(stats_frame, "Itinéraires Calculés", "0", "#5555ff", 3)
        
        # Bins List
        bins_frame = tk.LabelFrame(
            left_panel,
            text="📍 Poubelles en Temps Réel",
            font=('Arial', 11, 'bold'),
            bg='#2d2d44',
            fg='#ffffff',
            relief='flat',
            padx=10,
            pady=10
        )
        bins_frame.pack(fill='both', expand=True)
        
        # Treeview for bins
        columns = ('ID', 'Niveau', 'Position', 'Dernière MAJ')
        self.bins_tree = ttk.Treeview(bins_frame, columns=columns, show='headings', height=15)
        
        # Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Treeview', 
                       background='#2d2d44',
                       foreground='white',
                       fieldbackground='#2d2d44',
                       rowheight=25)
        style.configure('Treeview.Heading',
                       background='#1e1e2e',
                       foreground='white',
                       relief='flat')
        style.map('Treeview', background=[('selected', '#5555ff')])
        
        # Headers
        self.bins_tree.heading('ID', text='ID Poubelle')
        self.bins_tree.heading('Niveau', text='Remplissage')
        self.bins_tree.heading('Position', text='Localisation')
        self.bins_tree.heading('Dernière MAJ', text='Heure')
        
        # Columns width
        self.bins_tree.column('ID', width=120)
        self.bins_tree.column('Niveau', width=100)
        self.bins_tree.column('Position', width=180)
        self.bins_tree.column('Dernière MAJ', width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(bins_frame, orient='vertical', command=self.bins_tree.yview)
        self.bins_tree.configure(yscrollcommand=scrollbar.set)
        
        self.bins_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # ============ RIGHT PANEL - LOGS & ALERTS ============
        right_panel = tk.Frame(main_container, bg='#1e1e2e', width=400)
        right_panel.pack(side='right', fill='both', padx=(5, 0))
        right_panel.pack_propagate(False)
        
        # Alerts section
        alerts_frame = tk.LabelFrame(
            right_panel,
            text="🚨 Alertes Récentes",
            font=('Arial', 11, 'bold'),
            bg='#2d2d44',
            fg='#ff5555',
            relief='flat',
            padx=10,
            pady=10
        )
        alerts_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        self.alerts_text = scrolledtext.ScrolledText(
            alerts_frame,
            bg='#1e1e2e',
            fg='#ff5555',
            font=('Consolas', 9),
            height=10,
            relief='flat',
            wrap='word'
        )
        self.alerts_text.pack(fill='both', expand=True)
        
        # Logs section
        logs_frame = tk.LabelFrame(
            right_panel,
            text="📋 Journal Système",
            font=('Arial', 11, 'bold'),
            bg='#2d2d44',
            fg='#ffffff',
            relief='flat',
            padx=10,
            pady=10
        )
        logs_frame.pack(fill='both', expand=True)
        
        self.logs_text = scrolledtext.ScrolledText(
            logs_frame,
            bg='#1e1e2e',
            fg='#00ff88',
            font=('Consolas', 9),
            height=15,
            relief='flat',
            wrap='word'
        )
        self.logs_text.pack(fill='both', expand=True)
        
        # ============ FOOTER ============
        footer_frame = tk.Frame(self.root, bg='#2d2d44', height=40)
        footer_frame.pack(fill='x', padx=0, pady=0)
        footer_frame.pack_propagate(False)
        
        self.footer_label = tk.Label(
            footer_frame,
            text=f"TCP: {self.TCP_HOST}:{self.TCP_PORT} | UDP: {self.UDP_PORT} | Prêt",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#aaaaaa'
        )
        self.footer_label.pack(side='left', padx=20, pady=10)
        
    def create_stat_card(self, parent, title, value, color, column):
        """Crée une carte de statistique"""
        card = tk.Frame(parent, bg='#2d2d44', relief='flat')
        card.grid(row=0, column=column, padx=5, pady=5, sticky='ew')
        parent.grid_columnconfigure(column, weight=1)
        
        value_label = tk.Label(
            card,
            text=value,
            font=('Arial', 24, 'bold'),
            bg='#2d2d44',
            fg=color
        )
        value_label.pack(pady=(10, 0))
        
        title_label = tk.Label(
            card,
            text=title,
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#aaaaaa'
        )
        title_label.pack(pady=(0, 10))
        
        # Store reference for updates
        if not hasattr(self, 'stat_labels'):
            self.stat_labels = {}
        self.stat_labels[title] = value_label
        
    def toggle_server(self):
        """Démarre ou arrête le serveur"""
        if not self.server_running:
            self.start_server()
        else:
            self.stop_server()
    
    def start_server(self):
        """Démarre le serveur"""
        self.server_running = True
        self.control_button.config(text="⏸ ARRÊTER SERVEUR", bg='#ff5555')
        self.status_label.config(text="● EN LIGNE", fg='#00ff88')
        
        self.log("Démarrage du serveur SmartWaste...")
        self.log(f"TCP Server: {self.TCP_HOST}:{self.TCP_PORT}")
        self.log(f"UDP Alerts: {self.UDP_PORT}")
        
        # Créer socket UDP
        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        # Démarrer serveur asyncio dans un thread
        thread = threading.Thread(target=self.run_async_server, daemon=True)
        thread.start()
        
        # Démarrer l'update UI
        self.update_ui()
        
    def stop_server(self):
        """Arrête le serveur"""
        self.server_running = False
        self.control_button.config(text="▶ DÉMARRER SERVEUR", bg='#00ff88')
        self.status_label.config(text="● ARRÊTÉ", fg='#ff5555')
        
        self.log("Arrêt du serveur...")
        
        if self.udp_socket:
            self.udp_socket.close()
    
    def run_async_server(self):
        """Lance le serveur asyncio"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.async_server_main())
    
    async def async_server_main(self):
        """Serveur TCP asynchrone"""
        server = await asyncio.start_server(
            self.handle_client, self.TCP_HOST, self.TCP_PORT
        )
        
        async with server:
            await server.serve_forever()
    
    async def handle_client(self, reader, writer):
        """Gère les connexions clients"""
        addr = writer.get_extra_info('peername')
        self.stats['total_connections'] += 1
        
        try:
            while self.server_running:
                data = await reader.read(1024)
                if not data:
                    break
                
                message = json.loads(data.decode())
                await self.process_message(message, writer, addr)
                
        except Exception as e:
            self.log(f"Erreur client {addr}: {e}", "ERROR")
        finally:
            writer.close()
            await writer.wait_closed()
    
    async def process_message(self, message, writer, addr):
        """Traite les messages"""
        msg_type = message.get('type')
        
        if msg_type == 'sensor_data':
            bin_id = message['bin_id']
            fill_level = message['fill_level']
            location = message['location']
            
            self.bins_data[bin_id] = {
                'fill_level': fill_level,
                'location': location,
                'timestamp': datetime.now().isoformat(),
                'addr': addr
            }
            
            self.log(f"Données reçues: {bin_id} = {fill_level}%")
            
            # Alerte si > 80%
            if fill_level > 80:
                await self.send_udp_alert(bin_id, fill_level, location)
            
            response = {'status': 'ok', 'message': 'Données reçues'}
            writer.write(json.dumps(response).encode())
            await writer.drain()
            
        elif msg_type == 'request_route':
            self.stats['total_routes'] += 1
            route = self.calculate_route()
            
            response = {
                'type': 'route_response',
                'route': route,
                'timestamp': datetime.now().isoformat()
            }
            
            writer.write(json.dumps(response).encode())
            await writer.drain()
            
            self.log(f"Itinéraire envoyé: {len(route)} poubelles")
    
    async def send_udp_alert(self, bin_id, fill_level, location):
        """Envoie alerte UDP"""
        alert = {
            'type': 'alert',
            'bin_id': bin_id,
            'fill_level': fill_level,
            'location': location,
            'message': f'ALERTE: {bin_id} à {fill_level}%',
            'timestamp': datetime.now().isoformat()
        }
        
        self.udp_socket.sendto(
            json.dumps(alert).encode(),
            ('127.0.0.1', self.UDP_PORT)
        )
        
        self.stats['total_alerts'] += 1
        self.log_alert(f"🚨 {bin_id} critique: {fill_level}%")
    
    def calculate_route(self):
        """Calcule itinéraire optimisé"""
        bins_to_collect = []
        
        for bin_id, data in self.bins_data.items():
            if data['fill_level'] >= self.FILL_THRESHOLD:
                bins_to_collect.append({
                    'bin_id': bin_id,
                    'fill_level': data['fill_level'],
                    'location': data['location']
                })
        
        bins_to_collect.sort(key=lambda x: x['fill_level'], reverse=True)
        return bins_to_collect
    
    def update_ui(self):
        """Met à jour l'interface"""
        if not self.server_running:
            return
        
        # Mise à jour des stats
        total_bins = len(self.bins_data)
        critical = sum(1 for d in self.bins_data.values() if d['fill_level'] > 80)
        to_collect = sum(1 for d in self.bins_data.values() if d['fill_level'] >= 70)
        
        self.stat_labels["Poubelles Actives"].config(text=str(total_bins))
        self.stat_labels["Alertes Critiques"].config(text=str(critical))
        self.stat_labels["À Collecter"].config(text=str(to_collect))
        self.stat_labels["Itinéraires Calculés"].config(text=str(self.stats['total_routes']))
        
        # Mise à jour du Treeview
        self.bins_tree.delete(*self.bins_tree.get_children())
        
        for bin_id, data in self.bins_data.items():
            fill_level = data['fill_level']
            loc = data['location']
            timestamp = datetime.fromisoformat(data['timestamp']).strftime('%H:%M:%S')
            
            # Color coding
            if fill_level > 80:
                tag = 'critical'
            elif fill_level > 70:
                tag = 'warning'
            else:
                tag = 'normal'
            
            self.bins_tree.insert('', 'end', values=(
                bin_id,
                f"{fill_level:.1f}%",
                f"({loc['lat']:.4f}, {loc['lon']:.4f})",
                timestamp
            ), tags=(tag,))
        
        # Tags colors
        self.bins_tree.tag_configure('critical', foreground='#ff5555')
        self.bins_tree.tag_configure('warning', foreground='#ffaa00')
        self.bins_tree.tag_configure('normal', foreground='#00ff88')
        
        # Relancer l'update
        self.root.after(1000, self.update_ui)
    
    def log(self, message, level="INFO"):
        """Ajoute un message au journal"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = f"[{timestamp}] {level}: {message}\n"
        
        self.logs_text.insert('end', log_entry)
        self.logs_text.see('end')
        
        # Limiter à 100 lignes
        lines = int(self.logs_text.index('end-1c').split('.')[0])
        if lines > 100:
            self.logs_text.delete('1.0', '2.0')
    
    def log_alert(self, message):
        """Ajoute une alerte"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        alert_entry = f"[{timestamp}] {message}\n"
        
        self.alerts_text.insert('end', alert_entry)
        self.alerts_text.see('end')


def main():
    root = tk.Tk()
    app = SmartWasteServerGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()