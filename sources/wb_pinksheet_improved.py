# C:\econ_dashboard\sources\wb_pinksheet_improved.py
import io
import pandas as pd
import requests
from datetime import datetime
import numpy as np

# URL officielle World Bank Pink Sheet
WB_PINK_SHEET_URL = "https://thedocs.worldbank.org/en/doc/5d903e848db1d1b83e0ec8f744e55570-0350012021/related/CMO-Historical-Data-Monthly.xlsx"

# Mapping précis des produits avec noms français
COMMODITY_MAPPING = {
    # Énergies
    "Crude oil, Brent": ("Pétrole Brent", "USD/baril"),
    "Crude oil, WTI": ("Pétrole WTI", "USD/baril"), 
    "Crude oil, Dubai": ("Pétrole Dubai", "USD/baril"),
    "Natural gas, Europe": ("Gaz naturel Europe", "USD/mmbtu"),
    "Natural gas, US": ("Gaz naturel US", "USD/mmbtu"),
    "Coal, South Africa": ("Charbon Afrique Sud", "USD/mt"),
    "Coal, Australia": ("Charbon Australie", "USD/mt"),
    
    # Métaux précieux
    "Gold": ("Or", "USD/toz"),
    "Silver": ("Argent", "USD/toz"), 
    "Platinum": ("Platine", "USD/toz"),
    "Palladium": ("Palladium", "USD/toz"),
    
    # Métaux de base
    "Aluminum": ("Aluminium", "USD/mt"),
    "Copper": ("Cuivre", "USD/mt"),
    "Iron ore": ("Minerai de fer", "USD/dmtu"),
    "Lead": ("Plomb", "USD/mt"),
    "Nickel": ("Nickel", "USD/mt"),
    "Tin": ("Étain", "USD/mt"),
    "Zinc": ("Zinc", "USD/mt"),
    
    # Produits agricoles tropicaux (focus Cameroun)
    "Cocoa": ("Cacao", "USD/mt"),
    "Coffee, Robusta": ("Café robusta", "USD/kg"),
    "Coffee, Arabica": ("Café arabica", "USD/kg"),
    "Tea, Colombo": ("Thé", "USD/kg"),
    "Tea, Kolkata": ("Thé Kolkata", "USD/kg"),
    "Sugar, world": ("Sucre", "USD/kg"),
    "Sugar, EU": ("Sucre UE", "USD/kg"),
    "Sugar, US": ("Sucre US", "USD/kg"),
    
    # Oléagineux et huiles
    "Palm oil": ("Huile de palme", "USD/mt"),
    "Soybean oil": ("Huile de soja", "USD/mt"),
    "Soybeans": ("Soja", "USD/mt"),
    "Groundnuts": ("Arachides", "USD/mt"),
    "Coconut oil": ("Huile de coco", "USD/mt"),
    "Sunflower oil": ("Huile de tournesol", "USD/mt"),
    
    # Céréales
    "Wheat, US HRW": ("Blé US", "USD/mt"),
    "Wheat, US SRW": ("Blé tendre US", "USD/mt"),
    "Rice, Thai 5%": ("Riz thaï", "USD/mt"),
    "Rice, Thai 25%": ("Riz thaï 25%", "USD/mt"),
    "Rice, Viet Namese 5%": ("Riz vietnamien", "USD/mt"),
    "Maize": ("Maïs", "USD/mt"),
    "Barley": ("Orge", "USD/mt"),
    "Sorghum": ("Sorgho", "USD/mt"),
    
    # Fibres et textiles
    "Cotton A Index": ("Coton", "USD/kg"),
    "Rubber, TSR20": ("Caoutchouc", "USD/kg"),
    "Rubber, RSS3": ("Caoutchouc RSS3", "USD/kg"),
    
    # Produits alimentaires
    "Bananas, US": ("Banane", "USD/mt"),
    "Oranges": ("Oranges", "USD/mt"),
    "Beef": ("Bœuf", "USD/kg"),
    "Chicken": ("Poulet", "USD/kg"),
    "Fish meal": ("Farine de poisson", "USD/mt"),
    "Shrimp": ("Crevettes", "USD/kg"),
    
    # Bois (important pour le Cameroun)
    "Sawnwood, Cameroon": ("Bois scié Cameroun", "USD/m³"),
    "Sawnwood, Malaysian": ("Bois scié Malaisie", "USD/m³"),
    "Logs, Cameroon": ("Bois grume Cameroun", "USD/m³"),
    "Logs, Malaysian": ("Bois grume Malaisie", "USD/m³"),
    
    # Engrais
    "DAP": ("Engrais DAP", "USD/mt"),
    "Phosphate rock": ("Phosphate", "USD/mt"),
    "Potassium chloride": ("Chlorure de potassium", "USD/mt"),
    "TSP": ("Engrais TSP", "USD/mt"),
    "Urea, E. Europe": ("Urée Europe", "USD/mt"),
    "Urea, Middle East": ("Urée Moyen-Orient", "USD/mt"),
}

