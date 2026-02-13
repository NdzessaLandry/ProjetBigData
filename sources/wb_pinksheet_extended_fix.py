# C:\econ_dashboard\sources\wb_pinksheet_extended_fix.py
import io
import pandas as pd
import requests
from datetime import datetime
import numpy as np
import re

# URL Pink Sheet World Bank - essayer plusieurs sources
WB_URLS = [
    "https://thedocs.worldbank.org/en/doc/5d903e848db1d1b83e0ec8f744e55570-0350012021/related/CMO-Historical-Data-Monthly.xlsx",
    "https://pubdocs.worldbank.org/en/561011486076393416/CMO-Historical-Data-Monthly.xlsx",
    "https://www.worldbank.org/content/dam/Worldbank/GEP/GEP2021A/CMO-Historical-Data-Monthly.xlsx"
]

# Mapping COMPLET des colonnes Unnamed vers les vrais noms (71 matières premières)
COMPLETE_COLUMN_MAPPING = {
    "Unnamed: 1": ("Crude oil, average", "Pétrole brut, moyenne", "$/bbl"),
    "Unnamed: 2": ("Crude oil, Brent", "Pétrole Brent", "$/bbl"),
    "Unnamed: 3": ("Crude oil, Dubai", "Pétrole Dubai", "$/bbl"),
    "Unnamed: 4": ("Crude oil, WTI", "Pétrole WTI", "$/bbl"),
    "Unnamed: 5": ("Coal, Australian", "Charbon australien", "$/mt"),
    "Unnamed: 6": ("Coal, South African", "Charbon sud-africain", "$/mt"),
    "Unnamed: 7": ("Natural gas, US", "Gaz naturel US", "$/mmbtu"),
    "Unnamed: 8": ("Natural gas, Europe", "Gaz naturel Europe", "$/mmbtu"),
    "Unnamed: 9": ("Liquefied natural gas, Japan", "Gaz naturel liquéfié Japon", "$/mmbtu"),
    "Unnamed: 10": ("Natural gas index", "Indice gaz naturel", "2010=100"),
    "Unnamed: 11": ("Cocoa", "Cacao", "$/kg"),
    "Unnamed: 12": ("Coffee, Arabica", "Café arabica", "$/kg"),
    "Unnamed: 13": ("Coffee, Robusta", "Café robusta", "$/kg"),
    "Unnamed: 14": ("Tea, avg 3 auctions", "Thé, moyenne 3 enchères", "$/kg"),
    "Unnamed: 15": ("Tea, Colombo", "Thé Colombo", "$/kg"),
    "Unnamed: 16": ("Tea, Kolkata", "Thé Kolkata", "$/kg"),
    "Unnamed: 17": ("Tea, Mombasa", "Thé Mombasa", "$/kg"),
    "Unnamed: 18": ("Coconut oil", "Huile de coco", "$/mt"),
    "Unnamed: 19": ("Groundnuts", "Arachides", "$/mt"),
    "Unnamed: 20": ("Fish meal", "Farine de poisson", "$/mt"),
    "Unnamed: 21": ("Groundnut oil", "Huile d'arachide", "$/mt"),
    "Unnamed: 22": ("Palm oil", "Huile de palme", "$/mt"),
    "Unnamed: 23": ("Palm kernel oil", "Huile de palmiste", "$/mt"),
    "Unnamed: 24": ("Soybeans", "Soja", "$/mt"),
    "Unnamed: 25": ("Soybean oil", "Huile de soja", "$/mt"),
    "Unnamed: 26": ("Soybean meal", "Tourteau de soja", "$/mt"),
    "Unnamed: 27": ("Rapeseed oil", "Huile de colza", "$/mt"),
    "Unnamed: 28": ("Sunflower oil", "Huile de tournesol", "$/mt"),
    "Unnamed: 29": ("Barley", "Orge", "$/mt"),
    "Unnamed: 30": ("Maize", "Maïs", "$/mt"),
    "Unnamed: 31": ("Sorghum", "Sorgho", "$/mt"),
    "Unnamed: 32": ("Rice, Thai 5%", "Riz thaï 5%", "$/mt"),
    "Unnamed: 33": ("Rice, Thai 25%", "Riz thaï 25%", "$/mt"),
    "Unnamed: 34": ("Rice, Thai A.1", "Riz thaï A.1", "$/mt"),
    "Unnamed: 35": ("Rice, Viet Namese 5%", "Riz vietnamien 5%", "$/mt"),
    "Unnamed: 36": ("Wheat, US SRW", "Blé US SRW", "$/mt"),
    "Unnamed: 37": ("Wheat, US HRW", "Blé US HRW", "$/mt"),
    "Unnamed: 38": ("Banana, Europe", "Banane Europe", "$/kg"),
    "Unnamed: 39": ("Banana, US", "Banane US", "$/kg"),
    "Unnamed: 40": ("Orange", "Orange", "$/kg"),
    "Unnamed: 41": ("Beef", "Bœuf", "$/kg"),
    "Unnamed: 42": ("Chicken", "Poulet", "$/kg"),
    "Unnamed: 43": ("Lamb", "Agneau", "$/kg"),
    "Unnamed: 44": ("Shrimps, Mexican", "Crevettes mexicaines", "$/kg"),
    "Unnamed: 45": ("Sugar, EU", "Sucre UE", "$/kg"),
    "Unnamed: 46": ("Sugar, US", "Sucre US", "$/kg"),
    "Unnamed: 47": ("Sugar, world", "Sucre mondial", "$/kg"),
    "Unnamed: 48": ("Tobacco, US import u.v.", "Tabac US import", "$/mt"),
    "Unnamed: 49": ("Logs, Cameroon", "Bois grume Cameroun", "$/m³"),
    "Unnamed: 50": ("Logs, Malaysian", "Bois grume Malaisie", "$/m³"),
    "Unnamed: 51": ("Sawnwood, Cameroon", "Bois scié Cameroun", "$/m³"),
    "Unnamed: 52": ("Sawnwood, Malaysian", "Bois scié Malaisie", "$/m³"),
    "Unnamed: 53": ("Plywood", "Contreplaqué", "cents/sheet"),
    "Unnamed: 54": ("Cotton, A Index", "Coton A", "$/kg"),
    "Unnamed: 55": ("Rubber, TSR20", "Caoutchouc TSR20", "$/kg"),
    "Unnamed: 56": ("Rubber, RSS3", "Caoutchouc RSS3", "$/kg"),
    "Unnamed: 57": ("Phosphate rock", "Phosphate", "$/mt"),
    "Unnamed: 58": ("DAP", "Engrais DAP", "$/mt"),
    "Unnamed: 59": ("TSP", "Engrais TSP", "$/mt"),
    "Unnamed: 60": ("Urea", "Urée", "$/mt"),
    "Unnamed: 61": ("Potassium chloride", "Chlorure de potassium", "$/mt"),
    "Unnamed: 62": ("Aluminum", "Aluminium", "$/mt"),
    "Unnamed: 63": ("Iron ore, cfr spot", "Minerai de fer", "$/dmtu"),
    "Unnamed: 64": ("Copper", "Cuivre", "$/mt"),
    "Unnamed: 65": ("Lead", "Plomb", "$/mt"),
    "Unnamed: 66": ("Tin", "Étain", "$/mt"),
    "Unnamed: 67": ("Nickel", "Nickel", "$/mt"),
    "Unnamed: 68": ("Zinc", "Zinc", "$/mt"),
    "Unnamed: 69": ("Gold", "Or", "$/troy oz"),
    "Unnamed: 70": ("Platinum", "Platine", "$/troy oz"),
    "Unnamed: 71": ("Silver", "Argent", "$/troy oz")
}

