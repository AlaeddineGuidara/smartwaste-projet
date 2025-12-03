"""
SmartWaste - Launcher Graphique COMPLET
Lance tous les composants avec support multi-instances
"""

import tkinter as tk
from tkinter import messagebox, ttk
import subprocess
import sys
import os
from datetime import datetime


class SmartWasteLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("SmartWaste - Launcher")
        self.root.geometry("800x700")
        self.root.configure(bg='#1e1e2e')
        self.root.resizable(False, False)
        
        # Processus en cours (listes pour multi-instances)
        self.server_process = None
        self.sensor_processes = []
        self.agent_processes = []
        
        # Compteurs
        self.sensor_count = 0
        self.agent_count = 0
        
        self.create_ui()
        
    def create_ui(self):
        """Crée l'interface du launcher"""
        
        # ============ HEADER ============
        header_frame = tk.Frame(self.root, bg='#2d2d44', height=100)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Titre
        title_label = tk.Label(
            header_frame,
            text="🗑️ SMARTWASTE",
            font=('Arial', 28, 'bold'),
            bg='#2d2d44',
            fg='#00ff88'
        )
        title_label.pack(pady=(15, 0))
        
        subtitle_label = tk.Label(
            header_frame,
            text="Système de Gestion Intelligente des Déchets Urbains",
            font=('Arial', 10),
            bg='#2d2d44',
            fg='#aaaaaa'
        )
        subtitle_label.pack(pady=(5, 10))
        
        # ============ MAIN CONTAINER ============
        main_frame = tk.Frame(self.root, bg='#1e1e2e')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        info_label = tk.Label(
            main_frame,
            text="Lancez les composants du système :",
            font=('Arial', 11, 'bold'),
            bg='#1e1e2e',
            fg='#ffffff'
        )
        info_label.pack(pady=(0, 15))
        
        # ============ COMPOSANTS ============
        
        # 1. SERVEUR
        self.create_server_card(main_frame)
        
        # 2. CAPTEURS
        self.create_sensors_card(main_frame)
        
        # 3. AGENTS
        self.create_agents_card(main_frame)
        
        # ============ LOGS ============
        logs_frame = tk.LabelFrame(
            main_frame,
            text="📋 Journal des Actions",
            font=('Arial', 10, 'bold'),
            bg='#2d2d44',
            fg='#ffffff',
            relief='flat',
            padx=10,
            pady=5
        )
        logs_frame.pack(fill='both', expand=True, pady=(10, 0))
        
        # Scrollbar pour les logs
        log_scroll = tk.Scrollbar(logs_frame)
        log_scroll.pack(side='right', fill='y')
        
        self.log_text = tk.Text(
            logs_frame,
            bg='#1e1e2e',
            fg='#00ff88',
            font=('Consolas', 9),
            height=8,
            relief='flat',
            wrap='word',
            yscrollcommand=log_scroll.set
        )
        self.log_text.pack(fill='both', expand=True)
        log_scroll.config(command=self.log_text.yview)
        
        # ============ FOOTER ============
        footer_frame = tk.Frame(self.root, bg='#2d2d44', height=50)
        footer_frame.pack(fill='x')
        footer_frame.pack_propagate(False)
        
        footer_text = tk.Label(
            footer_frame,
            text="💡 Démarrez d'abord le Serveur, puis ajoutez des Capteurs et des Agents",
            font=('Arial', 9, 'italic'),
            bg='#2d2d44',
            fg='#aaaaaa'
        )
        footer_text.pack(pady=15)
        
        # Log de bienvenue
        self.log("🚀 Launcher SmartWaste prêt")
        self.log("📌 Conseil: Lancez le serveur en premier")
        
    def create_server_card(self, parent):
        """Carte pour le serveur central"""
        card = tk.Frame(parent, bg='#2d2d44', relief='flat')
        card.pack(fill='x', pady=8)
        
        # Contenu
        content_frame = tk.Frame(card, bg='#2d2d44')
        content_frame.pack(side='left', fill='both', expand=True, padx=15, pady=12)
        
        # En-tête avec icône et titre
        header_frame = tk.Frame(content_frame, bg='#2d2d44')
        header_frame.pack(fill='x')
        
        title_label = tk.Label(
            header_frame,
            text="📡 Serveur Central",
            font=('Arial', 13, 'bold'),
            bg='#2d2d44',
            fg='#00ff88',
            anchor='w'
        )
        title_label.pack(side='left')
        
        # Badge de statut
        self.server_badge = tk.Label(
            header_frame,
            text="ARRÊTÉ",
            font=('Arial', 8, 'bold'),
            bg='#ff5555',
            fg='#ffffff',
            padx=8,
            pady=2
        )
        self.server_badge.pack(side='left', padx=10)
        
        # Description
        desc_label = tk.Label(
            content_frame,
            text="Hub de gestion principal • TCP:5000 + UDP:5001",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#aaaaaa',
            anchor='w'
        )
        desc_label.pack(anchor='w', pady=(3, 0))
        
        # Bouton
        button_frame = tk.Frame(card, bg='#2d2d44')
        button_frame.pack(side='right', padx=15, pady=12)
        
        self.server_button = tk.Button(
            button_frame,
            text="▶ Lancer",
            font=('Arial', 10, 'bold'),
            bg='#00ff88',
            fg='#1e1e2e',
            command=self.toggle_server,
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            width=12
        )
        self.server_button.pack()
        
    def create_sensors_card(self, parent):
        """Carte pour les capteurs IoT"""
        card = tk.Frame(parent, bg='#2d2d44', relief='flat')
        card.pack(fill='x', pady=8)
        
        # Contenu
        content_frame = tk.Frame(card, bg='#2d2d44')
        content_frame.pack(side='left', fill='both', expand=True, padx=15, pady=12)
        
        # En-tête
        header_frame = tk.Frame(content_frame, bg='#2d2d44')
        header_frame.pack(fill='x')
        
        title_label = tk.Label(
            header_frame,
            text="🗑️ Capteurs IoT",
            font=('Arial', 13, 'bold'),
            bg='#2d2d44',
            fg='#5555ff',
            anchor='w'
        )
        title_label.pack(side='left')
        
        # Compteur
        self.sensor_counter = tk.Label(
            header_frame,
            text="0 ACTIF",
            font=('Arial', 8, 'bold'),
            bg='#555555',
            fg='#ffffff',
            padx=8,
            pady=2
        )
        self.sensor_counter.pack(side='left', padx=10)
        
        # Description
        desc_label = tk.Label(
            content_frame,
            text="Simulateurs de poubelles intelligentes • Multi-instances",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#aaaaaa',
            anchor='w'
        )
        desc_label.pack(anchor='w', pady=(3, 0))
        
        # Boutons
        button_frame = tk.Frame(card, bg='#2d2d44')
        button_frame.pack(side='right', padx=15, pady=12)
        
        # Bouton Ajouter
        add_button = tk.Button(
            button_frame,
            text="➕ Ajouter",
            font=('Arial', 10, 'bold'),
            bg='#5555ff',
            fg='#ffffff',
            command=self.add_sensor,
            relief='flat',
            padx=15,
            pady=8,
            cursor='hand2',
            width=12
        )
        add_button.grid(row=0, column=0, padx=2)
        
        # Bouton Retirer
        remove_button = tk.Button(
            button_frame,
            text="➖ Retirer",
            font=('Arial', 10, 'bold'),
            bg='#ff5555',
            fg='#ffffff',
            command=self.remove_sensor,
            relief='flat',
            padx=15,
            pady=8,
            cursor='hand2',
            width=12
        )
        remove_button.grid(row=0, column=1, padx=2)
        
    def create_agents_card(self, parent):
        """Carte pour les agents municipaux"""
        card = tk.Frame(parent, bg='#2d2d44', relief='flat')
        card.pack(fill='x', pady=8)
        
        # Contenu
        content_frame = tk.Frame(card, bg='#2d2d44')
        content_frame.pack(side='left', fill='both', expand=True, padx=15, pady=12)
        
        # En-tête
        header_frame = tk.Frame(content_frame, bg='#2d2d44')
        header_frame.pack(fill='x')
        
        title_label = tk.Label(
            header_frame,
            text="👷 Agents Municipaux",
            font=('Arial', 13, 'bold'),
            bg='#2d2d44',
            fg='#ffaa00',
            anchor='w'
        )
        title_label.pack(side='left')
        
        # Compteur
        self.agent_counter = tk.Label(
            header_frame,
            text="0 ACTIF",
            font=('Arial', 8, 'bold'),
            bg='#555555',
            fg='#ffffff',
            padx=8,
            pady=2
        )
        self.agent_counter.pack(side='left', padx=10)
        
        # Description
        desc_label = tk.Label(
            content_frame,
            text="Applications pour agents de collecte • Multi-instances",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#aaaaaa',
            anchor='w'
        )
        desc_label.pack(anchor='w', pady=(3, 0))
        
        # Boutons
        button_frame = tk.Frame(card, bg='#2d2d44')
        button_frame.pack(side='right', padx=15, pady=12)
        
        # Bouton Ajouter
        add_button = tk.Button(
            button_frame,
            text="➕ Ajouter",
            font=('Arial', 10, 'bold'),
            bg='#ffaa00',
            fg='#1e1e2e',
            command=self.add_agent,
            relief='flat',
            padx=15,
            pady=8,
            cursor='hand2',
            width=12
        )
        add_button.grid(row=0, column=0, padx=2)
        
        # Bouton Retirer
        remove_button = tk.Button(
            button_frame,
            text="➖ Retirer",
            font=('Arial', 10, 'bold'),
            bg='#ff5555',
            fg='#ffffff',
            command=self.remove_agent,
            relief='flat',
            padx=15,
            pady=8,
            cursor='hand2',
            width=12
        )
        remove_button.grid(row=0, column=1, padx=2)
    
    # ============ SERVEUR ============
    
    def toggle_server(self):
        """Lance/arrête le serveur"""
        if not self.server_process:
            self.launch_server()
        else:
            self.stop_server()
    
    def launch_server(self):
        """Lance le serveur central"""
        if not os.path.exists('server_gui.py'):
            messagebox.showerror(
                "Erreur",
                "Fichier server_gui.py introuvable!\n\n"
                "Assurez-vous que tous les fichiers sont dans le même dossier."
            )
            return
        
        try:
            process = subprocess.Popen(
                [sys.executable, 'server_gui.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.server_process = process
            self.server_button.config(text="⏸ Arrêter", bg='#ff5555')
            self.server_badge.config(text="EN COURS", bg='#00ff88')
            
            self.log("✓ Serveur central lancé")
            self.log("  → Ouvrez la fenêtre et cliquez [▶ DÉMARRER SERVEUR]")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de lancer le serveur:\n{e}")
            self.log(f"✗ Erreur serveur: {e}")
    
    def stop_server(self):
        """Arrête le serveur"""
        if self.server_process:
            self.server_process.terminate()
            self.server_process = None
            self.server_button.config(text="▶ Lancer", bg='#00ff88')
            self.server_badge.config(text="ARRÊTÉ", bg='#ff5555')
            self.log("⏹ Serveur arrêté")
    
    # ============ CAPTEURS ============
    
    def add_sensor(self):
        """Ajoute un nouveau capteur"""
        # Vérifier que le fichier existe
        if not os.path.exists('sensor_gui_FIXED.py'):
            # Essayer avec l'ancien nom
            if not os.path.exists('sensor_gui.py'):
                messagebox.showerror(
                    "Erreur",
                    "Fichier sensor_gui_FIXED.py introuvable!\n\n"
                    "Utilisez la version corrigée du capteur."
                )
                return
            else:
                script = 'sensor_gui.py'
        else:
            script = 'sensor_gui_FIXED.py'
        
        # Avertir si le serveur n'est pas lancé
        if not self.server_process:
            response = messagebox.askyesno(
                "Attention",
                "Le serveur n'est pas lancé!\n\n"
                "Les capteurs ne pourront pas se connecter.\n"
                "Lancer quand même?"
            )
            if not response:
                return
        
        try:
            process = subprocess.Popen(
                [sys.executable, script],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.sensor_processes.append(process)
            self.sensor_count += 1
            
            self.update_sensor_counter()
            self.log(f"✓ Capteur #{self.sensor_count} ajouté")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de lancer un capteur:\n{e}")
            self.log(f"✗ Erreur capteur: {e}")
    
    def remove_sensor(self):
        """Retire le dernier capteur"""
        if not self.sensor_processes:
            messagebox.showwarning("Attention", "Aucun capteur actif à retirer")
            return
        
        # Retirer le dernier
        process = self.sensor_processes.pop()
        process.terminate()
        
        self.update_sensor_counter()
        self.log(f"⏹ Capteur retiré ({len(self.sensor_processes)} restant(s))")
    
    def update_sensor_counter(self):
        """Met à jour le compteur de capteurs"""
        count = len(self.sensor_processes)
        
        if count == 0:
            text = "0 ACTIF"
            bg = '#555555'
        elif count == 1:
            text = "1 ACTIF"
            bg = '#00ff88'
        else:
            text = f"{count} ACTIFS"
            bg = '#00ff88'
        
        self.sensor_counter.config(text=text, bg=bg)
    
    # ============ AGENTS ============
    
    def add_agent(self):
        """Ajoute un nouvel agent"""
        if not os.path.exists('agent_gui.py'):
            messagebox.showerror(
                "Erreur",
                "Fichier agent_gui.py introuvable!\n\n"
                "Assurez-vous que tous les fichiers sont dans le même dossier."
            )
            return
        
        # Avertir si le serveur n'est pas lancé
        if not self.server_process:
            response = messagebox.askyesno(
                "Attention",
                "Le serveur n'est pas lancé!\n\n"
                "Les agents ne pourront pas se connecter.\n"
                "Lancer quand même?"
            )
            if not response:
                return
        
        try:
            process = subprocess.Popen(
                [sys.executable, 'agent_gui.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.agent_processes.append(process)
            self.agent_count += 1
            
            self.update_agent_counter()
            self.log(f"✓ Agent #{self.agent_count} ajouté")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de lancer un agent:\n{e}")
            self.log(f"✗ Erreur agent: {e}")
    
    def remove_agent(self):
        """Retire le dernier agent"""
        if not self.agent_processes:
            messagebox.showwarning("Attention", "Aucun agent actif à retirer")
            return
        
        # Retirer le dernier
        process = self.agent_processes.pop()
        process.terminate()
        
        self.update_agent_counter()
        self.log(f"⏹ Agent retiré ({len(self.agent_processes)} restant(s))")
    
    def update_agent_counter(self):
        """Met à jour le compteur d'agents"""
        count = len(self.agent_processes)
        
        if count == 0:
            text = "0 ACTIF"
            bg = '#555555'
        elif count == 1:
            text = "1 ACTIF"
            bg = '#00ff88'
        else:
            text = f"{count} ACTIFS"
            bg = '#00ff88'
        
        self.agent_counter.config(text=text, bg=bg)
    
    # ============ LOGS ============
    
    def log(self, message):
        """Ajoute un message au journal"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert('end', log_entry)
        self.log_text.see('end')
        
        # Limiter à 100 lignes
        lines = int(self.log_text.index('end-1c').split('.')[0])
        if lines > 100:
            self.log_text.delete('1.0', '2.0')
    
    # ============ FERMETURE ============
    
    def on_closing(self):
        """Appelé à la fermeture de la fenêtre"""
        total = len(self.sensor_processes) + len(self.agent_processes)
        if self.server_process:
            total += 1
        
        if total > 0:
            response = messagebox.askyesno(
                "Confirmation",
                f"Arrêter tous les composants actifs?\n\n"
                f"• Serveur: {'Oui' if self.server_process else 'Non'}\n"
                f"• Capteurs: {len(self.sensor_processes)}\n"
                f"• Agents: {len(self.agent_processes)}"
            )
            
            if response:
                # Arrêter tous les processus
                if self.server_process:
                    self.server_process.terminate()
                
                for process in self.sensor_processes:
                    process.terminate()
                
                for process in self.agent_processes:
                    process.terminate()
                
                self.log("🛑 Tous les composants arrêtés")
                self.root.destroy()
        else:
            self.root.destroy()


def main():
    root = tk.Tk()
    app = SmartWasteLauncher(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == '__main__':
    main()