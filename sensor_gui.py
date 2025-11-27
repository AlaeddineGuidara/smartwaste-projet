"""
SmartWaste - Interface Capteur IoT avec Tkinter
Simulateur de poubelle intelligente
"""

import tkinter as tk
from tkinter import ttk, messagebox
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
        self.root.geometry("600x700")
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
        header_frame = tk.Frame(self.root, bg='#2d2d44', height=80)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🗑️ Capteur IoT",
            font=('Arial', 20, 'bold'),
            bg='#2d2d44',
            fg='#00ff88'
        )
        title_label.pack(pady=20)
        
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
        info_frame.pack(fill='x', padx=20, pady=20)
        
        # ID
        id_frame = tk.Frame(info_frame, bg='#2d2d44')
        id_frame.pack(fill='x', pady=5)
        
        tk.Label(id_frame, text="ID Poubelle:", font=('Arial', 10), 
                bg='#2d2d44', fg='#aaaaaa').pack(side='left')
        
        self.id_entry = tk.Entry(id_frame, font=('Arial', 10, 'bold'), 
                                bg='#1e1e2e', fg='#00ff88', relief='flat',
                                insertbackground='white')
        self.id_entry.insert(0, self.bin_id)
        self.id_entry.pack(side='right', fill='x', expand=True, padx=(10, 0))
        
        # Location
        loc_frame = tk.Frame(info_frame, bg='#2d2d44')
        loc_frame.pack(fill='x', pady=5)
        
        tk.Label(loc_frame, text="Localisation:", font=('Arial', 10),
                bg='#2d2d44', fg='#aaaaaa').pack(side='left')
        
        self.loc_label = tk.Label(
            loc_frame,
            text=f"{self.location['lat']}, {self.location['lon']}",
            font=('Arial', 10),
            bg='#2d2d44',
            fg='#ffffff'
        )
        self.loc_label.pack(side='right')
        
        # Connection status
        status_frame = tk.Frame(info_frame, bg='#2d2d44')
        status_frame.pack(fill='x', pady=5)
        
        tk.Label(status_frame, text="État:", font=('Arial', 10),
                bg='#2d2d44', fg='#aaaaaa').pack(side='left')
        
        self.status_indicator = tk.Label(
            status_frame,
            text="● DÉCONNECTÉ",
            font=('Arial', 10, 'bold'),
            bg='#2d2d44',
            fg='#ff5555'
        )
        self.status_indicator.pack(side='right')
        
        # ============ FILL LEVEL GAUGE ============
        gauge_frame = tk.LabelFrame(
            self.root,
            text="📊 Niveau de Remplissage",
            font=('Arial', 11, 'bold'),
            bg='#2d2d44',
            fg='#ffffff',
            relief='flat',
            padx=15,
            pady=15
        )
        gauge_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Canvas pour la jauge
        self.gauge_canvas = tk.Canvas(
            gauge_frame,
            bg='#1e1e2e',
            height=200,
            relief='flat',
            highlightthickness=0
        )
        self.gauge_canvas.pack(fill='both', expand=True, pady=10)
        
        # Niveau en gros
        self.level_label = tk.Label(
            gauge_frame,
            text=f"{self.fill_level:.1f}%",
            font=('Arial', 36, 'bold'),
            bg='#2d2d44',
            fg='#00ff88'
        )
        self.level_label.pack(pady=10)
        
        # Slider pour ajuster manuellement
        slider_frame = tk.Frame(gauge_frame, bg='#2d2d44')
        slider_frame.pack(fill='x', pady=10)
        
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
            font=('Arial', 12, 'bold'),
            bg='#00ff88',
            fg='#1e1e2e',
            command=self.toggle_simulation,
            relief='flat',
            padx=20,
            pady=12,
            cursor='hand2'
        )
        self.control_button.pack(fill='x', pady=5)
        
        # Bouton Vider
        empty_button = tk.Button(
            control_frame,
            text="🔄 VIDER LA POUBELLE",
            font=('Arial', 10),
            bg='#5555ff',
            fg='#ffffff',
            command=self.empty_bin,
            relief='flat',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        empty_button.pack(fill='x', pady=5)
        
        # Bouton Envoyer
        send_button = tk.Button(
            control_frame,
            text="📤 ENVOYER MAINTENANT",
            font=('Arial', 10),
            bg='#ffaa00',
            fg='#1e1e2e',
            command=self.force_send,
            relief='flat',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        send_button.pack(fill='x', pady=5)
        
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
        stats_frame.pack(fill='x', padx=20, pady=(0, 20))
        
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
        
        # Dessiner la jauge initiale
        self.draw_gauge()
        
    def draw_gauge(self):
        """Dessine la jauge de remplissage"""
        self.gauge_canvas.delete('all')
        width = self.gauge_canvas.winfo_width() or 500
        height = self.gauge_canvas.winfo_height() or 200
        
        # Conteneur de la poubelle
        bin_width = 150
        bin_height = 180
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
        fill_height = (self.fill_level / 100) * bin_height
        fill_y = y2 - fill_height
        
        # Couleur selon le niveau
        if self.fill_level < 50:
            color = '#00ff88'
        elif self.fill_level < 70:
            color = '#ffaa00'
        elif self.fill_level < 85:
            color = '#ff8800'
        else:
            color = '#ff5555'
        
        self.gauge_canvas.create_rectangle(
            x1, fill_y, x2, y2,
            fill=color,
            outline=''
        )
        
        # Lignes de graduations
        for i in range(0, 101, 20):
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
                font=('Arial', 8)
            )
    
    def on_slider_change(self, value):
        """Appelé quand le slider change"""
        self.fill_level = float(value)
        self.level_label.config(text=f"{self.fill_level:.1f}%")
        self.update_level_color()
        self.draw_gauge()
    
    def update_level_color(self):
        """Met à jour la couleur selon le niveau"""
        if self.fill_level < 50:
            color = '#00ff88'
        elif self.fill_level < 70:
            color = '#ffaa00'
        elif self.fill_level < 85:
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
        self.bin_id = self.id_entry.get()
        
        if not self.bin_id:
            messagebox.showerror("Erreur", "Veuillez entrer un ID de poubelle")
            return
        
        self.running = True
        self.control_button.config(text="⏸ ARRÊTER SIMULATION", bg='#ff5555')
        
        # Désactiver l'édition de l'ID
        self.id_entry.config(state='disabled')
        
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
    
    def simulation_loop(self):
        """Boucle de simulation du remplissage"""
        while self.running:
            # Augmentation aléatoire
            increase = random.uniform(0.5, 2.0)
            self.fill_level = min(100, self.fill_level + increase)
            
            # Chance de vidage
            if random.random() < 0.01:  # 1% de chance
                self.fill_level = random.randint(0, 10)
            
            # Mettre à jour l'UI
            self.root.after(0, self.update_ui)
            
            time.sleep(5)
    
    def send_data_loop(self):
        """Boucle d'envoi des données"""
        while self.running:
            self.send_data()
            time.sleep(10)
    
    def send_data(self):
        """Envoie les données au serveur"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((self.SERVER_HOST, self.SERVER_PORT))
            
            message = {
                'type': 'sensor_data',
                'bin_id': self.bin_id,
                'fill_level': round(self.fill_level, 2),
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
                
        except Exception as e:
            self.connected = False
            self.stats['errors'] += 1
            
            self.root.after(0, lambda: self.status_indicator.config(
                text="● ERREUR", fg='#ff5555'
            ))
    
    def force_send(self):
        """Envoie immédiat des données"""
        if not self.running:
            messagebox.showwarning("Attention", "Démarrez d'abord la simulation")
            return
        
        threading.Thread(target=self.send_data, daemon=True).start()
    
    def empty_bin(self):
        """Vide la poubelle"""
        self.fill_level = random.randint(0, 5)
        self.level_slider.set(self.fill_level)
        self.update_ui()
        
        if self.running:
            threading.Thread(target=self.send_data, daemon=True).start()
    
    def update_ui(self):
        """Met à jour l'interface"""
        self.level_label.config(text=f"{self.fill_level:.1f}%")
        self.level_slider.set(self.fill_level)
        self.update_level_color()
        self.draw_gauge()
        
        # Stats
        self.sent_label.config(text=str(self.stats['messages_sent']))
        self.error_label.config(text=str(self.stats['errors']))
        self.last_sent_label.config(text=self.stats['last_sent'] or 'Jamais')


def main():
    root = tk.Tk()
    app = SmartBinSensorGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()