def download_wb_pink_sheet():
    """Télécharge le fichier Pink Sheet - essaie plusieurs URLs"""
    print("Téléchargement Pink Sheet World Bank...")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    for i, url in enumerate(WB_URLS):
        try:
            print(f"Tentative {i+1}: {url}")
            response = requests.get(url, headers=headers, timeout=120)
            response.raise_for_status()
            
            print(f"Fichier téléchargé ({len(response.content)} bytes)")
            return pd.ExcelFile(io.BytesIO(response.content))
            
        except Exception as e:
            print(f"Échec URL {i+1}: {e}")
            if i == len(WB_URLS) - 1:
                raise Exception(f"Impossible de télécharger depuis toutes les URLs")
            continue

def parse_wb_date_extended(date_str):
    """Parser étendu pour tous les formats de dates possibles"""
    try:
        if pd.isna(date_str) or date_str == '':
            return pd.NaT
        
        date_str = str(date_str).strip()
        
        # Format World Bank: 1960M01, 2025M07, etc.
        wb_pattern = re.match(r'^(\d{4})M(\d{1,2})$', date_str)
        if wb_pattern:
            year = int(wb_pattern.group(1))
            month = int(wb_pattern.group(2))
            # Étendre la plage d'années pour inclure 2025 et plus
            if 1960 <= year <= 2035 and 1 <= month <= 12:
                return pd.to_datetime(f"{year}-{month:02d}-01")
        
        # Format numérique: 202507 pour juillet 2025
        if len(date_str) == 6 and date_str.isdigit():
            year = int(date_str[:4])
            month = int(date_str[4:])
            if 1960 <= year <= 2035 and 1 <= month <= 12:
                return pd.to_datetime(f"{year}-{month:02d}-01")
        
        # Format standard: 2025-07, 2025/07
        alt_pattern = re.match(r'^(\d{4})[-/](\d{1,2})$', date_str)
        if alt_pattern:
            year = int(alt_pattern.group(1))
            month = int(alt_pattern.group(2))
            if 1960 <= year <= 2035 and 1 <= month <= 12:
                return pd.to_datetime(f"{year}-{month:02d}-01")
        
        return pd.NaT
        
    except Exception:
        return pd.NaT

