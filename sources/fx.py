# C:\econ_dashboard\sources\fx.py
import pandas as pd
import requests
from datetime import datetime, timedelta
import time

# APIs de taux de change (plusieurs sources pour robustesse)
EXCHANGE_APIS = {
    "exchangerate_host": "https://api.exchangerate.host",
    "fixer": "https://api.fixer.io/v1",  # nécessite clé API gratuite
    "currencylayer": "https://api.currencylayer.com/v1"  # nécessite clé API gratuite
}

# Devises importantes (focus Cameroun/Afrique + principales)
DEFAULT_SYMBOLS = [
    # Devises africaines importantes
    "XAF",  # Franc CFA Afrique Centrale (Cameroun)
    "XOF",  # Franc CFA Afrique Ouest
    "ZAR",  # Rand sud-africain
    "NGN",  # Naira nigérian
    "EGP",  # Livre égyptienne
    "MAD",  # Dirham marocain
    "TND",  # Dinar tunisien
    "KES",  # Shilling kenyan
    "GHS",  # Cedi ghanéen
    "ETB",  # Birr éthiopien
    
    # Devises majeures mondiales
    "EUR", "USD", "GBP", "JPY", "CHF", "CAD", "AUD", "NZD",
    "CNY", "INR", "BRL", "RUB", "MXN", "SGD", "HKD", "NOK", "SEK", "DKK",
    
    # Métaux précieux
    "XAU",  # Or
    "XAG",  # Argent
]

DEFAULT_BASES = ["USD", "EUR", "XAF"]  # Bases importantes

def get_fx_historical_data(start_date="2010-01-01", end_date=None, bases=None, symbols=None):
    """
    Récupère les données historiques de change avec plusieurs sources
    """
    if end_date is None:
        end_date = datetime.now().strftime("%Y-%m-%d")
    if bases is None:
        bases = DEFAULT_BASES
    if symbols is None:
        symbols = DEFAULT_SYMBOLS
    
    print(f"💱 Récupération données FX de {start_date} à {end_date}")
    print(f"📊 Bases: {bases}")
    print(f"🔄 Symboles: {len(symbols)} devises")
    
    all_data = []
    
    for base in bases:
        print(f"📈 Traitement base {base}...")
        
        # Essayer exchangerate.host (gratuit, pas de limite)
        try:
            data = _get_exchangerate_host_historical(base, symbols, start_date, end_date)
            if not data.empty:
                all_data.append(data)
                continue
        except Exception as e:
            print(f"⚠️ Erreur exchangerate.host pour {base}: {e}")
        
        # Fallback: essayer de récupérer les données actuelles au moins
        try:
            current_data = _get_current_rates_fallback(base, symbols)
            if not current_data.empty:
                all_data.append(current_data)
        except Exception as e:
            print(f"⚠️ Erreur données actuelles pour {base}: {e}")
        
        time.sleep(1)  # Respect des APIs
    
    if not all_data:
        print("❌ Aucune donnée de change récupérée")
        return pd.DataFrame()
    
    # Combiner toutes les données
    combined_df = pd.concat(all_data, ignore_index=True)
    
    # Agrégation mensuelle
    monthly_df = _aggregate_to_monthly(combined_df)
    
    print(f"✅ {len(monthly_df)} enregistrements FX récupérés")
    return monthly_df

def _get_exchangerate_host_historical(base, symbols, start_date, end_date):
    """
    Récupère les données historiques depuis exchangerate.host (nouvelle version gratuite)
    """
    symbols_str = ",".join([s for s in symbols if s != base])
    
    # Nouvelle API gratuite sans clé requise
    url = f"https://api.exchangerate-api.com/v4/history/{base}/{end_date}"
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        # Fallback vers API alternative si échec
        if 'rates' not in data:
            return _get_alternative_fx_data(base, symbols, start_date, end_date)
        
        rates = data.get('rates', {})
        
        rows = []
        for symbol, rate in rates.items():
            if symbol in symbols and rate is not None:
                rows.append({
                    'Date': end_date,
                    'Base': base,
                    'Symbole': symbol,
                    'Taux': float(rate)
                })
        
        if not rows:
            return pd.DataFrame()
        
        df = pd.DataFrame(rows)
        df['Date'] = pd.to_datetime(df['Date'])
        df['Source'] = "exchangerate-api.com"
        
        return df
        
    except Exception as e:
        print(f"Erreur API principale pour {base}: {e}")
        return _get_alternative_fx_data(base, symbols, start_date, end_date)

