# C:\econ_dashboard\services\refresh.py
import traceback
from datetime import datetime
import pandas as pd

def import_with_fallback():
    """Importe les modules avec tests de fonctionnement - VERSION ÉTENDUE 2025"""
    modules = {}
    
    # Test matières premières - priorité à la version étendue 2025
    print("Test modules matières premières...")
    try:
        from sources.wb_pinksheet_extended_fix import get_world_bank_commodities_monthly
        modules['commodities'] = get_world_bank_commodities_monthly
        print("✓ Matières premières: version ÉTENDUE 2025")
    except ImportError:
        try:
            from sources.wb_pinksheet_final_fix import get_world_bank_commodities_monthly
            modules['commodities'] = get_world_bank_commodities_monthly
            print("✓ Matières premières: version finale corrigée")
        except ImportError:
            try:
                from sources.wb_pinksheet_debug import get_world_bank_commodities_monthly
                modules['commodities'] = get_world_bank_commodities_monthly
                print("✓ Matières premières: version debug")
            except ImportError:
                from sources.wb_pinksheet import get_world_bank_commodities_monthly
                modules['commodities'] = get_world_bank_commodities_monthly
                print("⚠ Matières premières: version standard")
    
    # Test devises
    print("Test modules devises...")
    try:
        from sources.fx_fixed import get_fx_timeseries
        modules['fx'] = get_fx_timeseries
        print("✓ Devises: version corrigée")
    except ImportError:
        try:
            from sources.fx_improved import get_fx_timeseries
            modules['fx'] = get_fx_timeseries
            print("✓ Devises: version améliorée")
        except ImportError:
            from sources.fx import get_fx_timeseries
            modules['fx'] = get_fx_timeseries
            print("⚠ Devises: version standard")
    
    # Taux d'intérêt
    print("Test modules taux...")
    try:
        from sources.rates_improved import get_interest_rates
        modules['rates'] = get_interest_rates
        print("✓ Taux: version améliorée")
    except ImportError:
        from sources.rates import get_interest_rates
        modules['rates'] = get_interest_rates
        print("⚠ Taux: version standard")
    
    # WDI
    from sources.wdi import get_wdi_data
    modules['wdi'] = get_wdi_data
    print("✓ WDI: version standard")
    
    return modules

# Charger les modules
MODULES = import_with_fallback()

from services.storage import save_df, save_xlsx, load_all, stamp

