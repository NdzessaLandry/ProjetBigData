# C:\econ_dashboard\sources\wb_pinksheet_corrected.py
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

def find_data_sheet(excel_file):
    """Trouve la feuille contenant les données mensuelles"""
    print(f"Feuilles disponibles: {excel_file.sheet_names}")
    
    # Ordre de priorité pour les feuilles
    sheet_priorities = ["Monthly Prices", "Monthly", "Data", "Prices"]
    
    for sheet_name in sheet_priorities:
        if sheet_name in excel_file.sheet_names:
            print(f"Feuille sélectionnée: {sheet_name}")
            return sheet_name
    
    # Utiliser la première feuille par défaut
    selected_sheet = excel_file.sheet_names[0]
    print(f"Feuille par défaut: {selected_sheet}")
    return selected_sheet

def read_and_process_data(excel_file, sheet_name, start_year=1960):
    """Lit et traite les données du Pink Sheet"""
    print(f"Lecture de la feuille: {sheet_name}")
    
    # Lire toutes les données sans spécifier d'en-tête
    df_raw = pd.read_excel(excel_file, sheet_name=sheet_name, header=None)
    print(f"Dimensions données brutes: {df_raw.shape}")
    
    # Chercher la ligne qui contient les dates (commence généralement par 1960M1 ou similar)
    date_row = None
    for i in range(min(20, len(df_raw))):
        first_cell = str(df_raw.iloc[i, 0])
        if any(pattern in first_cell for pattern in ['1960', '1970', 'M01', 'M1']):
            date_row = i
            print(f"Ligne de dates trouvée: {i}")
            break
    
    if date_row is None:
        raise Exception("Impossible de trouver la ligne de dates")
    
    # Extraire les données à partir de la ligne de dates
    df_data = df_raw.iloc[date_row:].copy()
    
    # Réinitialiser l'index et créer des noms de colonnes
    df_data = df_data.reset_index(drop=True)
    
    # Créer les noms de colonnes
    column_names = ['Date']
    for i in range(1, df_data.shape[1]):
        column_names.append(f"Unnamed: {i}")
    
    df_data.columns = column_names[:df_data.shape[1]]
    
    print(f"Colonnes créées: {df_data.columns[:10].tolist()}")
    print(f"Total colonnes: {len(df_data.columns)}")
    
    return df_data

def clean_and_convert_data(df_data, start_year=1960):
    """Nettoie et convertit les données"""
    print("Nettoyage et conversion des données...")
    
    # Nettoyer la colonne Date
    df_data['Date'] = df_data['Date'].astype(str)
    
    # Fonction pour convertir les dates du format Pink Sheet
    def parse_pink_sheet_date(date_str):
        try:
            date_str = str(date_str).strip()
            
            # Format YYYY_M_MM (ex: 1960_M_01)
            if '_M_' in date_str:
                parts = date_str.split('_M_')
                year = int(parts[0])
                month = int(parts[1])
                return pd.to_datetime(f"{year}-{month:02d}-01")
            
            # Format YYYYMM (ex: 196001)
            elif len(date_str) == 6 and date_str.isdigit():
                year = int(date_str[:4])
                month = int(date_str[4:])
                return pd.to_datetime(f"{year}-{month:02d}-01")
            
            # Format YYYY-MM (ex: 1960-01)
            elif '-' in date_str and len(date_str.split('-')) == 2:
                year, month = date_str.split('-')
                return pd.to_datetime(f"{year}-{month.zfill(2)}-01")
            
            # Essayer conversion directe
            else:
                return pd.to_datetime(date_str, errors='coerce')
                
        except:
            return pd.NaT
    
    # Appliquer la conversion de date
    df_data['Date'] = df_data['Date'].apply(parse_pink_sheet_date)
    
    # Supprimer les lignes sans date valide
    df_data = df_data.dropna(subset=['Date'])
    
    # Filtrer par année de début
    df_data = df_data[df_data['Date'].dt.year >= start_year]
    
    print(f"Période des données: {df_data['Date'].min()} à {df_data['Date'].max()}")
    print(f"Nombre de lignes après filtrage: {len(df_data)}")
    
    return df_data