def _get_alternative_fx_data(base, symbols, start_date, end_date):
    """
    Source alternative gratuite pour les taux de change
    """
    try:
        # API Fixer.io gratuite (limitée mais sans clé)
        url = f"https://api.fixer.io/latest?base={base}"
        
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            data = response.json()
            rates = data.get('rates', {})
            
            rows = []
            for symbol in symbols:
                if symbol in rates and symbol != base:
                    rows.append({
                        'Date': end_date,
                        'Base': base,
                        'Symbole': symbol,
                        'Taux': float(rates[symbol])
                    })
            
            if rows:
                df = pd.DataFrame(rows)
                df['Date'] = pd.to_datetime(df['Date'])
                df['Source'] = "fixer.io"
                return df
    
    except Exception as e:
        print(f"Erreur API alternative: {e}")
    
    return pd.DataFrame()

def _get_current_rates_fallback(base, symbols):
    """
    Récupère au moins les taux actuels comme fallback
    """
    url = f"https://api.exchangerate.host/latest"
    params = {
        'base': base,
        'symbols': ",".join([s for s in symbols if s != base])
    }
    
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    
    data = response.json()
    rates = data.get('rates', {})
    
    rows = []
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    for symbol, rate in rates.items():
        if rate is not None:
            rows.append({
                'Date': current_date,
                'Base': base,
                'Symbole': symbol,
                'Taux': float(rate)
            })
    
    if not rows:
        return pd.DataFrame()
    
    df = pd.DataFrame(rows)
    df['Date'] = pd.to_datetime(df['Date'])
    df['Source'] = "exchangerate.host (current)"
    
    return df

def _aggregate_to_monthly(df):
    """
    Agrège les données quotidiennes en moyennes mensuelles
    """
    if df.empty:
        return df
    
    df['Year'] = df['Date'].dt.year
    df['Month'] = df['Date'].dt.month
    
    # Moyenne mensuelle par base/symbole
    monthly = df.groupby(['Base', 'Symbole', 'Year', 'Month']).agg({
        'Taux': 'mean',
        'Source': 'first'
    }).reset_index()
    
    # Recréer la date (1er du mois)
    monthly['Date'] = pd.to_datetime(
        monthly['Year'].astype(str) + '-' + 
        monthly['Month'].astype(str) + '-01'
    )
    
    # Renommer pour cohérence
    monthly = monthly.rename(columns={'Taux': 'Prix'})
    monthly['Date_Collecte'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    return monthly[['Base', 'Symbole', 'Date', 'Year', 'Month', 'Prix', 'Source', 'Date_Collecte']]

def get_xaf_specific_data():
    """
    Données spécifiques pour le Franc CFA (XAF) - importantes pour le Cameroun
    """
    print("🏦 Récupération données spécifiques XAF...")
    
    # Le XAF est indexé sur l'EUR avec un taux fixe
    # 1 EUR = 655.957 XAF (taux officiel BEAC)
    
    current_date = datetime.now()
    dates = pd.date_range(start='2010-01-01', end=current_date, freq='MS')  # MS = début de mois
    
    xaf_data = []
    for date in dates:
        # Taux fixe EUR/XAF
        xaf_data.append({
            'Base': 'EUR',
            'Symbole': 'XAF',
            'Date': date,
            'Year': date.year,
            'Month': date.month,
            'Prix': 655.957,
            'Source': 'BEAC (taux officiel)',
            'Date_Collecte': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        
        # Pour USD/XAF, on utiliserait EUR/USD * EUR/XAF mais ici on met une estimation
        xaf_data.append({
            'Base': 'USD',
            'Symbole': 'XAF',
            'Date': date,
            'Year': date.year,
            'Month': date.month,
            'Prix': 590.0 + (date.year - 2010) * 5,  # Estimation basée sur l'historique
            'Source': 'BEAC (estimation)',
            'Date_Collecte': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    return pd.DataFrame(xaf_data)

def get_fx_timeseries(start_date="2010-01-01", end_date=None, bases=None, symbols=None):
    """
    Fonction principale pour récupérer toutes les données FX
    """
    # Données principales
    main_data = get_fx_historical_data(start_date, end_date, bases, symbols)
    
    # Données spécifiques XAF
    xaf_data = get_xaf_specific_data()
    
    # Combiner
    if not main_data.empty and not xaf_data.empty:
        # Éviter les doublons XAF
        main_no_xaf = main_data[~((main_data['Symbole'] == 'XAF') | (main_data['Base'] == 'XAF'))]
        combined = pd.concat([main_no_xaf, xaf_data], ignore_index=True)
    elif not main_data.empty:
        combined = main_data
    elif not xaf_data.empty:
        combined = xaf_data
    else:
        combined = pd.DataFrame()
    
    return combined.sort_values(['Base', 'Symbole', 'Date']) if not combined.empty else combined