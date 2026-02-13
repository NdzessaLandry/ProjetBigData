# C:\econ_dashboard\services\test_data.py
"""
Génère des données de test pour valider l'interface
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def create_test_commodities():
    """Crée des données de test pour les matières premières"""
    dates = pd.date_range(start='2020-01-01', end='2024-08-01', freq='MS')
    
    products = [
        "Cacao", "Café robusta", "Pétrole Brent", "Or", "Huile de palme",
        "Bois scié", "Coton", "Caoutchouc"
    ]
    
    data = []
    for product in products:
        base_price = np.random.uniform(50, 2000)
        for date in dates:
            price = base_price * (1 + np.random.normal(0, 0.1))
            data.append({
                'Matiere_Premiere_FR': product,
                'Date': date,
                'Year': date.year,
                'Month': date.month,
                'Prix': round(price, 2),
                'Unite_FR': 'USD/mt',
                'Variation_Mensuelle': np.random.normal(0, 5),
                'Variation_Annuelle': np.random.normal(0, 15),
                'Source': 'Données de test',
                'Date_Collecte': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
    
    return pd.DataFrame(data)

def create_test_fx():
    """Crée des données de test pour les devises"""
    dates = pd.date_range(start='2020-01-01', end='2024-08-01', freq='MS')
    
    pairs = [
        ('USD', 'EUR', 0.85), ('USD', 'XAF', 590), ('USD', 'CNY', 7.2),
        ('EUR', 'XAF', 655.957), ('USD', 'NGN', 1500)
    ]
    
    data = []
    for base, symbol, base_rate in pairs:
        for date in dates:
            rate = base_rate * (1 + np.random.normal(0, 0.05))
            data.append({
                'Base': base,
                'Symbole': symbol,
                'Date': date,
                'Year': date.year,
                'Month': date.month,
                'Prix': round(rate, 4),
                'Source': 'Données de test',
                'Date_Collecte': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
    
    return pd.DataFrame(data)

def create_test_wdi():
    """Crée des données de test pour les indicateurs WDI"""
    years = range(2015, 2025)
    
    countries = ['Cameroun', 'Monde', 'Nigeria', 'France', 'Gabon']
    indicators = [
        'Croissance PIB réel (%)', 'Inflation, prix à la consommation (%)',
        'Population totale', 'PIB par habitant (USD courants)'
    ]
    
    data = []
    for country in countries:
        for indicator in indicators:
            for year in years:
                if 'PIB' in indicator and 'Croissance' in indicator:
                    value = np.random.normal(3.5, 2)
                elif 'Inflation' in indicator:
                    value = np.random.normal(2.5, 3)
                elif 'Population' in indicator:
                    value = np.random.uniform(1e6, 1e9)
                else:
                    value = np.random.uniform(500, 50000)
                
                data.append({
                    'Pays': country,
                    'Indicateur': indicator,
                    'Date': pd.to_datetime(f'{year}-12-31'),
                    'Year': year,
                    'Annee': year,
                    'Valeur': round(value, 2),
                    'Source': 'Données de test',
                    'Date_Collecte': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
    
    return pd.DataFrame(data)

def create_test_rates():
    """Crée des données de test pour les taux d'intérêt"""
    dates = pd.date_range(start='2020-01-01', end='2024-08-01', freq='QS')
    
    rates_data = [
        ('Zone CEMAC', 'BEAC - Taux directeur', 3.5),
        ('États-Unis', 'Fed Funds Rate', 5.25),
        ('Zone Euro', 'Taux BCE', 4.5),
        ('Nigeria', 'CBN - MPR', 18.75)
    ]
    
    data = []
    for country, series, base_rate in rates_data:
        for date in dates:
            rate = base_rate + np.random.normal(0, 0.5)
            data.append({
                'Pays': country,
                'Serie': series,
                'Date': date,
                'Year': date.year,
                'Month': date.month,
                'Valeur': round(rate, 2),
                'Source': 'Données de test',
                'Date_Collecte': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
    
    return pd.DataFrame(data)

def generate_all_test_data():
    """Génère et sauvegarde toutes les données de test"""
    from services.storage import save_df, save_xlsx
    
    print("Génération des données de test...")
    
    # Générer les données
    commodities = create_test_commodities()
    fx = create_test_fx()
    wdi = create_test_wdi()
    rates = create_test_rates()
    
    # Sauvegarder
    results = {}
    results['commodities'] = save_df(commodities, 'commodities')
    results['fx'] = save_df(fx, 'fx')
    results['wdi'] = save_df(wdi, 'wdi')
    results['rates'] = save_df(rates, 'rates')
    
    # Sauvegarder en Excel aussi
    save_xlsx(commodities, 'commodities')
    save_xlsx(fx, 'fx')
    save_xlsx(wdi, 'wdi')
    save_xlsx(rates, 'rates')
    
    print("Données de test générées avec succès!")
    return results