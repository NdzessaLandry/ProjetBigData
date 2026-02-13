# C:\econ_dashboard\sources\wb_pinksheet_debug.py
import io
import pandas as pd
import requests
from datetime import datetime
import numpy as np

# URL Pink Sheet World Bank
WB_PINK_SHEET_URL = "https://thedocs.worldbank.org/en/doc/5d903e848db1d1b83e0ec8f744e55570-0350012021/related/CMO-Historical-Data-Monthly.xlsx"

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
    """Télécharge le fichier Pink Sheet"""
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

def debug_excel_structure(excel_file, sheet_name):
    """Analyse la structure du fichier Excel"""
    print(f"\n=== DIAGNOSTIC STRUCTURE EXCEL ===")
    
    # Lire les 20 premières lignes sans en-tête
    df_debug = pd.read_excel(excel_file, sheet_name=sheet_name, header=None, nrows=20)
    
    print(f"Dimensions: {df_debug.shape}")
    print("\nPremières lignes:")
    for i in range(min(10, len(df_debug))):
        row_data = []
        for j in range(min(5, len(df_debug.columns))):
            cell_value = df_debug.iloc[i, j]
            if pd.isna(cell_value):
                row_data.append("NaN")
            else:
                row_data.append(str(cell_value)[:20])
        print(f"Ligne {i}: {row_data}")
    
    # Analyser les types de données dans la première colonne
    print(f"\nAnalyse colonne 0 (dates potentielles):")
    for i in range(min(15, len(df_debug))):
        cell = df_debug.iloc[i, 0]
        print(f"  Ligne {i}: {repr(cell)} (type: {type(cell)})")
    
    return df_debug

def find_date_row_improved(df_debug):
    """Trouve la ligne contenant les dates avec méthode améliorée"""
    print(f"\n=== RECHERCHE LIGNE DE DATES ===")
    
    for i in range(min(15, len(df_debug))):
        cell = df_debug.iloc[i, 0]
        
        print(f"Ligne {i}: {repr(cell)} (type: {type(cell)})")
        
        # Test 1: Si c'est déjà une date
        if isinstance(cell, pd.Timestamp):
            print(f"  → Timestamp détecté!")
            return i
        
        # Test 2: Si c'est un nombre (Excel date serial)
        if isinstance(cell, (int, float)) and not pd.isna(cell):
            try:
                # Excel epoch commence le 1900-01-01
                if 1 <= cell <= 100000:  # Plage raisonnable
                    excel_date = pd.to_datetime('1900-01-01') + pd.Timedelta(days=cell-2)
                    print(f"  → Potentiel Excel serial: {cell} = {excel_date}")
                    if 1960 <= excel_date.year <= 2030:
                        return i
            except:
                pass
        
        # Test 3: Si c'est une chaîne
        if isinstance(cell, str):
            cell_clean = str(cell).strip()
            # Patterns de date
            date_patterns = ['1960', '1970', '1980', '1990', '2000', '2010', '2020', 'M01', 'M1', 'Jan']
            if any(pattern in cell_clean for pattern in date_patterns):
                print(f"  → Pattern de date détecté: {cell_clean}")
                return i
    
    print("Aucune ligne de date claire trouvée, utilisation ligne 1 par défaut")
    return 1

def improved_date_parser(date_value):
    """Parser de date amélioré"""
    try:
        # Cas 1: Déjà un Timestamp
        if isinstance(date_value, pd.Timestamp):
            return date_value
        
        # Cas 2: Nombre (Excel serial date)
        if isinstance(date_value, (int, float)) and not pd.isna(date_value):
            try:
                if 1 <= date_value <= 100000:
                    excel_date = pd.to_datetime('1900-01-01') + pd.Timedelta(days=date_value-2)
                    if 1960 <= excel_date.year <= 2030:
                        return excel_date
            except:
                pass
        
        # Cas 3: Chaîne de caractères
        if isinstance(date_value, str):
            date_str = date_value.strip()
            
            # Format YYYY_M_MM (ex: 1960_M_01)
            if '_M_' in date_str:
                parts = date_str.split('_M_')
                if len(parts) == 2:
                    year = int(parts[0])
                    month = int(parts[1])
                    return pd.to_datetime(f"{year}-{month:02d}-01")
            
            # Format YYYYMM (ex: 196001)
            elif len(date_str) == 6 and date_str.isdigit():
                year = int(date_str[:4])
                month = int(date_str[4:])
                if 1 <= month <= 12:
                    return pd.to_datetime(f"{year}-{month:02d}-01")
            
            # Format YYYY-MM (ex: 1960-01)
            elif '-' in date_str and len(date_str.split('-')) == 2:
                year, month = date_str.split('-')
                return pd.to_datetime(f"{year}-{month.zfill(2)}-01")
            
            # Essayer conversion directe pandas
            else:
                return pd.to_datetime(date_str, errors='coerce')
        
        return pd.NaT
        
    except Exception as e:
        print(f"Erreur parsing date {date_value}: {e}")
        return pd.NaT

