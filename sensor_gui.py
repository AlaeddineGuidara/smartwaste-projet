"""
SmartWaste - Interface Capteur IoT avec Tkinter (VERSION CORRIGÉE)
Simulateur de poubelle intelligente
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import socket
import json
import random
import time
import threading
from datetime import datetime


class SmartBinSensorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SmartWaste - Capteur IoT")
        self.root.geometry("600x750")
        self.root.configure(bg='#1e1e2e')
        
        # Configuration
        self.SERVER_HOST = '127.0.0.1'
        self.SERVER_PORT = 5000
        
        # État du capteur
        self.bin_id = f"BIN_{random.randint(1, 999):03d}"
        self.location = {
            'lat': round(random.uniform(36.80, 36.82), 4),
            'lon': round(random.uniform(10.18, 10.20), 4)
        }
        self.fill_level = random.randint(10, 40)
        self.running = False
        self.connected = False
        
        # Thread-safe lock
        self.lock = threading.Lock()
        
        # Statistiques
        self.stats = {
            'messages_sent': 0,
            'errors': 0,
            'last_sent': None
        }
        
        self.create_ui()
        
    def create_ui(self):
        """Crée l'interface utilisateur"""
        
        # ============ HEADER ============
        header_frame = tk.Frame(self.root, bg='#2d2d44', height=70)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🗑️ Capteur IoT",
            font=('Arial', 20, 'bold'),
            bg='#2d2d44',
            fg='#00ff88'
        )
        title_label.pack(pady=15)
        
        # ============ INFO CARD ============
        info_frame = tk.LabelFrame(
            self.root,
            text="ℹ️ Informations du Capteur",
            font=('Arial', 11, 'bold'),
            bg='#2d2d44',
            fg='#ffffff',
            relief='flat',
            padx=15,
            pady=10
        )
        info_frame.pack(fill='x', padx=20, pady=(10, 5))
        
        # ID
        id_frame = tk.Frame(info_frame, bg='#2d2d44')
        id_frame.pack(fill='x', pady=5)
        
        tk.Label(id_frame, text="ID Poubelle:", font=('Arial', 10), 
                bg='#2d2d44', fg='#aaaaaa', width=15, anchor='w').pack(side='left')
        
        self.id_entry = tk.Entry(id_frame, font=('Arial', 10, 'bold'), 
                                bg='#1e1e2e', fg='#00ff88', relief='flat',
                                insertbackground='white')
        self.id_entry.insert(0, self.bin_id)
        self.id_entry.pack(side='left', fill='x', expand=True, padx=(10, 0))
        
        # Location
        loc_frame = tk.Frame(info_frame, bg='#2d2d44')
        loc_frame.pack(fill='x', pady=5)
        
        tk.Label(loc_frame, text="Localisation:", font=('Arial', 10),
                bg='#2d2d44', fg='#aaaaaa', width=15, anchor='w').pack(side='left')
        
        self.loc_label = tk.Label(
            loc_frame,
            text=f"{self.location['lat']}, {self.location['lon']}",
            font=('Arial', 10),
            bg='#2d2d44',
            fg='#ffffff',
            anchor='w'
        )
        self.loc_label.pack(side='left', fill='x', expand=True, padx=(10, 0))
        
        # Connection status
        status_frame = tk.Frame(info_frame, bg='#2d2d44')
        status_frame.pack(fill='x', pady=5)
        
        tk.Label(status_frame, text="État:", font=('Arial', 10),
                bg='#2d2d44', fg='#aaaaaa', width=15, anchor='w').pack(side='left')
        
        self.status_indicator = tk.Label(
            status_frame,
            text="● DÉCONNECTÉ",
            font=('Arial', 10, 'bold'),
            bg='#2d2d44',
            fg='#ff5555',
            anchor='w'
        )
        self.status_indicator.pack(side='left', fill='x', expand=True, padx=(10, 0))
        
        # ============ FILL LEVEL GAUGE ============
        gauge_frame = tk.LabelFrame(
            self.root,
            text="📊 Niveau de Remplissage",
            font=('Arial', 11, 'bold'),
            bg='#2d2d44',
            fg='#ffffff',
            relief='flat',
            padx=15,
            pady=10
        )
        gauge_frame.pack(fill='x', padx=20, pady=5)
        
        # Canvas pour la jauge
        self.gauge_canvas = tk.Canvas(
            gauge_frame,
            bg='#1e1e2e',
            height=150,
            relief='flat',
            highlightthickness=0
        )
        self.gauge_canvas.pack(fill='x', pady=5)
        
        # Niveau en gros
        self.level_label = tk.Label(
            gauge_frame,
            text=f"{self.fill_level:.1f}%",
            font=('Arial', 28, 'bold'),
            bg='#2d2d44',
            fg='#00ff88'
        )
        self.level_label.pack(pady=5)
        
        # Slider pour ajuster manuellement
        slider_frame = tk.Frame(gauge_frame, bg='#2d2d44')
        slider_frame.pack(fill='x', pady=5)
        
        tk.Label(slider_frame, text="Ajustement manuel:",
                font=('Arial', 9), bg='#2d2d44', fg='#aaaaaa').pack()
        
        self.level_slider = ttk.Scale(
            slider_frame,
            from_=0,
            to=100,
            orient='horizontal',
            command=self.on_slider_change
        )
        self.level_slider.set(self.fill_level)
        self.level_slider.pack(fill='x', padx=20, pady=5)
        
        # ============ CONTROLS ============
        control_frame = tk.Frame(self.root, bg='#1e1e2e')
        control_frame.pack(fill='x', padx=20, pady=10)
        
        # Bouton Start/Stop
        self.control_button = tk.Button(
            control_frame,
            text="▶ DÉMARRER SIMULATION",
            font=('Arial', 11, 'bold'),
            bg='#00ff88',
            fg='#1e1e2e',
            command=self.toggle_simulation,
            relief='flat',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        self.control_button.pack(fill='x', pady=3)
        
        # Boutons secondaires dans un frame
        buttons_frame = tk.Frame(control_frame, bg='#1e1e2e')
        buttons_frame.pack(fill='x', pady=3)
        
        # Bouton Vider
        empty_button = tk.Button(
            buttons_frame,
            text="🔄 VIDER",
            font=('Arial', 10),
            bg='#5555ff',
            fg='#ffffff',
            command=self.empty_bin,
            relief='flat',
            padx=15,
            pady=8,
            cursor='hand2'
        )
        empty_button.pack(side='left', fill='x', expand=True, padx=(0, 3))
        
        # Bouton Envoyer
        send_button = tk.Button(
            buttons_frame,
            text="📤 ENVOYER",
            font=('Arial', 10),
            bg='#ffaa00',
            fg='#1e1e2e',
            command=self.force_send,
            relief='flat',
            padx=15,
            pady=8,
            cursor='hand2'
        )
        send_button.pack(side='left', fill='x', expand=True, padx=(3, 0))
        
        # ============ STATS ============
        stats_frame = tk.LabelFrame(
            self.root,
            text="📈 Statistiques",
            font=('Arial', 10, 'bold'),
            bg='#2d2d44',
            fg='#ffffff',
            relief='flat',
            padx=15,
            pady=10
        )
        stats_frame.pack(fill='x', padx=20, pady=5)
        
        stats_grid = tk.Frame(stats_frame, bg='#2d2d44')
        stats_grid.pack()
        
        # Messages envoyés
        tk.Label(stats_grid, text="Messages envoyés:", font=('Arial', 9),
                bg='#2d2d44', fg='#aaaaaa').grid(row=0, column=0, sticky='w', padx=5, pady=2)
        self.sent_label = tk.Label(stats_grid, text="0", font=('Arial', 9, 'bold'),
                                   bg='#2d2d44', fg='#00ff88')
        self.sent_label.grid(row=0, column=1, sticky='e', padx=5, pady=2)
        
        # Erreurs
        tk.Label(stats_grid, text="Erreurs:", font=('Arial', 9),
                bg='#2d2d44', fg='#aaaaaa').grid(row=1, column=0, sticky='w', padx=5, pady=2)
        self.error_label = tk.Label(stats_grid, text="0", font=('Arial', 9, 'bold'),
                                    bg='#2d2d44', fg='#ff5555')
        self.error_label.grid(row=1, column=1, sticky='e', padx=5, pady=2)
        
        # Dernier envoi
        tk.Label(stats_grid, text="Dernier envoi:", font=('Arial', 9),
                bg='#2d2d44', fg='#aaaaaa').grid(row=2, column=0, sticky='w', padx=5, pady=2)
        self.last_sent_label = tk.Label(stats_grid, text="Jamais", font=('Arial', 9),
                                        bg='#2d2d44', fg='#ffffff')
        self.last_sent_label.grid(row=2, column=1, sticky='e', padx=5, pady=2)
        
        # ============ LOGS ============
        logs_frame = tk.LabelFrame(
            self.root,
            text="📋 Journal",
            font=('Arial', 10, 'bold'),
            bg='#2d2d44',
            fg='#ffffff',
            relief='flat',
            padx=10,
            pady=5
        )
        logs_frame.pack(fill='both', expand=True, padx=20, pady=(5, 10))
        
        self.logs_text = scrolledtext.ScrolledText(
            logs_frame,
            bg='#1e1e2e',
            fg='#00ff88',
            font=('Consolas', 8),
            height=6,
            relief='flat',
            wrap='word'
        )
        self.logs_text.pack(fill='both', expand=True)
        
        # Message de bienvenue
        self.log("Capteur prêt. Cliquez sur DÉMARRER SIMULATION.")
        
        # Dessiner la jauge initiale
        self.root.after(100, self.draw_gauge)
        
    def draw_gauge(self):
        """Dessine la jauge de remplissage"""
        self.gauge_canvas.delete('all')
        width = self.gauge_canvas.winfo_width()
        height = self.gauge_canvas.winfo_height()
        
        if width <= 1:
            width = 570
        if height <= 1:
            height = 150
        
        # Conteneur de la poubelle
        bin_width = 120
        bin_height = 130
        x1 = (width - bin_width) // 2
        y1 = 10
        x2 = x1 + bin_width
        y2 = y1 + bin_height
        
        # Fond (poubelle vide)
        self.gauge_canvas.create_rectangle(
            x1, y1, x2, y2,
            fill='#1e1e2e',
            outline='#555555',
            width=3
        )
        
        # Niveau de remplissage
        with self.lock:
            current_level = self.fill_level
        
        fill_height = (current_level / 100) * bin_height
        fill_y = y2 - fill_height
        
        # Couleur selon le niveau
        if current_level < 50:
            color = '#00ff88'
        elif current_level < 70:
            color = '#ffaa00'
        elif current_level < 85:
            color = '#ff8800'
        else:
            color = '#ff5555'
        
        self.gauge_canvas.create_rectangle(
            x1, fill_y, x2, y2,
            fill=color,
            outline=''
        )
        
        # Lignes de graduations
        for i in range(0, 101, 25):
            y = y2 - (i / 100) * bin_height
            self.gauge_canvas.create_line(
                x1 - 5, y, x1, y,
                fill='#555555',
                width=2
            )
            self.gauge_canvas.create_text(
                x1 - 15, y,
                text=f"{i}%",
                fill='#aaaaaa',
                font=('Arial', 8),
                anchor='e'
            )
    
    def on_slider_change(self, value):
        """Appelé quand le slider change"""
        with self.lock:
            self.fill_level = float(value)
        self.level_label.config(text=f"{self.fill_level:.1f}%")
        self.update_level_color()
        self.draw_gauge()
    
    def update_level_color(self):
        """Met à jour la couleur selon le niveau"""
        with self.lock:
            level = self.fill_level
        
        if level < 50:
            color = '#00ff88'
        elif level < 70:
            color = '#ffaa00'
        elif level < 85:
            color = '#ff8800'
        else:
            color = '#ff5555'
        
        self.level_label.config(fg=color)
    
    def toggle_simulation(self):
        """Démarre/arrête la simulation"""
        if not self.running:
            self.start_simulation()
        else:
            self.stop_simulation()
    
    def start_simulation(self):
        """Démarre la simulation"""
        self.bin_id = self.id_entry.get().strip()
        
        if not self.bin_id:
            messagebox.showerror("Erreur", "Veuillez entrer un ID de poubelle")
            return
        
        self.running = True
        self.control_button.config(text="⏸ ARRÊTER SIMULATION", bg='#ff5555')
        self.id_entry.config(state='disabled')
        
        self.log(f"Démarrage simulation pour {self.bin_id}")
        self.log(f"Connexion au serveur {self.SERVER_HOST}:{self.SERVER_PORT}")
        
        # Démarrer les threads
        threading.Thread(target=self.simulation_loop, daemon=True).start()
        threading.Thread(target=self.send_data_loop, daemon=True).start()
        
    def stop_simulation(self):
        """Arrête la simulation"""
        self.running = False
        self.connected = False
        self.control_button.config(text="▶ DÉMARRER SIMULATION", bg='#00ff88')
        self.status_indicator.config(text="● DÉCONNECTÉ", fg='#ff5555')
        self.id_entry.config(state='normal')
        self.log("Simulation arrêtée")
    
    def simulation_loop(self):
        """Boucle de simulation du remplissage"""
        while self.running:
            # Augmentation aléatoire
            increase = random.uniform(0.5, 2.0)
            
            with self.lock:
                self.fill_level = min(100, self.fill_level + increase)
                
                # Chance de vidage
                if random.random() < 0.01:  # 1% de chance
                    self.fill_level = random.randint(0, 10)
                    self.log("🔄 Poubelle vidée automatiquement")
            
            # Mettre à jour l'UI
            self.root.after(0, self.update_ui)
            
            time.sleep(5)
    
    def send_data_loop(self):
        """Boucle d'envoi des données"""
        # Premier envoi immédiat
        time.sleep(1)
        
        while self.running:
            self.send_data()
            time.sleep(10)
    
    def send_data(self):
        """Envoie les données au serveur"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((self.SERVER_HOST, self.SERVER_PORT))
            
            with self.lock:
                current_level = self.fill_level
            
            message = {
                'type': 'sensor_data',
                'bin_id': self.bin_id,
                'fill_level': round(current_level, 2),
                'location': self.location,
                'timestamp': datetime.now().isoformat()
            }
            
            sock.sendall(json.dumps(message).encode())
            response = sock.recv(1024)
            sock.close()
            
            if response:
                self.connected = True
                self.stats['messages_sent'] += 1
                self.stats['last_sent'] = datetime.now().strftime('%H:%M:%S')
                
                self.root.after(0, lambda: self.status_indicator.config(
                    text="● CONNECTÉ", fg='#00ff88'
                ))
                
                self.log(f"✓ Données envoyées: {current_level:.1f}%")
                
        except socket.timeout:
            self.connected = False
            self.stats['errors'] += 1
            self.log("✗ Timeout: serveur ne répond pas", "ERROR")
            
            self.root.after(0, lambda: self.status_indicator.config(
                text="● TIMEOUT", fg='#ff8800'
            ))
            
        except ConnectionRefusedError:
            self.connected = False
            self.stats['errors'] += 1
            self.log("✗ Connexion refusée: serveur non démarré?", "ERROR")
            
            self.root.after(0, lambda: self.status_indicator.config(
                text="● ERREUR", fg='#ff5555'
            ))
            
        except Exception as e:
            self.connected = False
            self.stats['errors'] += 1
            self.log(f"✗ Erreur: {e}", "ERROR")
            
            self.root.after(0, lambda: self.status_indicator.config(
                text="● ERREUR", fg='#ff5555'
            ))
    
    def force_send(self):
        """Envoie immédiat des données"""
        if not self.running:
            messagebox.showwarning("Attention", "Démarrez d'abord la simulation")
            return
        
        self.log("Envoi manuel déclenché...")
        threading.Thread(target=self.send_data, daemon=True).start()
    
    def empty_bin(self):
        """Vide la poubelle"""
        with self.lock:
            self.fill_level = random.randint(0, 5)
        
        self.level_slider.set(self.fill_level)
        self.update_ui()
        self.log(f"🔄 Poubelle vidée manuellement")
        
        if self.running:
            threading.Thread(target=self.send_data, daemon=True).start()
    
    def update_ui(self):
        """Met à jour l'interface"""
        with self.lock:
            level = self.fill_level
        
        self.level_label.config(text=f"{level:.1f}%")
        self.level_slider.set(level)
        self.update_level_color()
        self.draw_gauge()
        
        # Stats
        self.sent_label.config(text=str(self.stats['messages_sent']))
        self.error_label.config(text=str(self.stats['errors']))
        self.last_sent_label.config(text=self.stats['last_sent'] or 'Jamais')
    
    def log(self, message, level="INFO"):
        """Ajoute un message au journal"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = f"[{timestamp}] {message}\n"
        
        self.logs_text.insert('end', log_entry)
        self.logs_text.see('end')
        
        # Limiter à 50 lignes
        lines = int(self.logs_text.index('end-1c').split('.')[0])
        if lines > 50:
            self.logs_text.delete('1.0', '2.0')


def main():
    root = tk.Tk()
    app = SmartBinSensorGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()