# C:\econ_dashboard\sources\wb_pinksheet_complete.py
import io
import pandas as pd
import requests
from datetime import datetime
import numpy as np
import re

# URL mise à jour pour les données les plus récentes
WB_PINK_SHEET_URL = "https://thedocs.worldbank.org/en/doc/5d903e848db1d1b83e0ec8f744e55570-0350012021/related/CMO-Historical-Data-Monthly.xlsx"

# Mapping complet des 71 matières premières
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
    """Télécharge le fichier Pink Sheet"""
    print("Téléchargement Pink Sheet World Bank (dernière version)...")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/vnd.ms-excel,*/*',
        'Cache-Control': 'no-cache'
    }
    
    try:
        response = requests.get(WB_PINK_SHEET_URL, headers=headers, timeout=120)
        response.raise_for_status()
        
        print(f"Fichier téléchargé ({len(response.content)} bytes)")
        return pd.ExcelFile(io.BytesIO(response.content))
        
    except Exception as e:
        raise Exception(f"Erreur téléchargement Pink Sheet: {e}")

def parse_wb_date_complete(date_str):
    """Parser complet pour toutes les variantes de dates"""
    try:
        if pd.isna(date_str) or str(date_str).strip() == '':
            return pd.NaT
        
        date_str = str(date_str).strip()
        
        # Format principal: 2025M07, 2024M03, etc.
        wb_pattern = re.match(r'^(\d{4})M(\d{1,2})$', date_str)
        if wb_pattern:
            year = int(wb_pattern.group(1))
            month = int(wb_pattern.group(2))
            if 1960 <= year <= 2030 and 1 <= month <= 12:
                return pd.to_datetime(f"{year}-{month:02d}-01")
        
        # Format numérique: 202507
        if len(date_str) == 6 and date_str.isdigit():
            year = int(date_str[:4])
            month = int(date_str[4:])
            if 1960 <= year <= 2030 and 1 <= month <= 12:
                return pd.to_datetime(f"{year}-{month:02d}-01")
        
        return pd.NaT
        
    except Exception:
        return pd.NaT

def get_world_bank_commodities_monthly(start_year=1960):
    """Fonction principale - lecture complète des vraies données 2025"""
    try:
        print("=== EXTRACTION COMPLÈTE MATIÈRES PREMIÈRES (VRAIES DONNÉES 2025) ===")
        print(f"Période demandée: depuis {start_year} jusqu'aux dernières données disponibles")
        
        # 1. Télécharger le fichier
        excel_file = download_wb_pink_sheet()
        
        # 2. Lire la feuille Monthly Prices
        sheet_name = "Monthly Prices"
        print(f"Analyse feuille: {sheet_name}")
        
        # 3. Lire TOUT le fichier sans limitation
        df_full = pd.read_excel(excel_file, sheet_name=sheet_name, header=None)
        print(f"Taille complète du fichier: {df_full.shape}")
        
        # 4. Scanner TOUTES les lignes pour trouver les données
        print("Scan complet du fichier pour localiser toutes les données...")
        
        date_rows = []
        for i in range(len(df_full)):
            cell_value = str(df_full.iloc[i, 0])
            # Chercher toutes les lignes qui ressemblent à des dates
            if re.match(r'^(\d{4})M(\d{1,2})$', cell_value):
                date_rows.append((i, cell_value))
        
        print(f"Lignes avec dates trouvées: {len(date_rows)}")
        if date_rows:
            print(f"Première date: ligne {date_rows[0][0]} - {date_rows[0][1]}")
            print(f"Dernière date: ligne {date_rows[-1][0]} - {date_rows[-1][1]}")
        
        if not date_rows:
            raise Exception("Aucune ligne de dates trouvée")
        
        # 5. Extraire TOUTES les lignes de données (depuis la première jusqu'à la dernière)
        start_row = date_rows[0][0]
        end_row = date_rows[-1][0] + 1  # +1 pour inclure la dernière ligne
        
        df_data = df_full.iloc[start_row:end_row].copy().reset_index(drop=True)
        print(f"Données extraites: lignes {start_row} à {end_row-1} ({len(df_data)} lignes)")
        
        # 6. Créer les noms de colonnes
        column_names = ['Date'] + [f"Unnamed: {i}" for i in range(1, df_data.shape[1])]
        df_data.columns = column_names[:df_data.shape[1]]
        
        # 7. Parser TOUTES les dates
        print("Conversion de toutes les dates...")
        df_data['Date_Parsed'] = df_data['Date'].apply(parse_wb_date_complete)
        
        # Afficher des exemples de conversion
        print("Exemples de dates converties:")
        valid_dates = df_data.dropna(subset=['Date_Parsed'])
        if len(valid_dates) > 0:
            print(f"  Première: {valid_dates.iloc[0]['Date']} → {valid_dates.iloc[0]['Date_Parsed']}")
            print(f"  Dernière: {valid_dates.iloc[-1]['Date']} → {valid_dates.iloc[-1]['Date_Parsed']}")
        
        # 8. Garder TOUTES les lignes avec dates valides
        df_clean = df_data.dropna(subset=['Date_Parsed']).copy()
        df_clean['Date'] = df_clean['Date_Parsed']
        df_clean = df_clean.drop('Date_Parsed', axis=1)
        
        print(f"Total lignes avec dates valides: {len(df_clean)}")
        
        if df_clean.empty:
            raise Exception("Aucune date valide après parsing")
        
        # 9. Filtrer par année de début uniquement
        df_filtered = df_clean[df_clean['Date'].dt.year >= start_year]
        
        min_date = df_filtered['Date'].min()
        max_date = df_filtered['Date'].max()
        print(f"PÉRIODE RÉELLE: {min_date} à {max_date}")
        print(f"Années couvertes: {min_date.year} à {max_date.year}")
        
        # Vérifier spécifiquement 2025
        data_2025 = df_filtered[df_filtered['Date'].dt.year == 2025]
        if len(data_2025) > 0:
            months_2025 = sorted(data_2025['Date'].dt.month.unique())
            print(f"MOIS 2025 DISPONIBLES: {len(months_2025)} mois ({months_2025})")
            print(f"Dernier mois 2025: {max_date.strftime('%B %Y')}")
        else:
            print("Aucune donnée 2025 trouvée")
        
        # 10. Conversion en format long avec mapping
        print("Conversion en format long...")
        all_data = []
        
        for col in df_filtered.columns:
            if col == 'Date' or col not in COMPLETE_COLUMN_MAPPING:
                continue
            
            english_name, french_name, unit = COMPLETE_COLUMN_MAPPING[col]
            
            # Extraire données pour cette matière première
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
            col_data['Source'] = "World Bank - Pink Sheet (Complete)"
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
            
            # Afficher plage pour chaque produit
            product_min = col_data['Date'].min()
            product_max = col_data['Date'].max()
            print(f"✓ {french_name}: {len(col_data)} points ({product_min.strftime('%Y-%m')} à {product_max.strftime('%Y-%m')})")
        
        if not all_data:
            raise Exception("Aucune donnée de matière première extraite")
        
        # 11. Combiner toutes les données
        final_df = pd.concat(all_data, ignore_index=True)
        final_df = final_df.fillna({'Variation_Mensuelle': 0, 'Variation_Annuelle': 0})
        
        # Trier par matière première et date
        final_df = final_df.sort_values(['Matiere_Premiere_FR', 'Date'])
        
        print(f"\n=== RÉSULTAT FINAL COMPLET ===")
        print(f"Total enregistrements: {len(final_df)}")
        print(f"Matières premières: {final_df['Matiere_Premiere_FR'].nunique()}")
        print(f"PÉRIODE COMPLÈTE: {final_df['Date'].min()} à {final_df['Date'].max()}")
        
        # Statistiques par année récente
        recent_years = final_df[final_df['Date'].dt.year >= 2023]
        year_counts = recent_years.groupby(recent_years['Date'].dt.year).size()
        print("Enregistrements par année récente:")
        for year, count in year_counts.items():
            print(f"  {year}: {count} enregistrements")
        
        # Produits camerounais
        cameroon_products = final_df[final_df['Matiere_Premiere_FR'].str.contains('Cameroun', na=False)]
        if not cameroon_products.empty:
            print(f"\nProduits camerounais: {cameroon_products['Matiere_Premiere_FR'].nunique()}")
            for product in cameroon_products['Matiere_Premiere_FR'].unique():
                product_data = cameroon_products[cameroon_products['Matiere_Premiere_FR'] == product]
                print(f"  - {product}: jusqu'en {product_data['Date'].max().strftime('%Y-%m')}")
        
        return final_df
        
    except Exception as e:
        print(f"ERREUR: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()