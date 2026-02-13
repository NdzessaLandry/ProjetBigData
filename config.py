# C:\econ_dashboard\config.py
"""
Configuration centralisée pour le tableau de bord économique MINEPAT
"""

# Informations du projet
PROJECT_NAME = "MINEPAT - Tableau de bord économique"
PROJECT_VERSION = "2.0"
COUNTRY_FOCUS = "République du Cameroun"

# Couleurs thématiques (vert camerounais)
COLORS = {
    "primary": "#006400",      # Vert foncé
    "secondary": "#228B22",    # Vert forêt
    "accent": "#f0b400",       # Doré
    "success": "#28a745",      # Vert succès
    "warning": "#ffc107",      # Jaune warning
    "error": "#dc3545",        # Rouge erreur
    "cameroon_flag": ["#006400", "#dc3545", "#ffc107"]  # Vert, Rouge, Jaune
}

# Configuration des APIs
API_CONFIG = {
    "world_bank": {
        "base_url": "https://api.worldbank.org/v2",
        "timeout": 30,
        "retry_attempts": 3,
        "delay_between_requests": 0.1
    },
    "exchange_rate": {
        "base_url": "https://api.exchangerate.host",
        "timeout": 15,
        "retry_attempts": 2
    },
    "fred": {
        "base_url": "https://api.stlouisfed.org/fred",
        "timeout": 20,
        "require_api_key": True
    }
}

# Configuration par défaut des données
DATA_CONFIG = {
    "default_start_year": 2000,
    "default_end_year": 2024,
    "cache_duration": 300,  # 5 minutes en secondes
    "max_display_records": 1000
}

# Produits prioritaires pour le Cameroun
CAMEROON_PRIORITY_PRODUCTS = [
    "Cacao", "Café robusta", "Café arabica", "Huile de palme",
    "Caoutchouc", "Bois scié", "Bois grume", "Coton", "Banane",
    "Pétrole Brent"  # Important pour l'économie camerounaise
]

# Pays prioritaires pour les comparaisons
PRIORITY_COUNTRIES = {
    "focus": ["Cameroun", "Monde"],
    "cemac": ["Cameroun", "Gabon", "Congo", "RD Congo", "Tchad", "République Centrafricaine", "Guinée Équatoriale"],
    "west_africa": ["Nigeria", "Ghana", "Côte d'Ivoire", "Sénégal"],
    "major_economies": ["États-Unis", "Chine", "France", "Allemagne", "Royaume-Uni"]
}

# Devises prioritaires
PRIORITY_CURRENCIES = {
    "african": ["XAF", "XOF", "ZAR", "NGN", "EGP", "MAD"],
    "major": ["USD", "EUR", "GBP", "JPY", "CNY"],
    "cameroon_relevant": ["XAF", "EUR", "USD", "CNY", "NGN"]
}

# Configuration Streamlit
STREAMLIT_CONFIG = {
    "page_title": f"{PROJECT_NAME}",
    "page_icon": "🇨🇲",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# Messages d'information
MESSAGES = {
    "no_data": "Aucune donnée {dataset}. Cliquez sur **🔄 Mise à jour complète**.",
    "data_updated": "✅ Données mises à jour avec succès",
    "update_failed": "❌ Échec de la mise à jour",
    "cameroon_product": "🇨🇲 Produit d'exportation camerounais",
    "xaf_info": "🇨🇲 Le Franc CFA (XAF) est la monnaie du Cameroun, indexée sur l'Euro",
    "cemac_info": "🇨🇲 Zone CEMAC (Communauté Économique et Monétaire de l'Afrique Centrale)"
}