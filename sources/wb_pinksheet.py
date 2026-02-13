# C:\econ_dashboard\sources\wb_pinksheet.py
import io, re
import pandas as pd
import requests
from datetime import datetime

# URLs officielles de la Banque Mondiale
WB_COMMODITIES_URLS = {
    "monthly": "https://thedocs.worldbank.org/en/doc/5d903e848db1d1b83e0ec8f744e55570-0350012021/related/CMO-Historical-Data-Monthly.xlsx",
    "annual": "https://thedocs.worldbank.org/en/doc/5d903e848db1d1b83e0ec8f744e55570-0350012021/related/CMO-Historical-Data-Annual.xlsx"
}

# Mapping des produits avec noms français (focus Cameroun)
COMMODITY_MAPPING = {
    # Énergies
    r"Crude oil.*Brent": ("Pétrole Brent", "USD/baril"),
    r"Crude oil.*WTI": ("Pétrole WTI", "USD/baril"),
    r"Crude oil.*Dubai": ("Pétrole Dubai", "USD/baril"),
    r"Natural gas.*Europe": ("Gaz naturel Europe", "USD/mmbtu"),
    r"Natural gas.*US": ("Gaz naturel US", "USD/mmbtu"),
    r"Coal.*": ("Charbon", "USD/mt"),
    
    # Métaux précieux et industriels
    r"Gold": ("Or", "USD/toz"),
    r"Silver": ("Argent", "USD/toz"),
    r"Platinum": ("Platine", "USD/toz"),
    r"Aluminum": ("Aluminium", "USD/mt"),
    r"Copper": ("Cuivre", "USD/mt"),
    r"Iron ore": ("Minerai de fer", "USD/dmtu"),
    r"Lead": ("Plomb", "USD/mt"),
    r"Nickel": ("Nickel", "USD/mt"),
    r"Tin": ("Étain", "USD/mt"),
    r"Zinc": ("Zinc", "USD/mt"),
    
    # Produits agricoles tropicaux (focus Cameroun)
    r"Cocoa": ("Cacao", "USD/mt"),
    r"Coffee.*Robusta": ("Café robusta", "USD/kg"),
    r"Coffee.*Arabica": ("Café arabica", "USD/kg"),
    r"Tea": ("Thé", "USD/kg"),
    r"Sugar": ("Sucre", "USD/kg"),
    
    # Oléagineux et huiles
    r"Palm oil": ("Huile de palme", "USD/mt"),
    r"Soybean oil": ("Huile de soja", "USD/mt"),
    r"Soybeans": ("Soja", "USD/mt"),
    r"Groundnuts": ("Arachides", "USD/mt"),
    r"Coconut oil": ("Huile de coco", "USD/mt"),
    
    # Céréales
    r"Wheat": ("Blé", "USD/mt"),
    r"Rice": ("Riz", "USD/mt"),
    r"Maize": ("Maïs", "USD/mt"),
    r"Barley": ("Orge", "USD/mt"),
    r"Sorghum": ("Sorgho", "USD/mt"),
    
    # Fibres et autres matières agricoles
    r"Cotton": ("Coton", "USD/kg"),
    r"Rubber": ("Caoutchouc", "USD/kg"),
    r"Tobacco": ("Tabac", "USD/mt"),
    r"Wool": ("Laine", "USD/kg"),
    
    # Produits alimentaires
    r"Bananas": ("Banane", "USD/mt"),
    r"Beef": ("Bœuf", "USD/kg"),
    r"Chicken": ("Poulet", "USD/kg"),
    r"Fish": ("Poisson", "USD/kg"),
    r"Orange": ("Oranges", "USD/mt"),
    
    # Bois (important pour le Cameroun)
    r"Sawnwood": ("Bois scié", "USD/m³"),
    r"Logs": ("Bois grume", "USD/m³"),
    
    # Engrais
    r"DAP": ("Engrais DAP", "USD/mt"),
    r"Phosphate rock": ("Phosphate", "USD/mt"),
    r"Potassium chloride": ("Chlorure de potassium", "USD/mt"),
    r"TSP": ("Engrais TSP", "USD/mt"),
    r"Urea": ("Urée", "USD/mt"),
}

def map_commodity_name(column_name):
    """Mappe les noms de colonnes vers les noms français"""
    for pattern, (french_name, unit) in COMMODITY_MAPPING.items():
        if re.search(pattern, str(column_name), re.IGNORECASE):
            return french_name, unit
    return None, None

