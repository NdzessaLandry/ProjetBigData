import streamlit as st
import time
from pathlib import Path
from datetime import datetime
from services.refresh import refresh_all, refresh_single_source, get_data_status, load_all
from services.utils import app_title

# Import des panneaux avec fallback
def import_panels():
    """Importe les panneaux avec fallback vers versions améliorées"""
    try:
        from ui.panels_improved import (
            render_commodities_panel_improved,
            render_fx_panel_improved,
            render_wdi_panel_improved,
            render_rates_panel_improved
        )
        print("Interface: panneaux améliorés")
        return {
            'commodities': render_commodities_panel_improved,
            'fx': render_fx_panel_improved,
            'wdi': render_wdi_panel_improved,
            'rates': render_rates_panel_improved
        }
    except ImportError:
        from ui.panels import (
            render_commodities_panel,
            render_fx_panel,
            render_wdi_panel,
            render_rates_panel
        )
        print("Interface: panneaux standard")
        return {
            'commodities': render_commodities_panel,
            'fx': render_fx_panel,
            'wdi': render_wdi_panel,
            'rates': render_rates_panel
        }

# Charger les panneaux
PANELS = import_panels()

# Configuration de la page
st.set_page_config(
    page_title="MINEPAT - Tableau de bord économique", 
    layout="wide",
    initial_sidebar_state="expanded",
    page_icon="assets/minepat_logo.png"
)

# Initialisation de l'état de session
if 'current_tab' not in st.session_state:
    st.session_state.current_tab = 0
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
if 'last_update' not in st.session_state:
    st.session_state.last_update = None