def convert_to_long_format(df_data):
    """Convertit en format long avec les vrais noms"""
    print("Conversion en format long avec mapping complet...")
    
    all_data = []
    
    # Traiter chaque colonne de matière première
    for col in df_data.columns:
        if col == 'Date':
            continue
        
        if col not in COMPLETE_COLUMN_MAPPING:
            print(f"Colonne ignorée (pas de mapping): {col}")
            continue
        
        # Récupérer les informations de mapping
        english_name, french_name, unit = COMPLETE_COLUMN_MAPPING[col]
        
        # Créer le sous-dataset
        col_data = df_data[['Date', col]].copy()
        col_data = col_data.dropna(subset=[col])
        
        # Convertir en numérique
        col_data['Prix'] = pd.to_numeric(col_data[col], errors='coerce')
        col_data = col_data.dropna(subset=['Prix'])
        
        if len(col_data) == 0:
            print(f"Pas de données valides pour {english_name}")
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
        
        # Calculer variations (trier d'abord par date)
        col_data = col_data.sort_values('Date')
        col_data['Variation_Mensuelle'] = col_data['Prix'].pct_change() * 100
        col_data['Variation_Annuelle'] = col_data['Prix'].pct_change(periods=12) * 100
        
        # Ajouter à la liste
        final_columns = [
            'Matiere_Premiere_FR', 'Matiere_Premiere_EN', 'Date', 'Year', 'Month', 
            'Prix', 'Unite_FR', 'Unite_EN', 'Variation_Mensuelle', 'Variation_Annuelle', 
            'Source', 'Date_Collecte'
        ]
        
        all_data.append(col_data[final_columns])
        
        print(f"✓ {french_name} ({english_name}): {len(col_data)} points de données")
    
    if not all_data:
        raise Exception("Aucune donnée extraite")
    
    # Combiner toutes les données
    final_df = pd.concat(all_data, ignore_index=True)
    final_df = final_df.fillna({'Variation_Mensuelle': 0, 'Variation_Annuelle': 0})
    
    # Trier par matière première et date
    final_df = final_df.sort_values(['Matiere_Premiere_FR', 'Date'])
    
    print(f"\n=== RÉSULTAT FINAL ===")
    print(f"Total enregistrements: {len(final_df)}")
    print(f"Matières premières: {final_df['Matiere_Premiere_FR'].nunique()}")
    print(f"Période: {final_df['Date'].min()} à {final_df['Date'].max()}")
    
    # Afficher quelques exemples
    print("\nExemples de matières premières:")
    for i, product in enumerate(final_df['Matiere_Premiere_FR'].unique()[:10]):
        print(f"  {i+1}. {product}")
    
    # Vérifier les produits camerounais
    cameroon_products = final_df[final_df['Matiere_Premiere_FR'].str.contains('Cameroun', na=False)]
    if not cameroon_products.empty:
        print(f"\n🇨🇲 Produits camerounais identifiés: {cameroon_products['Matiere_Premiere_FR'].nunique()}")
        for product in cameroon_products['Matiere_Premiere_FR'].unique():
            print(f"  - {product}")
    
    return final_df

def get_world_bank_commodities_monthly(start_year=1960):
    """Fonction principale pour récupérer les matières premières"""
    try:
        print("=== DÉBUT EXTRACTION MATIÈRES PREMIÈRES CORRIGÉE ===")
        print(f"Période demandée: depuis {start_year}")
        
        # 1. Télécharger le fichier
        excel_file = download_wb_pink_sheet()
        
        # 2. Trouver la bonne feuille
        sheet_name = find_data_sheet(excel_file)
        
        # 3. Lire et traiter les données
        df_data = read_and_process_data(excel_file, sheet_name, start_year)
        
        # 4. Nettoyer et convertir
        df_clean = clean_and_convert_data(df_data, start_year)
        
        # 5. Convertir en format long avec mapping complet
        df_final = convert_to_long_format(df_clean)
        
        print(f"\n✅ SUCCÈS: {len(df_final)} enregistrements récupérés")
        print(f"📊 {df_final['Matiere_Premiere_FR'].nunique()} matières premières")
        print(f"📅 Période: {df_final['Date'].min().strftime('%Y-%m')} à {df_final['Date'].max().strftime('%Y-%m')}")
        
        # Statistiques produits camerounais
        cameroon_count = len(df_final[df_final['Matiere_Premiere_FR'].str.contains('Cameroun', na=False)])
        if cameroon_count > 0:
            print(f"🇨🇲 Données camerounaises: {cameroon_count} enregistrements")
        
        return df_final
        
    except Exception as e:
        print(f"❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()