def download_wb_pink_sheet():
    """Télécharge le fichier Pink Sheet de la Banque Mondiale"""
    print("Téléchargement Pink Sheet World Bank...")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    try:
        response = requests.get(WB_PINK_SHEET_URL, headers=headers, timeout=120)
        response.raise_for_status()
        
        print(f"Fichier téléchargé ({len(response.content)} bytes)")
        return pd.ExcelFile(io.BytesIO(response.content))
        
    except Exception as e:
        raise Exception(f"Erreur téléchargement Pink Sheet: {e}")

def find_data_sheet(excel_file):
    """Trouve la feuille contenant les données"""
    print(f"Feuilles disponibles: {excel_file.sheet_names}")
    
    # Chercher la feuille avec les données mensuelles
    possible_sheets = ["Monthly Prices", "Monthly", "Data", "Prices"]
    
    for sheet_name in possible_sheets:
        if sheet_name in excel_file.sheet_names:
            print(f"Feuille trouvée: {sheet_name}")
            return sheet_name
    
    # Utiliser la première feuille par défaut
    return excel_file.sheet_names[0]

def parse_pink_sheet_structure(df):
    """Parse la structure complexe du Pink Sheet"""
    print("Analyse de la structure du fichier...")
    print(f"Dimensions: {df.shape}")
    print(f"Premières colonnes: {list(df.columns)[:10]}")
    
    # Le Pink Sheet a généralement une structure avec:
    # - Ligne 1: Catégories principales
    # - Ligne 2: Sous-catégories  
    # - Ligne 3: Noms des commodités
    # - Ligne 4: Unités
    # - Ligne 5+: Données
    
    # Chercher la ligne avec les dates
    date_row = None
    for i in range(min(10, len(df))):
        row_data = df.iloc[i].astype(str)
        # Chercher des patterns de date
        if any('19' in str(val) or '20' in str(val) for val in row_data[:5]):
            date_row = i
            print(f"Ligne de dates trouvée: {i}")
            break
    
    if date_row is None:
        # Chercher dans la première colonne
        first_col = df.iloc[:, 0].astype(str)
        for i, val in enumerate(first_col):
            if '19' in str(val) or '20' in str(val):
                date_row = i
                break
    
    if date_row is None:
        raise Exception("Impossible de trouver les dates dans le fichier")
    
    # Extraire les en-têtes (lignes au-dessus des dates)
    if date_row > 0:
        # Combiner les en-têtes sur plusieurs lignes
        headers = []
        for col_idx in range(df.shape[1]):
            col_headers = []
            for row_idx in range(date_row):
                val = df.iloc[row_idx, col_idx]
                if pd.notna(val) and str(val).strip() != '':
                    col_headers.append(str(val).strip())
            
            if col_headers:
                # Combiner les en-têtes hiérarchiques
                combined_header = ' '.join(col_headers)
                headers.append(combined_header)
            else:
                headers.append(f"Col_{col_idx}")
        
        # Créer nouveau DataFrame avec les bons en-têtes
        data_df = df.iloc[date_row:].copy()
        data_df.columns = headers[:len(data_df.columns)]
        
    else:
        data_df = df.copy()
    
    return data_df

def clean_and_identify_columns(df):
    """Nettoie les colonnes et identifie les commodités"""
    print("Nettoyage et identification des colonnes...")
    
    # Nettoyer les noms de colonnes
    df.columns = [str(col).strip() for col in df.columns]
    
    # Identifier la colonne de date
    date_col = None
    for col in df.columns:
        try:
            # Tester si on peut convertir en date
            sample = df[col].dropna().head(5)
            pd.to_datetime(sample, errors='raise')
            date_col = col
            print(f"Colonne date trouvée: {col}")
            break
        except:
            continue
    
    if date_col is None:
        # Utiliser la première colonne comme date
        date_col = df.columns[0]
        print(f"Utilisation première colonne comme date: {date_col}")
    
    # Identifier les colonnes de prix
    price_columns = []
    for col in df.columns:
        if col == date_col:
            continue
            
        # Vérifier si c'est numérique
        try:
            numeric_data = pd.to_numeric(df[col], errors='coerce')
            if numeric_data.notna().sum() > len(df) * 0.1:
                price_columns.append(col)
        except:
            continue
    
    print(f"Colonnes de prix identifiées: {len(price_columns)}")
    return date_col, price_columns