def download_wb_excel(url_type="monthly", max_retries=3):
    """Télécharge le fichier Excel de la Banque Mondiale"""
    url = WB_COMMODITIES_URLS[url_type]
    
    print(f"Téléchargement {url_type} depuis la Banque Mondiale...")
    
    for attempt in range(max_retries):
        try:
            print(f"Tentative {attempt + 1}/{max_retries}...")
            
            # Headers pour éviter les blocages
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/vnd.ms-excel,*/*',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
            
            response = requests.get(url, headers=headers, timeout=120)
            response.raise_for_status()
            
            print(f"Fichier téléchargé ({len(response.content)} bytes)")
            return pd.ExcelFile(io.BytesIO(response.content))
            
        except Exception as e:
            print(f"Erreur tentative {attempt + 1}: {e}")
            if attempt == max_retries - 1:
                raise Exception(f"Impossible de télécharger après {max_retries} tentatives")
            continue

def process_monthly_data(excel_file):
    """Traite les données mensuelles du Pink Sheet"""
    print("Traitement des données mensuelles...")
    
    # Essayer différents noms d'onglets possibles
    possible_sheets = [
        "Monthly Prices", "Monthly", "Prices", "Data", 
        "Historical Data", "Monthly Data", "Sheet1"
    ]
    
    sheet_name = None
    for name in possible_sheets:
        if name in excel_file.sheet_names:
            sheet_name = name
            break
    
    if not sheet_name:
        sheet_name = excel_file.sheet_names[0]
        print(f"Onglet par défaut utilisé: {sheet_name}")
    else:
        print(f"Onglet trouvé: {sheet_name}")
    
    # Lire les données
    df = pd.read_excel(excel_file, sheet_name=sheet_name)
    print(f"Dimensions du fichier: {df.shape}")
    print(f"Colonnes disponibles: {list(df.columns)[:10]}...")
    
    # Détecter automatiquement la structure
    date_info = detect_date_structure(df)
    if not date_info:
        raise Exception("Structure de date non détectée")
    
    return process_commodity_dataframe(df, date_info)

def detect_date_structure(df):
    """Détecte automatiquement la structure des dates"""
    print("Détection de la structure des dates...")
    
    # Méthode 1: Chercher une colonne qui ressemble à des dates
    for col in df.columns:
        if any(word in str(col).lower() for word in ['date', 'time', 'period']):
            try:
                # Tester si c'est vraiment des dates
                sample = df[col].dropna().head(10)
                test_dates = pd.to_datetime(sample, errors='coerce')
                if test_dates.notna().sum() >= 5:
                    print(f"Colonne de date trouvée: {col}")
                    return {'type': 'single_column', 'column': col}
            except:
                continue
    
    # Méthode 2: Chercher Year + Month
    year_col = None
    month_col = None
    
    for col in df.columns:
        col_str = str(col).lower()
        if col_str in ['year', 'yr', 'année']:
            year_col = col
        elif col_str in ['month', 'mois', 'mo']:
            month_col = col
    
    if year_col and month_col:
        print(f"Colonnes Year/Month trouvées: {year_col}, {month_col}")
        return {'type': 'year_month', 'year_col': year_col, 'month_col': month_col}
    
    # Méthode 3: Examiner la première colonne
    first_col = df.columns[0]
    try:
        sample = df[first_col].dropna().astype(str).head(20)
        
        # Tester formats de date courants
        date_patterns = [
            r'^\d{4}-\d{1,2}$',  # 2024-1
            r'^\d{4}M\d{1,2}$',  # 2024M1
            r'^\d{1,2}/\d{4}$',  # 1/2024
        ]
        
        for pattern in date_patterns:
            if any(re.match(pattern, str(val)) for val in sample):
                print(f"Format de date détecté dans {first_col}: {pattern}")
                return {'type': 'formatted_date', 'column': first_col, 'pattern': pattern}
    except:
        pass
    
    # Méthode 4: Utiliser l'index si il contient des dates
    try:
        index_dates = pd.to_datetime(df.index, errors='coerce')
        if index_dates.notna().sum() > len(df) * 0.5:
            print("Dates trouvées dans l'index")
            return {'type': 'index_dates'}
    except:
        pass
    
    print("Aucune structure de date détectée")
    return None

def process_commodity_dataframe(df, date_info):
    """Traite le DataFrame selon la structure détectée"""
    print("Traitement du DataFrame...")
    
    # Créer une colonne Date standardisée
    if date_info['type'] == 'single_column':
        df['Date'] = pd.to_datetime(df[date_info['column']], errors='coerce')
    
    elif date_info['type'] == 'year_month':
        df['Date'] = pd.to_datetime(
            df[date_info['year_col']].astype(str) + '-' + 
            df[date_info['month_col']].astype(str) + '-01',
            errors='coerce'
        )
    
    elif date_info['type'] == 'formatted_date':
        col = date_info['column']
        # Conversion selon le pattern détecté
        df['Date'] = df[col].astype(str).apply(convert_formatted_date)
    
    elif date_info['type'] == 'index_dates':
        df['Date'] = pd.to_datetime(df.index, errors='coerce')
    
    # Nettoyer les dates
    df = df.dropna(subset=['Date'])
    df = df[df['Date'].notna()]
    
    print(f"Période des données: {df['Date'].min()} à {df['Date'].max()}")
    
    # Identifier les colonnes de prix
    price_columns = identify_price_columns(df, date_info)
    
    if not price_columns:
        raise Exception("Aucune colonne de prix identifiée")
    
    print(f"{len(price_columns)} colonnes de prix identifiées")
    
    # Convertir en format long
    return convert_to_long_format(df, price_columns)

def convert_formatted_date(date_str):
    """Convertit différents formats de date"""
    try:
        if 'M' in str(date_str):
            # Format 2024M1
            year, month = str(date_str).split('M')
            return pd.to_datetime(f"{year}-{month}-01")
        elif '/' in str(date_str):
            # Format 1/2024
            parts = str(date_str).split('/')
            if len(parts) == 2:
                month, year = parts
                return pd.to_datetime(f"{year}-{month}-01")
        elif '-' in str(date_str):
            # Format 2024-1
            year, month = str(date_str).split('-')
            return pd.to_datetime(f"{year}-{month}-01")
    except:
        pass
    return pd.NaT

def identify_price_columns(df, date_info):
    """Identifie les colonnes contenant les prix"""
    exclude_cols = {'Date'}
    
    if date_info['type'] == 'single_column':
        exclude_cols.add(date_info['column'])
    elif date_info['type'] == 'year_month':
        exclude_cols.update({date_info['year_col'], date_info['month_col']})
    elif date_info['type'] == 'formatted_date':
        exclude_cols.add(date_info['column'])
    
    price_columns = []
    
    for col in df.columns:
        if col in exclude_cols:
            continue
        
        # Tester si la colonne contient des données numériques
        try:
            numeric_data = pd.to_numeric(df[col], errors='coerce')
            if numeric_data.notna().sum() > len(df) * 0.1:  # Au moins 10% de données valides
                price_columns.append(col)
        except:
            continue
    
    return price_columns

def convert_to_long_format(df, price_columns):
    """Convertit en format long avec mapping des noms"""
    print("Conversion en format long...")
    
    all_data = []
    
    for col in price_columns:
        # Obtenir le mapping français
        french_name, unit = map_commodity_name(col)
        
        if not french_name:
            # Utiliser le nom original si pas de mapping
            french_name = str(col)[:50]
            unit = "USD"
        
        # Créer le sous-dataset
        col_data = df[['Date', col]].copy()
        col_data = col_data.dropna(subset=[col])
        col_data['Prix'] = pd.to_numeric(col_data[col], errors='coerce')
        col_data = col_data.dropna(subset=['Prix'])
        
        if len(col_data) == 0:
            continue
        
        # Ajouter les métadonnées
        col_data['Matiere_Premiere_FR'] = french_name
        col_data['Matiere_Premiere_EN'] = str(col)
        col_data['Unite_FR'] = unit
        col_data['Year'] = col_data['Date'].dt.year
        col_data['Month'] = col_data['Date'].dt.month
        col_data['Source'] = "World Bank - Pink Sheet"
        col_data['Date_Collecte'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        all_data.append(col_data[['Matiere_Premiere_FR', 'Matiere_Premiere_EN', 'Date', 
                                 'Year', 'Month', 'Prix', 'Unite_FR', 'Source', 'Date_Collecte']])
        
        print(f"  ✓ {french_name}: {len(col_data)} données")
    
    if not all_data:
        raise Exception("Aucune donnée de prix valide trouvée")
    
    # Combiner toutes les données
    final_df = pd.concat(all_data, ignore_index=True)
    final_df = final_df.sort_values(['Matiere_Premiere_FR', 'Date'])
    
    # Calculer les variations
    print("Calcul des variations...")
    final_df['Variation_Mensuelle'] = 0.0
    final_df['Variation_Annuelle'] = 0.0
    
    for commodity in final_df['Matiere_Premiere_FR'].unique():
        mask = final_df['Matiere_Premiere_FR'] == commodity
        subset = final_df[mask].copy().sort_values('Date')
        
        # Variation mensuelle
        subset['Variation_Mensuelle'] = subset['Prix'].pct_change() * 100
        # Variation annuelle (12 mois)
        subset['Variation_Annuelle'] = subset['Prix'].pct_change(periods=12) * 100
        
        final_df.loc[mask, 'Variation_Mensuelle'] = subset['Variation_Mensuelle'].values
        final_df.loc[mask, 'Variation_Annuelle'] = subset['Variation_Annuelle'].values
    
    # Remplacer NaN par 0
    final_df['Variation_Mensuelle'] = final_df['Variation_Mensuelle'].fillna(0)
    final_df['Variation_Annuelle'] = final_df['Variation_Annuelle'].fillna(0)
    
    print(f"✅ {len(final_df)} enregistrements pour {final_df['Matiere_Premiere_FR'].nunique()} matières premières")
    
    return final_df

def get_world_bank_commodities_monthly(start_year=2000):
    """Fonction principale pour récupérer les données de matières premières"""
    try:
        # Télécharger le fichier mensuel
        excel_file = download_wb_excel("monthly")
        
        # Traiter les données
        df = process_monthly_data(excel_file)
        
        # Filtrer par année de début
        df = df[df['Year'] >= start_year]
        
        print(f"✅ Données récupérées: {len(df)} enregistrements depuis {start_year}")
        print(f"📈 Matières premières: {', '.join(df['Matiere_Premiere_FR'].unique()[:10])}...")
        
        return df
        
    except Exception as e:
        print(f"❌ Erreur récupération matières premières: {e}")
        return pd.DataFrame()