def refresh_all(fred_api_key=None, progress_callback=None):
    """Met à jour toutes les données avec modules optimisés"""
    summary = {
        "timestamp": stamp(),
        "success": True,
        "errors": [],
        "data_summary": {},
        "version": "étendue 2025"
    }
    
    def update_progress(message, step=None, total=None):
        if progress_callback:
            progress_callback(message, step, total)
        print(f"Mise à jour: {message}")
    
    try:
        update_progress("Démarrage mise à jour étendue...", 0, 4)
        
        # 1) Matières premières - VERSION ÉTENDUE 2025
        update_progress("Récupération matières premières (jusqu'en 2025)...", 1, 4)
        try:
            commodities = MODULES['commodities'](start_year=1960)
            if not commodities.empty:
                summary["commodities_parquet_csv"] = save_df(commodities, "commodities")
                summary["commodities_xlsx"] = save_xlsx(commodities, "commodities")
                
                # Statistiques détaillées avec vérification 2025
                latest_year = commodities['Date'].max().year if 'Date' in commodities.columns else 2024
                data_2025 = commodities[commodities['Date'].dt.year == 2025] if 'Date' in commodities.columns else pd.DataFrame()
                
                summary["data_summary"]["commodities"] = {
                    "records": len(commodities),
                    "products": commodities.get('Matiere_Premiere_FR', pd.Series()).nunique(),
                    "date_range": f"{commodities['Date'].min()} à {commodities['Date'].max()}" if 'Date' in commodities.columns else "Non spécifié",
                    "sample_products": list(commodities.get('Matiere_Premiere_FR', pd.Series()).unique()[:5]),
                    "cameroon_products": len(commodities[commodities.get('Matiere_Premiere_FR', pd.Series()).str.contains('Cameroun', na=False)]) if 'Matiere_Premiere_FR' in commodities.columns else 0,
                    "has_correct_names": not any('Unnamed:' in str(name) for name in commodities.get('Matiere_Premiere_FR', pd.Series()).unique()[:5]),
                    "latest_year": latest_year,
                    "has_2025_data": len(data_2025) > 0,
                    "records_2025": len(data_2025),
                    "earliest_date": str(commodities['Date'].min()) if 'Date' in commodities.columns else None,
                    "latest_date": str(commodities['Date'].max()) if 'Date' in commodities.columns else None
                }
                
                # Message de succès avec info 2025
                if len(data_2025) > 0:
                    update_progress(f"✓ Matières premières: {len(commodities)} enregistrements JUSQU'EN 2025 ({len(data_2025)} en 2025)")
                else:
                    update_progress(f"✓ Matières premières: {len(commodities)} enregistrements (jusqu'en {latest_year})")
            else:
                raise Exception("Aucune donnée récupérée")
        except Exception as e:
            error_msg = f"Erreur matières premières: {str(e)}"
            summary["errors"].append(error_msg)
            update_progress(f"Erreur: {error_msg}")
            summary["commodities_parquet_csv"] = {"saved": False, "error": str(e)}

        # 2) Devises  
        update_progress("Récupération devises...", 2, 4)
        try:
            fx = MODULES['fx'](start_date="2022-01-01")
            if not fx.empty:
                summary["fx_parquet_csv"] = save_df(fx, "fx")
                summary["fx_xlsx"] = save_xlsx(fx, "fx")
                summary["data_summary"]["fx"] = {
                    "records": len(fx),
                    "pairs": fx.get('Symbole', pd.Series()).nunique(),
                    "bases": fx.get('Base', pd.Series()).nunique(),
                    "has_xaf": "XAF" in fx.get('Symbole', pd.Series()).values,
                    "sample_currencies": list(fx.get('Symbole', pd.Series()).unique()[:10])
                }
                update_progress(f"Devises: {len(fx)} enregistrements")
            else:
                raise Exception("Aucune donnée récupérée")
        except Exception as e:
            error_msg = f"Erreur devises: {str(e)}"
            summary["errors"].append(error_msg)
            update_progress(f"Erreur: {error_msg}")
            summary["fx_parquet_csv"] = {"saved": False, "error": str(e)}

        # 3) WDI
        update_progress("Récupération WDI...", 3, 4)
        try:
            # Étendre WDI jusqu'en 2024 (dernières données disponibles)
            wdi = MODULES['wdi'](start_year=2000, end_year=2024)
            if not wdi.empty:
                summary["wdi_parquet_csv"] = save_df(wdi, "wdi")
                summary["wdi_xlsx"] = save_xlsx(wdi, "wdi")
                summary["data_summary"]["wdi"] = {
                    "records": len(wdi),
                    "countries": wdi.get('Pays', pd.Series()).nunique(),
                    "indicators": wdi.get('Indicateur', pd.Series()).nunique()
                }
                update_progress(f"WDI: {len(wdi)} enregistrements")
            else:
                raise Exception("Aucune donnée récupérée")
        except Exception as e:
            error_msg = f"Erreur WDI: {str(e)}"
            summary["errors"].append(error_msg)
            update_progress(f"Erreur: {error_msg}")
            summary["wdi_parquet_csv"] = {"saved": False, "error": str(e)}

        # 4) Taux d'intérêt
        update_progress("Récupération taux d'intérêt...", 4, 4)
        try:
            rates = MODULES['rates'](fred_api_key=fred_api_key)
            if not rates.empty:
                summary["rates_parquet_csv"] = save_df(rates, "rates")
                summary["rates_xlsx"] = save_xlsx(rates, "rates")
                summary["data_summary"]["rates"] = {
                    "records": len(rates),
                    "countries": rates.get('Pays', pd.Series()).nunique(),
                    "series": rates.get('Serie', pd.Series()).nunique()
                }
                update_progress(f"Taux: {len(rates)} enregistrements")
            else:
                raise Exception("Aucune donnée récupérée")
        except Exception as e:
            error_msg = f"Erreur taux: {str(e)}"
            summary["errors"].append(error_msg)
            update_progress(f"Erreur: {error_msg}")
            summary["rates_parquet_csv"] = {"saved": False, "error": str(e)}

        update_progress("Mise à jour terminée", 4, 4)
        
        # Vérifier succès
        successful_sources = sum(1 for key in ["commodities_parquet_csv", "fx_parquet_csv", 
                                             "wdi_parquet_csv", "rates_parquet_csv"] 
                               if summary.get(key, {}).get("saved", False))
        
        if successful_sources == 0:
            summary["success"] = False
            summary["message"] = "Aucune source n'a pu être mise à jour"
        else:
            # Message spécial si données 2025 trouvées
            commodities_2025 = summary.get("data_summary", {}).get("commodities", {}).get("has_2025_data", False)
            if commodities_2025:
                summary["message"] = f"{successful_sources}/4 sources mises à jour (DONNÉES 2025 INCLUSES)"
            else:
                summary["message"] = f"{successful_sources}/4 sources mises à jour (version étendue)"

    except Exception as e:
        summary["success"] = False
        summary["errors"].append(f"Erreur générale: {str(e)}")
        summary["message"] = "Échec de la mise à jour"
        update_progress(f"Erreur critique: {str(e)}")
        summary["traceback"] = traceback.format_exc()

    return summary