def get_world_bank_commodities_monthly(start_year=1960):
    """Fonction principale ÉTENDUE - récupération jusqu'en 2025+"""
    try:
        current_year = datetime.now().year
        print("=== EXTRACTION MATIÈRES PREMIÈRES - VERSION ÉTENDUE 2025 ===")
        print(f"Période demandée: depuis {start_year} jusqu'à {current_year}")
        
        # 1. Télécharger le fichier (essaie plusieurs URLs)
        excel_file = download_wb_pink_sheet()
        
        # 2. Analyser toutes les feuilles disponibles
        print(f"Feuilles disponibles: {excel_file.sheet_names}")
        
        # Priorité aux feuilles avec données récentes
        sheet_priorities = ["Monthly Prices", "Monthly", "Data", "Latest", "Current"]
        sheet_name = None
        
        for name in sheet_priorities:
            if name in excel_file.sheet_names:
                sheet_name = name
                break
        
        if not sheet_name:
            sheet_name = excel_file.sheet_names[0]
        
        print(f"Feuille utilisée: {sheet_name}")
        
        # 3. Lire TOUTES les données (pas seulement depuis ligne 6)
        df_raw = pd.read_excel(excel_file, sheet_name=sheet_name, header=None)
        print(f"Données brutes complètes: {df_raw.shape}")
        
        # 4. Trouver où commencent les vraies données
        date_start_row = None
        for i in range(min(20, len(df_raw))):
            cell_value = str(df_raw.iloc[i, 0])
            # Chercher 1960M01 ou formats similaires
            if re.match(r'^\d{4}M\d{1,2}$', cell_value):
                date_start_row = i
                print(f"Données trouvées à la ligne {i}: {cell_value}")
                break
        
        if date_start_row is None:
            # Fallback sur ligne 6
            date_start_row = 6
            print("Utilisation ligne 6 par défaut")
        
        # 5. Extraire à partir de la bonne ligne
        df_data = df_raw.iloc[date_start_row:].copy().reset_index(drop=True)
        
        # 6. Créer les noms de colonnes
        column_names = ['Date'] + [f"Unnamed: {i}" for i in range(1, df_data.shape[1])]
        df_data.columns = column_names[:df_data.shape[1]]
        
        # 7. Parser TOUTES les dates avec fonction étendue
        print("Conversion des dates étendues...")
        df_data['Date_Parsed'] = df_data['Date'].apply(parse_wb_date_extended)
        
        # Debug conversion
        print("Premières et dernières dates converties:")
        for i in [0, 1, 2, len(df_data)-3, len(df_data)-2, len(df_data)-1]:
            if i < len(df_data):
                original = df_data.iloc[i]['Date']
                parsed = df_data.iloc[i]['Date_Parsed']
                print(f"  [{i}] '{original}' → {parsed}")
        
        # 8. Garder TOUTES les dates valides
        df_clean = df_data.dropna(subset=['Date_Parsed']).copy()
        df_clean['Date'] = df_clean['Date_Parsed']
        df_clean = df_clean.drop('Date_Parsed', axis=1)
        
        print(f"Total dates valides: {len(df_clean)}")
        
        if df_clean.empty:
            raise Exception("Aucune date valide trouvée")
        
        # 9. Appliquer filtre année de début mais garder toutes les années récentes
        df_filtered = df_clean[df_clean['Date'].dt.year >= start_year]
        
        if not df_filtered.empty:
            min_date = df_filtered['Date'].min()
            max_date = df_filtered['Date'].max()
            print(f"PÉRIODE COMPLÈTE: {min_date} à {max_date}")
            print(f"Total lignes de données: {len(df_filtered)}")
            
            # Vérifier si on a des données 2025
            data_2025 = df_filtered[df_filtered['Date'].dt.year == 2025]
            if not data_2025.empty:
                print(f"✓ DONNÉES 2025 TROUVÉES: {len(data_2025)} enregistrements")
                latest_2025 = data_2025['Date'].max()
                print(f"✓ Dernier mois 2025: {latest_2025.strftime('%B %Y')}")
            else:
                print("⚠ Pas de données 2025 dans ce fichier")
        
        # 10. Conversion en format long avec mapping complet
        print("Conversion en format long...")
        all_data = []
        
        for col in df_filtered.columns:
            if col == 'Date' or col not in COMPLETE_COLUMN_MAPPING:
                continue
            
            english_name, french_name, unit = COMPLETE_COLUMN_MAPPING[col]
            
            # Extraire les données pour cette matière première
            col_data = df_filtered[['Date', col]].copy()
            col_data = col_data.dropna(subset=[col])
            
            # Convertir en numérique
            col_data['Prix'] = pd.to_numeric(col_data[col], errors='coerce')
            col_data = col_data[(col_data['Prix'] > 0) & (col_data['Prix'] < 1e6)]
            
            if len(col_data) == 0:
                continue
            
            # Ajouter métadonnées
            col_data['Matiere_Premiere_EN'] = english_name
            col_data['Matiere_Premiere_FR'] = french_name
            col_data['Unite_EN'] = unit
            col_data['Unite_FR'] = unit
            col_data['Year'] = col_data['Date'].dt.year
            col_data['Month'] = col_data['Date'].dt.month
            col_data['Source'] = "World Bank - Pink Sheet (Extended)"
            col_data['Date_Collecte'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Calculer variations
            col_data = col_data.sort_values('Date')
            col_data['Variation_Mensuelle'] = col_data['Prix'].pct_change() * 100
            col_data['Variation_Annuelle'] = col_data['Prix'].pct_change(periods=12) * 100
            
            # Colonnes finales
            final_columns = [
                'Matiere_Premiere_FR', 'Matiere_Premiere_EN', 'Date', 'Year', 'Month', 
                'Prix', 'Unite_FR', 'Unite_EN', 'Variation_Mensuelle', 'Variation_Annuelle', 
                'Source', 'Date_Collecte'
            ]
            
            all_data.append(col_data[final_columns])
            
            # Afficher plage de dates pour chaque produit
            print(f"✓ {french_name}: {len(col_data)} enregistrements ({col_data['Date'].min().strftime('%Y-%m')} à {col_data['Date'].max().strftime('%Y-%m')})")
        
        if not all_data:
            raise Exception("Aucune donnée de matière première extraite")
        
        # 11. Combiner toutes les données
        final_df = pd.concat(all_data, ignore_index=True)
        final_df = final_df.fillna({'Variation_Mensuelle': 0, 'Variation_Annuelle': 0})
        
        # Trier par matière première et date
        final_df = final_df.sort_values(['Matiere_Premiere_FR', 'Date'])
        
        print(f"\n=== RÉSULTAT FINAL ÉTENDU ===")
        print(f"Total enregistrements: {len(final_df)}")
        print(f"Matières premières: {final_df['Matiere_Premiere_FR'].nunique()}")
        print(f"PÉRIODE GLOBALE: {final_df['Date'].min()} à {final_df['Date'].max()}")
        
        # Statistiques par année
        year_stats = final_df.groupby(final_df['Date'].dt.year).size()
        print("\nDonnées par année:")
        for year, count in year_stats.tail(5).items():
            print(f"  {year}: {count} enregistrements")
        
        # Vérifier produits camerounais
        cameroon_products = final_df[final_df['Matiere_Premiere_FR'].str.contains('Cameroun', na=False)]
        if not cameroon_products.empty:
            print(f"\n🇨🇲 Produits camerounais: {cameroon_products['Matiere_Premiere_FR'].nunique()}")
            for product in cameroon_products['Matiere_Premiere_FR'].unique():
                product_data = cameroon_products[cameroon_products['Matiere_Premiere_FR'] == product]
                print(f"  - {product}: {product_data['Date'].min().strftime('%Y-%m')} à {product_data['Date'].max().strftime('%Y-%m')}")
        
        return final_df
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()