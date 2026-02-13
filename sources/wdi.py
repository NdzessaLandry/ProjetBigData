# C:\econ_dashboard\sources\wdi.py
import pandas as pd
import requests
import time
from datetime import datetime

# Pays étendus avec focus Afrique/Cameroun
EXTENDED_COUNTRIES = {
    # Focus principal
    "WLD": "Monde",
    "CMR": "Cameroun",
    
    # Afrique Centrale (CEMAC)
    "CAF": "République Centrafricaine", 
    "TCD": "Tchad",
    "COG": "Congo",
    "COD": "RD Congo",
    "GNQ": "Guinée Équatoriale",
    "GAB": "Gabon",
    
    # Afrique de l'Ouest (UEMOA + autres)
    "NGA": "Nigeria",
    "GHA": "Ghana",
    "CIV": "Côte d'Ivoire",
    "SEN": "Sénégal",
    "BFA": "Burkina Faso",
    "MLI": "Mali",
    "NER": "Niger",
    "BEN": "Bénin",
    "TGO": "Togo",
    "GIN": "Guinée",
    "LBR": "Liberia",
    "SLE": "Sierra Leone",
    "CPV": "Cap-Vert",
    "GMB": "Gambie",
    "GNB": "Guinée-Bissau",
    "MRT": "Mauritanie",
    
    # Afrique de l'Est
    "KEN": "Kenya",
    "ETH": "Éthiopie", 
    "TZA": "Tanzanie",
    "UGA": "Ouganda",
    "RWA": "Rwanda",
    "BDI": "Burundi",
    "DJI": "Djibouti",
    "ERI": "Érythrée",
    "SOM": "Somalie",
    "SSD": "Soudan du Sud",
    "SDN": "Soudan",
    
    # Afrique du Nord
    "EGY": "Égypte",
    "MAR": "Maroc", 
    "TUN": "Tunisie",
    "DZA": "Algérie",
    "LBY": "Libye",
    
    # Afrique Australe
    "ZAF": "Afrique du Sud",
    "BWA": "Botswana",
    "NAM": "Namibie",
    "ZWE": "Zimbabwe", 
    "ZMB": "Zambie",
    "MWI": "Malawi",
    "MOZ": "Mozambique",
    "SWZ": "Eswatini",
    "LSO": "Lesotho",
    "MDG": "Madagascar",
    "MUS": "Maurice",
    "SYC": "Seychelles",
    "COM": "Comores",
    
    # Grandes économies mondiales
    "USA": "États-Unis",
    "CHN": "Chine", 
    "JPN": "Japon",
    "DEU": "Allemagne",
    "GBR": "Royaume-Uni",
    "FRA": "France",
    "ITA": "Italie",
    "BRA": "Brésil",
    "IND": "Inde",
    "CAN": "Canada",
    "RUS": "Russie",
    "AUS": "Australie",
    "ESP": "Espagne",
    "MEX": "Mexique",
    "IDN": "Indonésie",
    "NLD": "Pays-Bas",
    "SAU": "Arabie Saoudite",
    "TUR": "Turquie",
    "CHE": "Suisse",
}

