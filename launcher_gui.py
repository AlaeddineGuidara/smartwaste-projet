"""
SmartWaste - Launcher Graphique
Lance tous les composants du système
"""

import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os


class SmartWasteLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("SmartWaste - Launcher")
        self.root.geometry("700x600")
        self.root.configure(bg='#1e1e2e')
        self.root.resizable(False, False)
        
        # Processus en cours
        self.processes = {}
        
        self.create_ui()
        
    def create_ui(self):
        """Crée l'interface du launcher"""
        
        # ============ HEADER ============
        header_frame = tk.Frame(self.root, bg='#2d2d44', height=120)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Logo et titre
        title_label = tk.Label(
            header_frame,
            text="🗑️ SMARTWASTE",
            font=('Arial', 32, 'bold'),
            bg='#2d2d44',
            fg='#00ff88'
        )
        title_label.pack(pady=(20, 5))
        
        subtitle_label = tk.Label(
            header_frame,
            text="Système de Gestion Intelligente des Déchets Urbains",
            font=('Arial', 11),
            bg='#2d2d44',
            fg='#aaaaaa'
        )
        subtitle_label.pack()
        
        # ============ MAIN CONTAINER ============
        main_frame = tk.Frame(self.root, bg='#1e1e2e')
        main_frame.pack(fill='both', expand=True, padx=30, pady=30)
        
        # Instructions
        info_label = tk.Label(
            main_frame,
            text="Sélectionnez les composants à lancer :",
            font=('Arial', 12, 'bold'),
            bg='#1e1e2e',
            fg='#ffffff'
        )
        info_label.pack(pady=(0, 20))
        
        # ============ COMPOSANTS ============
        
        # 1. Serveur
        self.create_component_card(
            main_frame,
            "📡 Serveur Central",
            "Hub de gestion principal (TCP + UDP)",
            "server_gui.py",
            "#00ff88"
        )
        
        # 2. Capteurs
        self.create_component_card(
            main_frame,
            "🗑️ Capteur IoT",
            "Simulateur de poubelle intelligente",
            "sensor_gui.py",
            "#5555ff"
        )
        
        # 3. Agent
        self.create_component_card(
            main_frame,
            "👷 Agent Municipal",
            "Application pour agents de collecte",
            "agent_gui.py",
            "#ffaa00"
        )
        
        # ============ FOOTER ============
        footer_frame = tk.Frame(self.root, bg='#2d2d44', height=60)
        footer_frame.pack(fill='x')
        footer_frame.pack_propagate(False)
        
        footer_text = tk.Label(
            footer_frame,
            text="💡 Conseil: Démarrez d'abord le Serveur, puis les Capteurs et Agents",
            font=('Arial', 9, 'italic'),
            bg='#2d2d44',
            fg='#aaaaaa'
        )
        footer_text.pack(pady=20)
        
    def create_component_card(self, parent, title, description, script, color):
        """Crée une carte pour un composant"""
        card = tk.Frame(parent, bg='#2d2d44', relief='flat')
        card.pack(fill='x', pady=10)
        
        # Contenu
        content_frame = tk.Frame(card, bg='#2d2d44')
        content_frame.pack(side='left', fill='both', expand=True, padx=20, pady=15)
        
        # Titre
        title_label = tk.Label(
            content_frame,
            text=title,
            font=('Arial', 14, 'bold'),
            bg='#2d2d44',
            fg=color,
            anchor='w'
        )
        title_label.pack(anchor='w')
        
        # Description
        desc_label = tk.Label(
            content_frame,
            text=description,
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#aaaaaa',
            anchor='w'
        )
        desc_label.pack(anchor='w', pady=(5, 0))
        
        # Status
        status_label = tk.Label(
            content_frame,
            text="● Arrêté",
            font=('Arial', 9),
            bg='#2d2d44',
            fg='#ff5555',
            anchor='w'
        )
        status_label.pack(anchor='w', pady=(5, 0))
        
        # Bouton
        button_frame = tk.Frame(card, bg='#2d2d44')
        button_frame.pack(side='right', padx=20, pady=15)
        
        launch_button = tk.Button(
            button_frame,
            text="▶ Lancer",
            font=('Arial', 11, 'bold'),
            bg=color,
            fg='#1e1e2e',
            command=lambda: self.toggle_component(script, launch_button, status_label, color),
            relief='flat',
            padx=25,
            pady=10,
            cursor='hand2',
            width=10
        )
        launch_button.pack()
        
    def toggle_component(self, script, button, status_label, color):
        """Lance ou arrête un composant"""
        if script not in self.processes:
            self.launch_component(script, button, status_label, color)
        else:
            self.stop_component(script, button, status_label)
    
    def launch_component(self, script, button, status_label, color):
        """Lance un composant"""
        if not os.path.exists(script):
            messagebox.showerror(
                "Erreur",
                f"Fichier {script} introuvable!\n\nAssurez-vous que tous les fichiers GUI sont dans le même dossier."
            )
            return
        
        try:
            # Lancer le processus
            process = subprocess.Popen(
                [sys.executable, script],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.processes[script] = process
            
            # Mettre à jour l'UI
            button.config(text="⏸ Arrêter", bg='#ff5555')
            status_label.config(text="● En cours", fg='#00ff88')
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de lancer {script}:\n{e}")
    
    def stop_component(self, script, button, status_label):
        """Arrête un composant"""
        if script in self.processes:
            self.processes[script].terminate()
            del self.processes[script]
            
            # Mettre à jour l'UI
            button.config(text="▶ Lancer", bg='#00ff88')
            status_label.config(text="● Arrêté", fg='#ff5555')
    
    def on_closing(self):
        """Appelé à la fermeture"""
        if self.processes:
            if messagebox.askyesno("Confirmation", "Arrêter tous les composants en cours ?"):
                for script in list(self.processes.keys()):
                    self.processes[script].terminate()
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