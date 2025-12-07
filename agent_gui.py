"""
SmartWaste - Interface Agent Municipal avec Tkinter
Application pour les agents de collecte
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import socket
import json
import threading
from datetime import datetime
import time


class MunicipalAgentGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SmartWaste - Agent Municipal")
        self.root.geometry("900x750")
        self.root.configure(bg='#1e1e2e')
        
        # Configuration
        self.SERVER_HOST = '127.0.0.1'
        self.SERVER_PORT = 5000
        self.UDP_PORT = 5001
        
        # État
        self.agent_id = "AGENT_001"
        self.running = False
        self.current_route = []
        self.alerts = []
        self.route_index = 0
        
        self.create_ui()
        
    def create_ui(self):
        """Crée l'interface utilisateur"""
        
        # ============ HEADER ============
        header_frame = tk.Frame(self.root, bg='#2d2d44', height=80)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="👷 Agent Municipal",
            font=('Arial', 20, 'bold'),
            bg='#2d2d44',
            fg='#00ff88'
        )
        title_label.pack(side='left', padx=20, pady=20)
        
        # ID Agent
        id_frame = tk.Frame(header_frame, bg='#2d2d44')
        id_frame.pack(side='left', padx=20)
        
        tk.Label(id_frame, text="ID Agent:", font=('Arial', 10),
                bg='#2d2d44', fg='#aaaaaa').pack(side='left')
        
        self.agent_entry = tk.Entry(
            id_frame,
            font=('Arial', 10, 'bold'),
            bg='#1e1e2e',
            fg='#00ff88',
            relief='flat',
            insertbackground='white',
            width=15
        )
        self.agent_entry.insert(0, self.agent_id)
        self.agent_entry.pack(side='left', padx=10)
        
        # Bouton connexion
        self.connect_button = tk.Button(
            header_frame,
            text="🔌 CONNECTER",
            font=('Arial', 11, 'bold'),
            bg='#00ff88',
            fg='#1e1e2e',
            command=self.toggle_connection,
            relief='flat',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        self.connect_button.pack(side='right', padx=20, pady=20)
        
        # Status
        self.status_label = tk.Label(
            header_frame,
            text="● DÉCONNECTÉ",
            font=('Arial', 10),
            bg='#2d2d44',
            fg='#ff5555'
        )
        self.status_label.pack(side='right', padx=10)
        
        # ============ MAIN CONTAINER ============
        main_container = tk.Frame(self.root, bg='#1e1e2e')
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # ============ LEFT PANEL - ROUTE ============
        left_panel = tk.Frame(main_container, bg='#1e1e2e')
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        # Actions rapides
        actions_frame = tk.Frame(left_panel, bg='#1e1e2e')
        actions_frame.pack(fill='x', pady=(0, 10))
        
        request_route_btn = tk.Button(
            actions_frame,
            text="📍 DEMANDER ITINÉRAIRE",
            font=('Arial', 11, 'bold'),
            bg='#5555ff',
            fg='#ffffff',
            command=self.request_route,
            relief='flat',
            padx=15,
            pady=12,
            cursor='hand2'
        )
        request_route_btn.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        status_btn = tk.Button(
            actions_frame,
            text="📊 STATUT SYSTÈME",
            font=('Arial', 11, 'bold'),
            bg='#ffaa00',
            fg='#1e1e2e',
            command=self.request_system_status,
            relief='flat',
            padx=15,
            pady=12,
            cursor='hand2'
        )
        status_btn.pack(side='left', fill='x', expand=True, padx=(5, 0))
        
        # Itinéraire actuel
        route_frame = tk.LabelFrame(
            left_panel,
            text="🚚 Itinéraire de Collecte",
            font=('Arial', 11, 'bold'),
            bg='#2d2d44',
            fg='#ffffff',
            relief='flat',
            padx=15,
            pady=10
        )
        route_frame.pack(fill='both', expand=True)
        
        # Info itinéraire
        info_frame = tk.Frame(route_frame, bg='#2d2d44')
        info_frame.pack(fill='x', pady=(0, 10))
        
        self.route_info_label = tk.Label(
            info_frame,
            text="Aucun itinéraire chargé",
            font=('Arial', 10),
            bg='#2d2d44',
            fg='#aaaaaa'
        )
        self.route_info_label.pack()
        
        # Treeview pour l'itinéraire
        columns = ('N°', 'ID', 'Niveau', 'Position')
        self.route_tree = ttk.Treeview(route_frame, columns=columns, show='headings', height=12)
        
        # Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Treeview',
                       background='#2d2d44',
                       foreground='white',
                       fieldbackground='#2d2d44',
                       rowheight=30)
        style.configure('Treeview.Heading',
                       background='#1e1e2e',
                       foreground='white',
                       relief='flat')
        style.map('Treeview', background=[('selected', '#5555ff')])
        
        # Headers
        self.route_tree.heading('N°', text='#')
        self.route_tree.heading('ID', text='Poubelle')
        self.route_tree.heading('Niveau', text='Remplissage')
        self.route_tree.heading('Position', text='Coordonnées')
        
        # Columns width
        self.route_tree.column('N°', width=40)
        self.route_tree.column('ID', width=100)
        self.route_tree.column('Niveau', width=90)
        self.route_tree.column('Position', width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(route_frame, orient='vertical', command=self.route_tree.yview)
        self.route_tree.configure(yscrollcommand=scrollbar.set)
        
        self.route_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Boutons navigation
        nav_frame = tk.Frame(route_frame, bg='#2d2d44')
        nav_frame.pack(fill='x', pady=(10, 0))
        
        prev_btn = tk.Button(
            nav_frame,
            text="◀ Précédent",
            font=('Arial', 9),
            bg='#1e1e2e',
            fg='#ffffff',
            command=self.prev_stop,
            relief='flat',
            padx=15,
            pady=8
        )
        prev_btn.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        complete_btn = tk.Button(
            nav_frame,
            text="✓ Collecter",
            font=('Arial', 9, 'bold'),
            bg='#00ff88',
            fg='#1e1e2e',
            command=self.mark_collected,
            relief='flat',
            padx=15,
            pady=8
        )
        complete_btn.pack(side='left', fill='x', expand=True, padx=5)
        
        next_btn = tk.Button(
            nav_frame,
            text="Suivant ▶",
            font=('Arial', 9),
            bg='#1e1e2e',
            fg='#ffffff',
            command=self.next_stop,
            relief='flat',
            padx=15,
            pady=8
        )
        next_btn.pack(side='left', fill='x', expand=True, padx=(5, 0))
        
        # ============ RIGHT PANEL - ALERTS & LOGS ============
        right_panel = tk.Frame(main_container, bg='#1e1e2e', width=350)
        right_panel.pack(side='right', fill='both', padx=(5, 0))
        right_panel.pack_propagate(False)
        
        # Alertes
        alerts_frame = tk.LabelFrame(
            right_panel,
            text="🚨 Alertes en Temps Réel",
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
            height=15,
            relief='flat',
            wrap='word'
        )
        self.alerts_text.pack(fill='both', expand=True)
        
        # Logs
        logs_frame = tk.LabelFrame(
            right_panel,
            text="📋 Journal d'Activité",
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
        
    def toggle_connection(self):
        """Connecte/déconnecte l'agent"""
        if not self.running:
            self.connect()
        else:
            self.disconnect()
    
    def connect(self):
        """Connecte l'agent au serveur"""
        self.agent_id = self.agent_entry.get()
        
        if not self.agent_id:
            messagebox.showerror("Erreur", "Veuillez entrer un ID d'agent")
            return
        
        self.running = True
        self.connect_button.config(text="🔌 DÉCONNECTER", bg='#ff5555')
        self.status_label.config(text="● CONNECTÉ", fg='#00ff88')
        self.agent_entry.config(state='disabled')
        
        self.log("Connexion au serveur SmartWaste...")
        self.log(f"Agent {self.agent_id} connecté")
        
        # Démarrer thread UDP pour alertes
        threading.Thread(target=self.receive_udp_alerts, daemon=True).start()
        
    def disconnect(self):
        """Déconnecte l'agent"""
        self.running = False
        self.connect_button.config(text="🔌 CONNECTER", bg='#00ff88')
        self.status_label.config(text="● DÉCONNECTÉ", fg='#ff5555')
        self.agent_entry.config(state='normal')
        
        self.log("Déconnexion du serveur")
    
    def receive_udp_alerts(self):
        """Écoute les alertes UDP"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.bind(('127.0.0.1', self.UDP_PORT))
            sock.settimeout(1.0)
            
            self.log(f"Écoute alertes UDP sur port {self.UDP_PORT}")
            
            while self.running:
                try:
                    data, addr = sock.recvfrom(1024)
                    alert = json.loads(data.decode())
                    
                    if alert['type'] == 'alert':
                        self.alerts.append(alert)
                        self.display_alert(alert)
                        
                except socket.timeout:
                    continue
                except Exception as e:
                    pass
            
            sock.close()
            
        except Exception as e:
            self.log(f"Erreur UDP: {e}", "ERROR")
    
    def request_route(self):
        """Demande un itinéraire au serveur"""
        if not self.running:
            messagebox.showwarning("Attention", "Connectez-vous d'abord au serveur")
            return
        
        def _request():
            try:
                sock = socket.create_connection((self.SERVER_HOST, self.SERVER_PORT), timeout=5)
                
                request = {
                    'type': 'request_route',
                    'agent_id': self.agent_id,
                    'timestamp': datetime.now().isoformat()
                }
                
                sock.sendall(json.dumps(request).encode())
                response = sock.recv(4096)
                sock.close()
                
                if response:
                    data = json.loads(response.decode())
                    if data['type'] == 'route_response':
                        self.current_route = data['route']
                        self.route_index = 0
                        self.root.after(0, self.display_route)
                        
            except Exception as e:
                self.log(f"Erreur demande itinéraire: {e}", "ERROR")
        
        threading.Thread(target=_request, daemon=True).start()
        self.log("Demande d'itinéraire envoyée...")
    
    def request_system_status(self):
        """Demande le statut du système"""
        if not self.running:
            messagebox.showwarning("Attention", "Connectez-vous d'abord au serveur")
            return
        
        def _request():
            try:
                sock = socket.create_connection((self.SERVER_HOST, self.SERVER_PORT), timeout=5)
                
                request = {'type': 'get_status'}
                sock.sendall(json.dumps(request).encode())
                
                response = sock.recv(1024)
                sock.close()
                
                if response:
                    status = json.loads(response.decode())
                    
                    msg = f"""
╔══════════════════════════════════╗
║      STATUT DU SYSTÈME          ║
╠══════════════════════════════════╣
║ Total poubelles: {status.get('total_bins', 0):<15}║
║ Poubelles critiques: {status.get('critical_bins', 0):<11}║
║ À collecter: {status.get('bins_to_collect', 0):<19}║
╚══════════════════════════════════╝
"""
                    self.log(msg)
                    
            except Exception as e:
                self.log(f"Erreur statut: {e}", "ERROR")
        
        threading.Thread(target=_request, daemon=True).start()
    
    def display_route(self):
        """Affiche l'itinéraire"""
        self.route_tree.delete(*self.route_tree.get_children())
        
        if not self.current_route:
            self.route_info_label.config(text="Aucune poubelle à collecter")
            self.log("Aucune poubelle nécessitant une collecte")
            return
        
        self.route_info_label.config(
            text=f"Itinéraire: {len(self.current_route)} poubelles à collecter"
        )
        
        for i, bin_info in enumerate(self.current_route, 1):
            tag = 'current' if i == self.route_index + 1 else ''
            
            self.route_tree.insert('', 'end', values=(
                i,
                bin_info['bin_id'],
                f"{bin_info['fill_level']:.1f}%",
                f"({bin_info['location']['lat']:.4f}, {bin_info['location']['lon']:.4f})"
            ), tags=(tag,))
        
        self.route_tree.tag_configure('current', background='#5555ff')
        
        # Sélectionner l'arrêt actuel
        if self.current_route:
            items = self.route_tree.get_children()
            if self.route_index < len(items):
                self.route_tree.selection_set(items[self.route_index])
                self.route_tree.see(items[self.route_index])
        
        self.log(f"Itinéraire reçu: {len(self.current_route)} arrêts")
    
    def next_stop(self):
        """Passe à l'arrêt suivant"""
        if self.route_index < len(self.current_route) - 1:
            self.route_index += 1
            self.display_route()
    
    def prev_stop(self):
        """Retourne à l'arrêt précédent"""
        if self.route_index > 0:
            self.route_index -= 1
            self.display_route()
    
    def mark_collected(self):
        """Marque une poubelle comme collectée"""
        if not self.current_route:
            return
        
        if self.route_index < len(self.current_route):
            bin_id = self.current_route[self.route_index]['bin_id']
            self.log(f"✓ Poubelle {bin_id} collectée")
            
            # Passer au suivant automatiquement
            if self.route_index < len(self.current_route) - 1:
                self.next_stop()
            else:
                messagebox.showinfo("Terminé", "Itinéraire terminé!")
                self.log("Itinéraire de collecte terminé")
    
    def display_alert(self, alert):
        """Affiche une alerte"""
        timestamp = datetime.fromisoformat(alert['timestamp']).strftime('%H:%M:%S')
        alert_msg = f"[{timestamp}] 🚨 {alert['message']}\n"
        
        self.alerts_text.insert('end', alert_msg)
        self.alerts_text.see('end')
        
        self.log(f"Alerte reçue: {alert['bin_id']} à {alert['fill_level']}%")
    
    def log(self, message, level="INFO"):
        """Ajoute un message au journal"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = f"[{timestamp}] {level}: {message}\n"
        
        self.logs_text.insert('end', log_entry)
        self.logs_text.see('end')


def main():
    root = tk.Tk()
    app = MunicipalAgentGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()