# C:\econ_dashboard\ui\panels_improved.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from io import BytesIO

def _empty(df, label):
    if df is None or df.empty:
        st.info(f"Aucune donnée {label}. Cliquez sur **🔄 MAJ complète**.")
        return True
    return False

def _download_xlsx_button(df, filename, label="Télécharger (.xlsx)"):
    """Téléchargement Excel amélioré avec métadonnées"""
    if df is None or df.empty:
        return
    
    bio = BytesIO()
    with pd.ExcelWriter(bio, engine="openpyxl") as w:
        df.to_excel(w, sheet_name="Données", index=False)
        
        # Métadonnées détaillées
        metadata = pd.DataFrame({
            "Information": [
                "Date extraction", "Nombre lignes", "Nombre colonnes",
                "Source système", "Focus pays", "Période couverte"
            ],
            "Valeur": [
                pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
                len(df),
                len(df.columns),
                "MINEPAT - Tableau de bord économique",
                "République du Cameroun",
                f"{df['Date'].min()} à {df['Date'].max()}" if 'Date' in df.columns else "Non spécifiée"
            ]
        })
        metadata.to_excel(w, sheet_name="Métadonnées", index=False)
    
    st.download_button(
        label=label, 
        data=bio.getvalue(), 
        file_name=filename, 
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

def render_commodities_panel_improved(df):
    """Panneau matières premières amélioré"""
    st.subheader("🌾 Matières premières (focus produits camerounais)")
    
    if _empty(df, "matières premières"): 
        return
    
    # Vérifier la structure des données
    if 'Matiere_Premiere_FR' not in df.columns:
        st.error("Colonne 'Matiere_Premiere_FR' manquante dans les données")
        st.write("Colonnes disponibles:", list(df.columns))
        return
    
    # Debug: afficher quelques exemples
    with st.expander("🔍 Diagnostic des données"):
        st.write(f"**Total enregistrements:** {len(df)}")
        st.write(f"**Produits uniques:** {df['Matiere_Premiere_FR'].nunique()}")
        st.write("**Exemples de produits:**")
        sample_products = df['Matiere_Premiere_FR'].unique()[:10]
        for i, product in enumerate(sample_products):
            st.write(f"{i+1}. {product}")
    
    # Produits prioritaires pour le Cameroun (noms français mis à jour)
    cameroon_products = [
        "Cacao", "Café robusta", "Café arabica", "Huile de palme", 
        "Caoutchouc TSR20", "Caoutchouc RSS3", "Bois scié Cameroun", "Bois grume Cameroun", 
        "Coton A", "Banane Europe", "Banane US", "Pétrole Brent", "Pétrole brut, moyenne",
        "Aluminium", "Minerai de fer"
    ]
    
    available_products = sorted(df["Matiere_Premiere_FR"].unique())
    
    # Interface de sélection améliorée
    cols = st.columns([2, 1, 1, 1])
    
    with cols[0]:
        # Organiser par priorité
        priority_products = [p for p in cameroon_products if p in available_products]
        other_products = [p for p in available_products if p not in cameroon_products]
        ordered_products = priority_products + other_products
        
        default_product = priority_products[0] if priority_products else ordered_products[0]
        selected_product = st.selectbox(
            "Matière première", 
            ordered_products,
            index=ordered_products.index(default_product),
            help="Produits camerounais listés en premier"
        )
        
        # Indicateur produit camerounais
        if selected_product in cameroon_products:
            st.success("🇨🇲 Produit d'exportation camerounais")
    
    with cols[1]:
        metric = st.selectbox("Variable", 
                             ["Prix", "Variation_Mensuelle", "Variation_Annuelle"], 
                             index=0)
    
    with cols[2]:
        chart_type = st.selectbox("Graphique", 
                                 ["Aires", "Courbe", "Barres"], 
                                 index=0)
    
    with cols[3]:
        period_filter = st.selectbox("Période", 
                                   ["Toutes", "5 ans", "2 ans", "1 an"], 
                                   index=1)
    
    # Filtrage des données
    dff = df[df["Matiere_Premiere_FR"] == selected_product].copy()
    
    if dff.empty:
        st.warning(f"Pas de données pour {selected_product}")
        return
    
    # Appliquer filtre temporel
    if period_filter != "Toutes":
        years_back = {"5 ans": 5, "2 ans": 2, "1 an": 1}[period_filter]
        cutoff_date = pd.Timestamp.now() - pd.DateOffset(years=years_back)
        dff = dff[dff["Date"] >= cutoff_date]
    
    dff = dff.sort_values("Date")
    
    # Graphique principal amélioré
    if chart_type == "Courbe":
        fig = px.line(dff, x="Date", y=metric, 
                     title=f"{selected_product} — {metric}",
                     color_discrete_sequence=["#228B22"])
    elif chart_type == "Aires":
        fig = px.area(dff, x="Date", y=metric, 
                     title=f"{selected_product} — {metric}",
                     color_discrete_sequence=["#228B22"])
    else:  # Barres
        fig = px.bar(dff, x="Date", y=metric, 
                    title=f"{selected_product} — {metric}",
                    color_discrete_sequence=["#228B22"])
    
    # Améliorer le graphique
    fig.update_layout(
        title_font_size=16,
        xaxis_title="Date",
        yaxis_title=f"{metric} ({'USD' if metric == 'Prix' else '%'})",
        hovermode='x unified',
        showlegend=False
    )
    
    # Ajouter ligne de tendance pour le prix
    if metric == "Prix" and len(dff) > 10:
        from scipy import stats
        import numpy as np
        
        # Calcul tendance
        x_numeric = pd.to_numeric(dff['Date'])
        slope, intercept, r_value, _, _ = stats.linregress(x_numeric, dff[metric])
        line_y = slope * x_numeric + intercept
        
        fig.add_trace(go.Scatter(
            x=dff['Date'],
            y=line_y,
            mode='lines',
            name=f'Tendance (R²={r_value**2:.3f})',
            line=dict(dash='dash', color='red')
        ))
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Statistiques détaillées
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        if metric == "Prix":
            current_price = dff[metric].iloc[-1]
            st.metric("Prix actuel", f"{current_price:.2f}", 
                     help=f"Unité: {dff['Unite_FR'].iloc[0] if 'Unite_FR' in dff.columns else 'USD'}")
        else:
            st.metric("Valeur actuelle", f"{dff[metric].iloc[-1]:+.1f}%")
    
    with col2:
        change_1m = dff["Variation_Mensuelle"].iloc[-1] if len(dff) > 0 else 0
        st.metric("Var. 1 mois", f"{change_1m:+.1f}%")
    
    with col3:
        change_1y = dff["Variation_Annuelle"].iloc[-1] if len(dff) > 0 else 0
        st.metric("Var. 1 an", f"{change_1y:+.1f}%")
    
    with col4:
        volatility = dff[metric].std() if len(dff) > 1 else 0
        st.metric("Volatilité", f"{volatility:.2f}")
    
    with col5:
        st.metric("Points de données", f"{len(dff)}")
    
    # Graphique de volatilité (bonus)
    if len(dff) > 12:
        st.subheader("📊 Analyse de volatilité")
        
        # Calcul volatilité mobile sur 12 mois
        dff['Volatilite_12M'] = dff[metric].rolling(window=12).std()
        
        fig_vol = px.line(dff, x="Date", y="Volatilite_12M",
                         title=f"Volatilité sur 12 mois - {selected_product}",
                         color_discrete_sequence=["#B22222"])
        
        fig_vol.update_layout(
            xaxis_title="Date",
            yaxis_title="Volatilité (écart-type mobile 12M)",
            height=300
        )
        
        st.plotly_chart(fig_vol, use_container_width=True)
    
    # Table des données avec téléchargement
    col_table, col_download = st.columns([3, 1])
    
    with col_table:
        st.subheader("📋 Données récentes")
        recent_data = dff.tail(24)[["Date", "Prix", "Variation_Mensuelle", "Variation_Annuelle"]]
        if 'Unite_FR' in dff.columns:
            recent_data["Unite"] = dff["Unite_FR"].tail(24)
        recent_data["Date"] = recent_data["Date"].dt.strftime("%Y-%m")
        st.dataframe(recent_data, use_container_width=True)
    
    with col_download:
        st.write("")  # Espacement
        st.write("")
        _download_xlsx_button(dff, f"matieres_premieres_{selected_product.lower().replace(' ', '_')}.xlsx")

def render_fx_panel_improved(df):
    """Panneau devises amélioré"""
    st.subheader("💱 Devises (focus Franc CFA - XAF)")
    
    if _empty(df, "devises"): 
        return
    
    # Vérifier structure
    required_cols = ['Base', 'Symbole', 'Prix', 'Date']
    missing_cols = [col for col in required_cols if col not in df.columns]
    
    if missing_cols:
        st.error(f"Colonnes manquantes: {missing_cols}")
        st.write("Colonnes disponibles:", list(df.columns))
        return
    
    # Debug données FX
    with st.expander("🔍 Diagnostic devises"):
        st.write(f"**Total enregistrements:** {len(df)}")
        st.write(f"**Bases disponibles:** {df['Base'].unique()}")
        st.write(f"**Devises disponibles:** {df['Symbole'].nunique()}")
        if 'XAF' in df['Symbole'].values:
            st.success("✅ Données XAF présentes")
        else:
            st.warning("⚠️ Données XAF manquantes")
    
    # Focus spécial XAF
    has_xaf = 'XAF' in df['Symbole'].values
    if has_xaf:
        st.info("🇨🇲 Le Franc CFA (XAF) est la monnaie du Cameroun, indexée sur l'Euro")
    
    # Interface sélection
    symbols = sorted(df["Symbole"].unique())
    bases = sorted(df["Base"].unique())
    
    # Devises prioritaires
    priority_symbols = ["XAF", "EUR", "USD", "CNY", "NGN", "ZAR", "GBP"]
    default_selection = [s for s in priority_symbols if s in symbols][:4]
    
    cols = st.columns([2, 1, 1, 1])
    
    with cols[0]:
        selected_symbols = st.multiselect(
            "Devises à afficher", 
            options=symbols, 
            default=default_selection,
            help="XAF et devises africaines prioritaires"
        )
    
    with cols[1]:
        base_currency = st.selectbox("Devise de base", bases, 
                                   index=bases.index("USD") if "USD" in bases else 0)
    
    with cols[2]:
        comparison_type = st.selectbox("Affichage", 
                                     ["Absolu", "Variation %"], 
                                     index=0)
    
    with cols[3]:
        period_filter = st.selectbox("Période", 
                                   ["Toutes", "2 ans", "1 an", "6 mois"], 
                                   index=1)
    
    # Filtrage
    dff = df[(df["Base"] == base_currency) & (df["Symbole"].isin(selected_symbols))].copy()
    
    if dff.empty:
        st.warning("Pas de données pour cette sélection")
        return
    
    # Filtre temporel
    if period_filter != "Toutes":
        periods = {"2 ans": 730, "1 an": 365, "6 mois": 180}
        cutoff_date = pd.Timestamp.now() - pd.Timedelta(days=periods[period_filter])
        dff = dff[dff["Date"] >= cutoff_date]
    
    dff = dff.sort_values(["Symbole", "Date"])
    
    # Calcul variation si demandé
    if comparison_type == "Variation %":
        for symbol in selected_symbols:
            mask = dff['Symbole'] == symbol
            symbol_data = dff[mask].copy()
            if len(symbol_data) > 1:
                first_price = symbol_data['Prix'].iloc[0]
                dff.loc[mask, 'Prix'] = ((symbol_data['Prix'] / first_price) - 1) * 100
    
    # Graphique principal
    fig = px.line(dff, x="Date", y="Prix", color="Symbole", 
                 title=f"Taux de change vs {base_currency} ({comparison_type})",
                 color_discrete_sequence=px.colors.qualitative.Set2)
    
    # Mise en évidence XAF
    if has_xaf and 'XAF' in selected_symbols:
        fig.for_each_trace(
            lambda trace: trace.update(line=dict(width=4)) if trace.name == "XAF" else None
        )
    
    fig.update_layout(
        title_font_size=16,
        xaxis_title="Date",
        yaxis_title=f"Taux ({comparison_type})",
        legend_title="Devise",
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Taux actuels avec focus XAF
    if not dff.empty:
        st.subheader("💱 Taux actuels")
        latest_rates = dff.groupby("Symbole")["Prix"].last().reset_index()
        
        # Réorganiser pour mettre XAF en premier
        if has_xaf and 'XAF' in latest_rates['Symbole'].values:
            xaf_row = latest_rates[latest_rates['Symbole'] == 'XAF']
            other_rows = latest_rates[latest_rates['Symbole'] != 'XAF']
            latest_rates = pd.concat([xaf_row, other_rows])
        
        cols = st.columns(min(len(latest_rates), 4))
        for i, (_, row) in enumerate(latest_rates.iterrows()):
            with cols[i % 4]:
                symbol = row["Symbole"]
                rate = row["Prix"]
                
                if symbol == "XAF":
                    if comparison_type == "Variation %":
                        st.metric(f"🇨🇲 {base_currency}/{symbol}", f"{rate:+.1f}%", 
                                 help="Franc CFA - Monnaie du Cameroun")
                    else:
                        st.metric(f"🇨🇲 {base_currency}/{symbol}", f"{rate:.2f}", 
                                 help="Franc CFA - Monnaie du Cameroun")
                else:
                    if comparison_type == "Variation %":
                        st.metric(f"{base_currency}/{symbol}", f"{rate:+.1f}%")
                    else:
                        st.metric(f"{base_currency}/{symbol}", f"{rate:.4f}")
    
    # Matrice de corrélation (bonus)
    if len(selected_symbols) > 2:
        st.subheader("📊 Corrélations entre devises")
        
        pivot_data = dff.pivot(index='Date', columns='Symbole', values='Prix')
        correlation_matrix = pivot_data.corr()
        
        fig_corr = px.imshow(correlation_matrix, 
                           title="Matrice de corrélation des taux de change",
                           color_continuous_scale="RdBu_r",
                           aspect="auto")
        fig_corr.update_layout(height=400)
        
        st.plotly_chart(fig_corr, use_container_width=True)
    
    # Table avec téléchargement
    col_table, col_download = st.columns([3, 1])
    
    with col_table:
        st.subheader("📊 Données historiques")
        display_data = dff.tail(50)[["Date", "Symbole", "Prix", "Source"]]
        display_data["Date"] = display_data["Date"].dt.strftime("%Y-%m")
        st.dataframe(display_data, use_container_width=True)
    
    with col_download:
        st.write("")
        st.write("")
        _download_xlsx_button(dff, "cours_devises.xlsx")

# Les fonctions WDI et rates restent similaires mais avec les mêmes améliorations
def render_wdi_panel_improved(df):
    """Version améliorée du panneau WDI - structure similaire mais plus robuste"""
    # Implémentation similaire à la version originale mais avec:
    # - Vérification des colonnes
    # - Diagnostic des données
    # - Graphiques améliorés
    # - Téléchargements
    from ui.panels import render_wdi_panel
    render_wdi_panel(df)  # Utiliser version existante pour l'instant

def render_rates_panel_improved(df):
    """Version améliorée du panneau taux - structure similaire mais plus robuste"""
    # Implémentation similaire mais avec les améliorations
    from ui.panels import render_rates_panel
    render_rates_panel(df)  # Utiliser version existante pour l'instant