def read_and_process_data_improved(excel_file, sheet_name, start_year=1960):
    """Version améliorée de lecture des données"""
    print(f"\n=== LECTURE AMÉLIORÉE DES DONNÉES ===")
    
    # 1. Diagnostic structure
    df_debug = debug_excel_structure(excel_file, sheet_name)
    
    # 2. Trouver ligne de dates
    date_row = find_date_row_improved(df_debug)
    
    # 3. Lire toutes les données à partir de la ligne de dates
    df_full = pd.read_excel(excel_file, sheet_name=sheet_name, header=None, skiprows=date_row)
    
    print(f"Données extraites: {df_full.shape}")
    
    # 4. Créer noms de colonnes
    column_names = ['Date'] + [f"Unnamed: {i}" for i in range(1, df_full.shape[1])]
    df_full.columns = column_names[:df_full.shape[1]]
    
    # 5. Traiter la colonne Date avec parser amélioré
    print("Conversion des dates...")
    df_full['Date_Parsed'] = df_full['Date'].apply(improved_date_parser)
    
    # Debug: afficher quelques dates converties
    print("\nExemples de conversion de dates:")
    for i in range(min(10, len(df_full))):
        original = df_full.iloc[i]['Date']
        parsed = df_full.iloc[i]['Date_Parsed']
        print(f"  {repr(original)} → {parsed}")
    
    # 6. Filtrer les dates valides
    df_full = df_full.dropna(subset=['Date_Parsed'])
    df_full['Date'] = df_full['Date_Parsed']
    df_full = df_full.drop('Date_Parsed', axis=1)
    
    # 7. Filtrer par année
    if not df_full.empty:
        df_full = df_full[df_full['Date'].dt.year >= start_year]
        print(f"Période filtrée: {df_full['Date'].min()} à {df_full['Date'].max()}")
        print(f"Lignes après filtrage: {len(df_full)}")
    else:
        print("Aucune date valide trouvée!")
    
    return df_full

def convert_to_long_format_improved(df_data):
    """Convertit en format long avec validation améliorée"""
    print(f"\n=== CONVERSION FORMAT LONG AMÉLIORÉE ===")
    
    if df_data.empty:
        raise Exception("DataFrame vide en entrée")
    
    all_data = []
    successful_columns = 0
    
    # Traiter chaque colonne de matière première
    for col in df_data.columns:
        if col == 'Date':
            continue
        
        if col not in COMPLETE_COLUMN_MAPPING:
            continue
        
        # Récupérer les informations de mapping
        english_name, french_name, unit = COMPLETE_COLUMN_MAPPING[col]
        
        # Créer le sous-dataset
        col_data = df_data[['Date', col]].copy()
        
        # Nettoyer les données
        col_data = col_data.dropna(subset=[col])
        
        # Debug: voir quelques valeurs avant conversion
        print(f"\nTraitement {french_name}:")
        print(f"  Valeurs brutes (5 premiers): {col_data[col].head().tolist()}")
        
        # Convertir en numérique avec plus de tolérance
        col_data['Prix'] = pd.to_numeric(col_data[col], errors='coerce')
        
        # Retirer les prix <= 0 ou aberrants
        col_data = col_data[(col_data['Prix'] > 0) & (col_data['Prix'] < 1e6)]
        
        print(f"  Données valides: {len(col_data)}")
        
        if len(col_data) == 0:
            continue
        
        # Ajouter métadonnées
        col_data['Matiere_Premiere_EN'] = english_name
        col_data['Matiere_Premiere_FR'] = french_name
        col_data['Unite_EN'] = unit
        col_data['Unite_FR'] = unit
        col_data['Year'] = col_data['Date'].dt.year
        col_data['Month'] = col_data['Date'].dt.month
        col_data['Source'] = "World Bank - Pink Sheet"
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
        successful_columns += 1
        
        print(f"  ✓ {french_name}: {len(col_data)} enregistrements")
    
    if not all_data:
        raise Exception(f"Aucune donnée extraite (colonnes testées: {successful_columns})")
    
    # Combiner toutes les données
    final_df = pd.concat(all_data, ignore_index=True)
    final_df = final_df.fillna({'Variation_Mensuelle': 0, 'Variation_Annuelle': 0})
    
    # Trier
    final_df = final_df.sort_values(['Matiere_Premiere_FR', 'Date'])
    
    print(f"\n=== RÉSULTAT FINAL ===")
    print(f"Total enregistrements: {len(final_df)}")
    print(f"Matières premières: {final_df['Matiere_Premiere_FR'].nunique()}")
    print(f"Période: {final_df['Date'].min()} à {final_df['Date'].max()}")
    
    return final_df

def get_world_bank_commodities_monthly(start_year=1960):
    """Fonction principale corrigée"""
    try:
        print("=== EXTRACTION MATIÈRES PREMIÈRES CORRIGÉE V2 ===")
        print(f"Période demandée: depuis {start_year}")
        
        # 1. Télécharger
        excel_file = download_wb_pink_sheet()
        
        # 2. Trouver feuille
        sheet_priorities = ["Monthly Prices", "Monthly", "Data", "Prices"]
        sheet_name = None
        
        for name in sheet_priorities:
            if name in excel_file.sheet_names:
                sheet_name = name
                break
        
        if not sheet_name:
            sheet_name = excel_file.sheet_names[0]
        
        print(f"Feuille utilisée: {sheet_name}")
        
        # 3. Lire avec méthode améliorée
        df_data = read_and_process_data_improved(excel_file, sheet_name, start_year)
        
        # 4. Convertir avec validation
        df_final = convert_to_long_format_improved(df_data)
        
        print(f"\n✅ SUCCÈS: {len(df_final)} enregistrements")
        print(f"📊 {df_final['Matiere_Premiere_FR'].nunique()} matières premières")
        
        return df_final
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()