# CSS personnalisé pour le thème MINEPAT avec logo
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #006400, #228B22);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        display: flex;
        align-items: center;
        gap: 20px;
    }
    .main-header-text {
        flex: 1;
    }
    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: bold;
    }
    .main-header p {
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
        opacity: 0.9;
    }
    .logo-container {
        background: white;
        padding: 10px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .cameroon-focus {
        border-left: 4px solid #006400;
        background-color: #f0f8f0;
        padding: 10px;
        margin: 10px 0;
    }
    .status-success {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 0.75rem;
        border-radius: 0.25rem;
        margin: 0.5rem 0;
    }
    .status-error {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 0.75rem;
        border-radius: 0.25rem;
        margin: 0.5rem 0;
    }
    .improvement-badge {
        background-color: #e7f3ff;
        border: 1px solid #b3d7ff;
        color: #0066cc;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.8rem;
        margin: 0.25rem 0;
    }
    .header-fallback {
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# En-tête principal avec logo MINEPAT
logo_path = Path(r"C:\econ_dashboard\assets\minepat_logo.png")

if logo_path.exists():
    # Version avec logo utilisant les colonnes Streamlit
    col_logo, col_text = st.columns([1, 6])
    
    with col_logo:
        st.image(str(logo_path), width=120)
    
    with col_text:
        st.markdown(f"""
        <div style="background: linear-gradient(90deg, #006400, #228B22); 
                    color: white; padding: 1.5rem 2rem; border-radius: 10px; 
                    margin-left: -20px; margin-top: 10px; height: 120px;
                    display: flex; flex-direction: column; justify-content: center;">
            <h1 style="margin: 0; color: white; font-size: 2.2rem; font-weight: bold;">
                {app_title()}
            </h1>
            <p style="margin: 0.8rem 0 0 0; color: white; opacity: 0.95; font-size: 1.1rem;">
                République du Cameroun - Données économiques en temps réel
            </p>
        </div>
        """, unsafe_allow_html=True)

else:
    # Fallback sans logo
    st.markdown(f"""
    <div class="main-header header-fallback">
        <h1>République du Cameroun - {app_title()}</h1>
        <p>Données économiques en temps réel</p>
    </div>
    """, unsafe_allow_html=True)

# Sidebar avec contrôles
with st.sidebar:
    st.markdown("## Actions")
    
    # Info version
    try:
        import sources.wb_pinksheet_complete
        improved_available = True
        version_text = "Modules complets actifs"
    except ImportError:
        try:
            import sources.wb_pinksheet_improved
            improved_available = True
            version_text = "Modules améliorés actifs"
        except ImportError:
            improved_available = False
            version_text = "Modules standard"
    
    if improved_available:
        st.markdown(f'<div class="improvement-badge">✓ {version_text}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="improvement-badge">⚠ {version_text}</div>', unsafe_allow_html=True)
    
    # Mise à jour complète
    col1, col2 = st.columns(2)
    with col1:
        if st.button("MAJ complète", key="full_update", use_container_width=True):
            with st.spinner("Mise à jour en cours..."):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                def progress_callback(message, step=None, total=None):
                    if step is not None and total is not None:
                        progress_bar.progress(step / total)
                    status_text.text(message)
                
                report = refresh_all(progress_callback=progress_callback)
                
                progress_bar.progress(1.0)
                
                if report["success"]:
                    st.success("Mise à jour terminée")
                    if "2025" in str(report.get("message", "")):
                        st.info("Données 2025 incluses")
                    st.session_state.last_update = datetime.now()
                    st.session_state.data_loaded = True
                    st.rerun()
                else:
                    st.error("Erreur lors de la mise à jour")
                
                with st.expander("Détails"):
                    st.json(report)
    
    with col2:
        if st.button("Statut", key="status_check", use_container_width=True):
            status = get_data_status()
            st.write("**État des fichiers:**")
            
            for dataset, files in status["files"].items():
                status_icon = "✅" if files["parquet"] else "❌"
                st.write(f"{status_icon} {dataset.capitalize()}")
                
                if dataset in status["data_info"]:
                    info = status["data_info"][dataset]
                    if "records" in info:
                        st.caption(f"   {info['records']:,} enregistrements")
                    
                    # Afficher info spéciale matières premières
                    if dataset == "commodities":
                        if info.get("has_2025", False):
                            st.caption("   Données 2025 disponibles")
                        if info.get("mapping_quality") == "CORRECT":
                            st.caption("   Noms corrects")
    
    # Mise à jour sélective
    st.markdown("### Mise à jour sélective")
    
    source_options = {
        "Matières premières": "commodities",
        "Devises (FX)": "fx", 
        "Indicateurs WDI": "wdi",
        "Taux d'intérêt": "rates"
    }
    
    selected_source = st.selectbox("Source", list(source_options.keys()), key="source_selector")
    
    if st.button(f"MAJ {selected_source}", key="selective_update", use_container_width=True):
        source_key = source_options[selected_source]
        
        with st.spinner(f"Mise à jour {selected_source}..."):
            report = refresh_single_source(source_key)
            
            if report["success"]:
                st.success(f"{selected_source} mis à jour")
                st.caption(f"{report.get('records', 0):,} enregistrements")
                
                # Info spéciale pour matières premières
                if source_key == "commodities" and report.get("has_2025_data", False):
                    st.caption(f"Données 2025: {report.get('records_2025', 0)} enregistrements")
                
                st.rerun()
            else:
                st.error(f"Erreur {selected_source}")
                st.caption(f"Erreur: {report.get('error', 'Inconnue')}")
    
    # Informations système
    st.markdown("---")
    st.markdown("### Informations")
    
    with st.expander("Info système"):
        st.caption(f"Répertoire: `C:\\econ_dashboard`")
        if st.session_state.last_update:
            st.caption(f"Dernière MAJ: {st.session_state.last_update.strftime('%H:%M:%S')}")
        
        # Diagnostic modules
        modules_status = []
        try:
            import sources.wb_pinksheet_complete
            modules_status.append("Matières premières complètes")
        except ImportError:
            try:
                import sources.wb_pinksheet_improved
                modules_status.append("Matières premières améliorées")
            except ImportError:
                modules_status.append("Matières premières standard")
        
        try:
            import sources.fx_fixed
            modules_status.append("Devises corrigées")
        except ImportError:
            modules_status.append("Devises standard")
        
        try:
            import sources.rates_improved
            modules_status.append("Taux améliorés")
        except ImportError:
            modules_status.append("Taux standard")
        
        for status in modules_status:
            st.caption(f"• {status}")
    
    # Focus Cameroun
    st.markdown("""
    <div class="cameroon-focus">
        <strong>Focus République du Cameroun</strong><br>
        • Franc CFA (XAF)<br>
        • Produits d'exportation<br>
        • Indicateurs CEMAC<br>
        • Comparaisons régionales
    </div>
    """, unsafe_allow_html=True)

# Chargement des données avec cache
@st.cache_data(ttl=300)
def load_datasets():
    """Charge les données avec cache"""
    return load_all()

# Charger les données
try:
    datasets = load_datasets()
    if not st.session_state.data_loaded:
        st.session_state.data_loaded = True
except Exception as e:
    st.error(f"Erreur de chargement des données: {e}")
    datasets = {"commodities": None, "fx": None, "wdi": None, "rates": None}

# Vérification des données disponibles
available_datasets = {name: df for name, df in datasets.items() if df is not None and not df.empty}
missing_datasets = [name for name, df in datasets.items() if df is None or df.empty]

if missing_datasets and not st.session_state.get('warning_shown', False):
    st.warning(f"Données manquantes: {', '.join(missing_datasets)}. "
               f"Utilisez 'MAJ complète' pour les récupérer.")
    st.session_state.warning_shown = True

# Statistiques globales
if available_datasets:
    st.markdown("### Vue d'ensemble des données")
    
    cols = st.columns(len(available_datasets))
    for i, (name, df) in enumerate(available_datasets.items()):
        with cols[i]:
            # Ajout d'indicateurs spéciaux
            extra_info = ""
            if name == "commodities" and 'Matiere_Premiere_FR' in df.columns:
                cameroon_count = len([p for p in df['Matiere_Premiere_FR'].unique() 
                                    if any(word in p.lower() for word in ['cacao', 'café', 'cameroun', 'huile de palme'])])
                if cameroon_count > 0:
                    extra_info = f"({cameroon_count} produits camerounais)"
                
                # Vérifier données 2025
                if 'Date' in df.columns:
                    data_2025 = df[df['Date'].dt.year == 2025]
                    if len(data_2025) > 0:
                        latest_month = data_2025['Date'].max().strftime('%B %Y')
                        extra_info += f" - jusqu'en {latest_month}"
                        
            elif name == "fx" and 'Symbole' in df.columns:
                if 'XAF' in df['Symbole'].values:
                    extra_info = "(XAF inclus)"
            elif name == "rates" and 'Pays' in df.columns:
                african_count = len([p for p in df['Pays'].unique() if any(word in p for word in ['CEMAC', 'UEMOA', 'Afrique'])])
                if african_count > 0:
                    extra_info = f"({african_count} zones africaines)"
            
            st.metric(
                label=f"{name.capitalize().replace('_', ' ')} {extra_info}",
                value=f"{len(df):,}",
                help=f"Nombre d'enregistrements dans {name}"
            )

# Navigation par onglets
st.markdown("### Sections d'analyse")

tab_names = ["Matières premières", "Devises (FX)", "Indicateurs (WDI)", "Taux d'intérêt"]

# Interface de navigation stable
cols = st.columns(4)
for i, name in enumerate(tab_names):
    with cols[i]:
        if st.button(name, key=f"tab_{i}", use_container_width=True):
            st.session_state.current_tab = i

# Séparateur visuel
st.markdown("---")

# Contenu basé sur l'onglet sélectionné
if st.session_state.current_tab == 0:
    PANELS['commodities'](datasets.get("commodities"))
elif st.session_state.current_tab == 1:
    PANELS['fx'](datasets.get("fx"))
elif st.session_state.current_tab == 2:
    PANELS['wdi'](datasets.get("wdi"))
elif st.session_state.current_tab == 3:
    PANELS['rates'](datasets.get("rates"))

# Footer
st.markdown("---")
st.markdown(f"""
<div style="text-align: center; color: #666; padding: 20px;">
    <strong>MINEPAT - Ministère de l'Économie, de la Planification et de l'Aménagement du Territoire</strong><br>
    République du Cameroun • Tableau de bord économique • Version 2.0 {"(Complète)" if improved_available else "(Standard)"}
</div>
""", unsafe_allow_html=True)