def refresh_single_source(source_name, **kwargs):
    """Met à jour une seule source"""
    summary = {"timestamp": stamp(), "source": source_name}
    
    try:
        if source_name == "commodities":
            start_year = kwargs.get('start_year', 1960)
            data = MODULES['commodities'](start_year=start_year)
        elif source_name == "fx":
            start_date = kwargs.get('start_date', '2022-01-01')
            data = MODULES['fx'](start_date=start_date)
        elif source_name == "wdi":
            start_year = kwargs.get('start_year', 2000)
            end_year = kwargs.get('end_year', 2024)
            data = MODULES['wdi'](start_year=start_year, end_year=end_year)
        elif source_name == "rates":
            fred_api_key = kwargs.get('fred_api_key')
            data = MODULES['rates'](fred_api_key=fred_api_key)
        else:
            raise ValueError(f"Source inconnue: {source_name}")
        
        summary["parquet_csv"] = save_df(data, source_name)
        summary["xlsx"] = save_xlsx(data, source_name)
        summary["success"] = True
        summary["records"] = len(data) if not data.empty else 0
        
        # Vérification spéciale pour matières premières
        if source_name == "commodities" and not data.empty:
            has_unnamed = any('Unnamed:' in str(name) for name in data.get('Matiere_Premiere_FR', pd.Series()).unique()[:5])
            summary["mapping_fixed"] = not has_unnamed
            summary["sample_products"] = list(data.get('Matiere_Premiere_FR', pd.Series()).unique()[:3])
            summary["total_products"] = data.get('Matiere_Premiere_FR', pd.Series()).nunique()
            
            # Vérifier données 2025
            if 'Date' in data.columns:
                data_2025 = data[data['Date'].dt.year == 2025]
                summary["has_2025_data"] = len(data_2025) > 0
                summary["records_2025"] = len(data_2025)
                summary["date_range"] = f"{data['Date'].min()} à {data['Date'].max()}"
        
    except Exception as e:
        summary["success"] = False
        summary["error"] = str(e)
        summary["traceback"] = traceback.format_exc()
    
    return summary

def get_data_status():
    """Vérifie le statut des données"""
    from pathlib import Path
    from services.storage import DATA_DIR
    
    status = {
        "timestamp": stamp(),
        "files": {},
        "data_info": {}
    }
    
    datasets = ["commodities", "fx", "wdi", "rates"]
    
    for dataset in datasets:
        parquet_file = DATA_DIR / f"{dataset}.parquet"
        csv_file = DATA_DIR / f"{dataset}.csv"
        xlsx_file = DATA_DIR / f"{dataset}.xlsx"
        
        status["files"][dataset] = {
            "parquet": parquet_file.exists(),
            "csv": csv_file.exists(),
            "xlsx": xlsx_file.exists(),
        }
        
        if parquet_file.exists():
            try:
                df = pd.read_parquet(parquet_file)
                status["data_info"][dataset] = {
                    "records": len(df),
                    "columns": list(df.columns),
                    "last_modified": parquet_file.stat().st_mtime
                }
                
                # Diagnostic spécial matières premières
                if dataset == "commodities" and 'Matiere_Premiere_FR' in df.columns:
                    has_unnamed = any('Unnamed:' in str(name) for name in df['Matiere_Premiere_FR'].unique()[:5])
                    status["data_info"][dataset]["mapping_quality"] = "CORRECT" if not has_unnamed else "Unnamed présents"
                    status["data_info"][dataset]["sample_products"] = list(df['Matiere_Premiere_FR'].unique()[:5])
                    status["data_info"][dataset]["total_products"] = df['Matiere_Premiere_FR'].nunique()
                    
                    # Vérifier produits camerounais
                    cameroon_count = len(df[df['Matiere_Premiere_FR'].str.contains('Cameroun', na=False)])
                    status["data_info"][dataset]["cameroon_products"] = cameroon_count
                    
                    # Vérifier couverture temporelle
                    if 'Date' in df.columns:
                        min_year = df['Date'].min().year
                        max_year = df['Date'].max().year
                        status["data_info"][dataset]["year_range"] = f"{min_year}-{max_year}"
                        
                        # Données 2025 spécifiquement
                        data_2025 = df[df['Date'].dt.year == 2025]
                        status["data_info"][dataset]["has_2025"] = len(data_2025) > 0
                        status["data_info"][dataset]["records_2025"] = len(data_2025)
                
            except Exception as e:
                status["data_info"][dataset] = {"error": str(e)}
    
    return status

def load_all():
    """Charge toutes les données"""
    from services.storage import load_all as _load
    return _load()