# Indicateurs économiques étendus avec focus développement
EXTENDED_INDICATORS = {
    # Croissance et production
    "NY.GDP.MKTP.KD.ZG": "Croissance PIB réel (%)",
    "NY.GDP.PCAP.CD": "PIB par habitant (USD courants)",
    "NY.GDP.PCAP.KD": "PIB par habitant (USD constants 2015)",
    "NY.GDP.PCAP.KD.ZG": "Croissance PIB par habitant (%)",
    "NY.GDP.MKTP.CD": "PIB nominal (USD courants)",
    "NY.GDP.MKTP.KD": "PIB réel (USD constants 2015)",
    
    # Secteurs économiques
    "NV.AGR.TOTL.ZS": "Agriculture, valeur ajoutée (% PIB)",
    "NV.IND.TOTL.ZS": "Industrie, valeur ajoutée (% PIB)", 
    "NV.SRV.TOTL.ZS": "Services, valeur ajoutée (% PIB)",
    "NV.IND.MANF.ZS": "Industries manufacturières (% PIB)",
    
    # Prix et inflation
    "FP.CPI.TOTL.ZG": "Inflation, prix à la consommation (%)",
    "FP.WPI.TOTL": "Indice des prix de gros",
    
    # Commerce international
    "NE.TRD.GNFS.ZS": "Commerce (% PIB)",
    "NE.EXP.GNFS.ZS": "Exportations biens et services (% PIB)",
    "NE.IMP.GNFS.ZS": "Importations biens et services (% PIB)",
    "BN.CAB.XOKA.GD.ZS": "Solde compte courant (% PIB)",
    "BX.KLT.DINV.WD.GD.ZS": "IDE, entrées nettes (% PIB)",
    "DT.DOD.DECT.CD": "Dette extérieure totale (USD courants)",
    
    # Finances publiques
    "GC.REV.XGRT.GD.ZS": "Recettes publiques hors dons (% PIB)",
    "GC.XPN.TOTL.GD.ZS": "Dépenses publiques (% PIB)",
    "GC.BAL.CASH.GD.ZS": "Solde budgétaire (% PIB)",
    "GC.DOD.TOTL.GD.ZS": "Dette publique brute (% PIB)",
    "GC.TAX.TOTL.GD.ZS": "Recettes fiscales (% PIB)",
    
    # Monnaie et finance
    "FR.INR.RINR": "Taux d'intérêt réel (%)",
    "FM.LBL.BMNY.GD.ZS": "Masse monétaire large (% PIB)",
    "FS.AST.DOMS.GD.ZS": "Crédit intérieur secteur privé (% PIB)",
    
    # Population et démographie
    "SP.POP.TOTL": "Population totale",
    "SP.POP.GROW": "Croissance démographique (%)",
    "SP.URB.TOTL.IN.ZS": "Population urbaine (%)",
    "SP.RUR.TOTL.ZS": "Population rurale (% total)",
    "SP.DYN.LE00.IN": "Espérance de vie à la naissance",
    "SP.DYN.TFRT.IN": "Taux de fécondité",
    "SP.DYN.IMRT.IN": "Taux de mortalité infantile",
    
    # Éducation
    "SE.PRM.NENR": "Taux net scolarisation primaire (%)",
    "SE.SEC.NENR": "Taux net scolarisation secondaire (%)",
    "SE.TER.ENRR": "Taux brut scolarisation supérieure (%)",
    "SE.ADT.LITR.ZS": "Taux d'alphabétisation adulte (%)",
    "SE.XPD.TOTL.GD.ZS": "Dépenses d'éducation (% PIB)",
    
    # Santé
    "SH.XPD.CHEX.GD.ZS": "Dépenses de santé (% PIB)",
    "SH.MED.BEDS.ZS": "Lits d'hôpital (pour 1000 hab.)",
    "SH.STA.MALN.ZS": "Malnutrition (%)",
    "SH.IMM.MEAS": "Vaccination rougeole (%)",
    
    # Emploi et travail
    "SL.UEM.TOTL.ZS": "Taux de chômage (%)",
    "SL.TLF.CACT.ZS": "Taux d'activité (%)",
    "SL.AGR.EMPL.ZS": "Emploi agriculture (% total)",
    "SL.IND.EMPL.ZS": "Emploi industrie (% total)",
    "SL.SRV.EMPL.ZS": "Emploi services (% total)",
    
    # Pauvreté et inégalités
    "SI.POV.DDAY": "Pauvreté 2,15$ par jour (%)",
    "SI.POV.UMIC": "Pauvreté seuil pays revenu moyen (%)",
    "SI.POV.GINI": "Indice de Gini",
    
    # Infrastructure et technologie
    "IT.NET.USER.ZS": "Utilisateurs Internet (%)",
    "IT.CEL.SETS.P2": "Abonnements mobiles (pour 100 hab.)",
    "EG.ELC.ACCS.ZS": "Accès électricité (%)",
    "IS.ROD.PAVE.ZS": "Routes pavées (%)",
    "IS.AIR.PSGR": "Transport aérien passagers",
    
    # Environnement
    "EN.ATM.CO2E.PC": "Émissions CO2 par habitant",
    "AG.LND.FRST.ZS": "Superficie forestière (%)",
    "AG.LND.ARBL.ZS": "Terres arables (%)",
    "ER.H2O.FWTL.ZS": "Prélèvements eau douce (%)",
    
    # Agriculture et ressources naturelles
    "AG.PRD.CREL.MT": "Production céréalière (tonnes)",
    "AG.YLD.CREL.KG": "Rendement céréalier (kg/hectare)",
    "NY.GDP.PETR.RT.ZS": "Rentes pétrole (% PIB)",
    "NY.GDP.MINR.RT.ZS": "Rentes minières (% PIB)",
    "NY.GDP.FRST.RT.ZS": "Rentes forestières (% PIB)",
    
    # Gouvernance (si disponible)
    "IQ.CPA.PUBS.XQ": "Gestion secteur public",
    "IQ.CPA.TRAN.XQ": "Transparence et redevabilité",
}