def map_commodity_names(column_name):
    """Mappe les noms de colonnes aux noms français"""
    # Nettoyer le nom de colonne
    clean_name = str(column_name).replace('Unnamed:', '').strip()
    
    # Chercher correspondence exacte
    if clean_name in COMMODITY_MAPPING:
        return COMMODITY_MAPPING[clean_name]
    
    # Chercher correspondence partielle
    for eng_name, (fr_name, unit) in COMMODITY_MAPPING.items():
        if eng_name.lower() in clean_name.lower() or clean_name.lower() in eng_name.lower():
            return fr_name, unit
    
    # Si pas de correspondence, utiliser le nom nettoyé
    return clean_name, "USD"

def convert_to_long_format(df, date_col, price_columns):
    """Convertit en format long avec métadonnées"""
    print("Conversion en format long...")
    
    # Convertir la colonne date
    df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
    df = df.dropna(subset=[date_col])
    
    all_data = []
    
    for col in price_columns:
        # Créer sous-dataset pour cette commodité
        col_data = df[[date_col, col]].copy()
        col_data = col_data.dropna(subset=[col])
        
        # Convertir en numérique
        col_data['Prix'] = pd.to_numeric(col_data[col], errors='coerce')
        col_data = col_data.dropna(subset=['Prix'])
        
        if len(col_data) == 0:
            continue
        
        # Mapper le nom
        french_name, unit = map_commodity_names(col)
        
        # Ajouter métadonnées
        col_data['Matiere_Premiere_FR'] = french_name
        col_data['Matiere_Premiere_EN'] = str(col)
        col_data['Unite_FR'] = unit
        col_data['Date'] = col_data[date_col]
        col_data['Year'] = col_data['Date'].dt.year
        col_data['Month'] = col_data['Date'].dt.month
        col_data['Source'] = "World Bank - Pink Sheet"
        col_data['Date_Collecte'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Calculer variations
        col_data = col_data.sort_values('Date')
        col_data['Variation_Mensuelle'] = col_data['Prix'].pct_change() * 100
        col_data['Variation_Annuelle'] = col_data['Prix'].pct_change(periods=12) * 100
        
        all_data.append(col_data[['Matiere_Premiere_FR', 'Matiere_Premiere_EN', 'Date', 
                                 'Year', 'Month', 'Prix', 'Unite_FR', 'Variation_Mensuelle',
                                 'Variation_Annuelle', 'Source', 'Date_Collecte']])
        
        print(f"  ✓ {french_name}: {len(col_data)} points de données")
    
    if not all_data:
        raise Exception("Aucune donnée de prix extraite")
    
    # Combiner tout
    final_df = pd.concat(all_data, ignore_index=True)
    final_df = final_df.fillna({'Variation_Mensuelle': 0, 'Variation_Annuelle': 0})
    
    print(f"✅ {len(final_df)} enregistrements pour {final_df['Matiere_Premiere_FR'].nunique()} matières premières")
    
    return final_df

def get_world_bank_commodities_monthly(start_year=2000):
    """Fonction principale améliorée"""
    try:
        # Télécharger
        excel_file = download_wb_pink_sheet()
        
        # Trouver la bonne feuille
        sheet_name = find_data_sheet(excel_file)
        
        # Lire les données brutes
        df_raw = pd.read_excel(excel_file, sheet_name=sheet_name, header=None)
        
        # Parser la structure
        df_structured = parse_pink_sheet_structure(df_raw)
        
        # Identifier colonnes
        date_col, price_columns = clean_and_identify_columns(df_structured)
        
        # Convertir format
        df_final = convert_to_long_format(df_structured, date_col, price_columns)
        
        # Filtrer par année
        df_final = df_final[df_final['Year'] >= start_year]
        
        print(f"✅ Données récupérées: {len(df_final)} enregistrements depuis {start_year}")
        
        return df_final
        
    except Exception as e:
        print(f"❌ Erreur matières premières: {e}")
        return pd.DataFrame()