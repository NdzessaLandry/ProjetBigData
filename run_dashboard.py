#!/usr/bin/env python3
# C:\econ_dashboard\run_dashboard.py
"""
Script de lancement pour le tableau de bord économique MINEPAT
Usage: python run_dashboard.py [--update] [--port PORT]
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Vérifie que toutes les dépendances sont installées"""
    required_packages = [
        'streamlit', 'pandas', 'requests', 'plotly', 
        'openpyxl', 'pyarrow'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"Packages manquants: {', '.join(missing)}")
        print("Installation automatique...")
        for package in missing:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print("Installation terminée.")

def update_data():
    """Met à jour les données avant le lancement"""
    print("Mise à jour des données...")
    try:
        from services.refresh import refresh_all
        result = refresh_all()
        if result["success"]:
            print(f"✅ Mise à jour réussie: {result['message']}")
        else:
            print(f"⚠️ Problèmes lors de la mise à jour: {result['message']}")
            if result.get("errors"):
                for error in result["errors"]:
                    print(f"  - {error}")
    except Exception as e:
        print(f"❌ Erreur lors de la mise à jour: {e}")

def main():
    parser = argparse.ArgumentParser(description="Lance le tableau de bord MINEPAT")
    parser.add_argument("--update", action="store_true", 
                       help="Met à jour les données avant le lancement")
    parser.add_argument("--port", type=int, default=8501,
                       help="Port pour Streamlit (défaut: 8501)")
    parser.add_argument("--no-browser", action="store_true",
                       help="Ne pas ouvrir automatiquement le navigateur")
    
    args = parser.parse_args()
    
    # Vérifier les dépendances
    print("🔍 Vérification des dépendances...")
    check_dependencies()
    
    # Se placer dans le bon répertoire
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Mise à jour optionnelle
    if args.update:
        update_data()
    
    # Lancer Streamlit
    print(f"🚀 Lancement du tableau de bord sur le port {args.port}...")
    
    cmd = [
        sys.executable, "-m", "streamlit", "run", "app1.py",
        "--server.port", str(args.port),
        #"--server.headless", "true" if args.no_browser else "false",
        "--server.headless", "true",
        "--server.runOnSave", "true",
        "--theme.base", "light",
        "--theme.primaryColor", "#006400"
    ]
    
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n👋 Arrêt du tableau de bord.")

if __name__ == "__main__":
    main()