def get_wdi_data(countries=None, indicators=None, start_year=1990, end_year=2024, max_retries=3):
    """
    Récupère les données WDI de la Banque Mondiale de façon robuste
    """
    if countries is None:
        countries = EXTENDED_COUNTRIES
    if indicators is None:
        indicators = EXTENDED_INDICATORS
    
    print(f"🌍 Récupération WDI: {len(countries)} pays, {len(indicators)} indicateurs")
    print(f"📅 Période: {start_year}-{end_year}")
    
    all_data = []
    total_requests = len(countries) * len(indicators)
    current_request = 0
    
    for country_code, country_name in countries.items():
        print(f"🏛️ Traitement {country_name} ({country_code})...")
        
        for indicator_code, indicator_name in indicators.items():
            current_request += 1
            
            if current_request % 50 == 0:
                print(f"   Progression: {current_request}/{total_requests}")
            
            for attempt in range(max_retries):
                try:
                    url = f"https://api.worldbank.org/v2/country/{country_code}/indicator/{indicator_code}"
                    params = {
                        'date': f'{start_year}:{end_year}',
                        'format': 'json',
                        'per_page': '500'
                    }
                    
                    response = requests.get(url, params=params, timeout=30)
                    response.raise_for_status()
                    
                    data = response.json()
                    
                    if len(data) > 1 and data[1]:
                        for item in data[1]:
                            if item.get('value') is not None:
                                all_data.append({
                                    'Pays_Code': country_code,
                                    'Pays': country_name,
                                    'Indicateur_Code': indicator_code,
                                    'Indicateur': indicator_name,
                                    'Annee': int(item['date']),
                                    'Valeur': float(item['value']),
                                    'Source': 'Banque Mondiale - WDI',
                                    'Date_Collecte': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                                })
                    
                    break  # Succès, sortir de la boucle retry
                    
                except Exception as e:
                    if attempt == max_retries - 1:
                        print(f"   ❌ Échec {indicator_name} pour {country_name}: {e}")
                    else:
                        time.sleep(1)  # Attendre avant retry
                        continue
            
            time.sleep(0.1)  # Respect API limits
    
    if not all_data:
        print("❌ Aucune donnée WDI récupérée")
        return pd.DataFrame()
    
    df = pd.DataFrame(all_data)
    
    # Ajouter la date au format standard
    df['Date'] = pd.to_datetime(df['Annee'].astype(str) + '-12-31')
    df['Year'] = df['Annee']
    
    # Tri par pays et année
    df = df.sort_values(['Pays', 'Indicateur', 'Annee'])
    
    print(f"✅ {len(df)} enregistrements WDI récupérés")
    print(f"📊 Pays avec données: {df['Pays'].nunique()}")
    print(f"📈 Indicateurs avec données: {df['Indicateur'].nunique()}")
    
    return df[['Pays_Code', 'Pays', 'Indicateur_Code', 'Indicateur', 'Date', 'Year', 'Annee', 'Valeur', 'Source', 'Date_Collecte']]

# Fonction de compatibilité
def get_wdi(countries=None, indicators=None, start=1990, end=2024):
    """Fonction de compatibilité avec l'ancienne interface"""
    return get_wdi_data(countries, indicators, start, end)

data=get_wdi_data()
data.to_csv("data.csv")