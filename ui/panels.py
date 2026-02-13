# C:\econ_dashboard\ui\panels.py - AVEC UNITÉS AFFICHÉES
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO

def _empty(df, label):
    if df is None or df.empty:
        st.info(f"Aucune donnée {label}. Cliquez sur **🔄 MAJ complète**.")
        return True
    return False

def _download_xlsx_button(df, filename, label="Télécharger (.xlsx)"):
    """Téléchargement Excel amélioré"""
    if df is None or df.empty:
        return
    
    bio = BytesIO()
    with pd.ExcelWriter(bio, engine="openpyxl") as w:
        df.to_excel(w, sheet_name="Données", index=False)
        
        # Feuille de métadonnées
        metadata = pd.DataFrame({
            "Information": ["Date extraction", "Nombre lignes", "Source", "Focus"],
            "Valeur": [
                pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
                len(df),
                "MINEPAT - Tableau de bord économique",
                "République du Cameroun"
            ]
        })
        metadata.to_excel(w, sheet_name="Métadonnées", index=False)
    
    st.download_button(
        label=label, 
        data=bio.getvalue(), 
        file_name=filename, 
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# --- Matières premières AVEC UNITÉS ---
def render_commodities_panel(df):
    st.subheader("📈 Matières premières (focus produits camerounais)")
    
    if _empty(df, "matières premières"): 
        return
    
    # Produits prioritaires pour le Cameroun
    cameroon_products = ["Cacao", "Café robusta", "Café arabica", "Huile de palme", 
                        "Caoutchouc", "Bois scié", "Bois grume", "Coton", "Banane"]
    
    available_products = sorted(df["Matiere_Premiere_FR"].unique())
    
    # Interface de sélection
    cols = st.columns([2, 1, 1, 1])
    with cols[0]:
        # Mettre les produits camerounais en premier
        priority_products = [p for p in cameroon_products if p in available_products]
        other_products = [p for p in available_products if p not in cameroon_products]
        ordered_products = priority_products + other_products
        
        default_product = "Cacao" if "Cacao" in available_products else ordered_products[0]
        selected_product = st.selectbox(
            "Matière première", 
            ordered_products,
            index=ordered_products.index(default_product)
        )
        
        # Indiquer si c'est un produit camerounais
        if selected_product in cameroon_products:
            st.success("🇨🇲 Produit d'exportation camerounais")
    
    with cols[1]:
        metric = st.selectbox("Variable", 
                             ["Prix", "Variation_Mensuelle", "Variation_Annuelle"], 
                             index=0)
    
    with cols[2]:
        chart_type = st.selectbox("Type graphique", 
                                 ["Courbe", "Aires"], 
                                 index=0)
    
    with cols[3]:
        st.caption("📊 Données")
        _download_xlsx_button(df, f"matieres_premieres_{selected_product.lower()}.xlsx")

    # Données filtrées
    dff = df[df["Matiere_Premiere_FR"] == selected_product].sort_values("Date")
    
    if dff.empty:
        st.warning(f"Pas de données pour {selected_product}")
        return
    
    # Récupérer l'unité pour ce produit
    unit_fr = dff["Unite_FR"].iloc[0] if "Unite_FR" in dff.columns else "USD"
    unit_en = dff["Unite_EN"].iloc[0] if "Unite_EN" in dff.columns else unit_fr
    
    # Afficher informations produit avec unité
    st.markdown(f"**{selected_product}** • Unité: **{unit_fr}** • Nom anglais: *{dff['Matiere_Premiere_EN'].iloc[0] if 'Matiere_Premiere_EN' in dff.columns else selected_product}*")
    
    # Graphique principal avec unité dans le titre
    if chart_type == "Courbe":
        fig = px.line(dff, x="Date", y=metric, 
                     title=f"{selected_product} — {metric} ({unit_fr})",
                     color_discrete_sequence=["#2E8B57"])  # Vert camerounais
    else:
        fig = px.area(dff, x="Date", y=metric, 
                     title=f"{selected_product} — {metric} ({unit_fr})",
                     color_discrete_sequence=["#2E8B57"])
    
    # Personnalisation avec unité
    y_axis_label = f"{metric}"
    if metric == "Prix":
        y_axis_label = f"Prix ({unit_fr})"
    elif "Variation" in metric:
        y_axis_label = f"{metric} (%)"
    
    fig.update_layout(
        title_font_size=16,
        xaxis_title="Date",
        yaxis_title=y_axis_label,
        hovermode='x'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Statistiques rapides avec unités
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        current_value = dff[metric].iloc[-1]
        if metric == "Prix":
            st.metric("Prix actuel", f"{current_value:.2f}", help=f"Unité: {unit_fr}")
        else:
            st.metric("Valeur actuelle", f"{current_value:+.1f}%")
    
    with col2:
        change_1m = dff["Variation_Mensuelle"].iloc[-1]
        st.metric("Variation 1 mois", f"{change_1m:+.1f}%")
    
    with col3:
        change_1y = dff["Variation_Annuelle"].iloc[-1]
        st.metric("Variation 1 an", f"{change_1y:+.1f}%")
    
    with col4:
        st.metric("Unité", unit_fr, help=f"Unité anglaise: {unit_en}")
    
    # Table des données récentes avec unité
    st.subheader("📋 Données récentes")
    recent_data = dff.tail(24)[["Date", "Prix", "Variation_Mensuelle", "Variation_Annuelle"]]
    if 'Unite_FR' in dff.columns:
        recent_data["Unité"] = dff["Unite_FR"].tail(24)
    recent_data["Date"] = recent_data["Date"].dt.strftime("%Y-%m")
    
    # Renommer colonnes pour clarté
    recent_data = recent_data.rename(columns={
        "Prix": f"Prix ({unit_fr})",
        "Variation_Mensuelle": "Var. 1M (%)",
        "Variation_Annuelle": "Var. 1A (%)"
    })
    
    st.dataframe(recent_data, use_container_width=True)

# --- Devises (inchangé) ---
def render_fx_panel(df):
    st.subheader("💱 Devises (focus Franc CFA - XAF)")
    
    if _empty(df, "devises"): 
        return
    
    # Focus spécial sur XAF
    has_xaf = df['Symbole'].str.contains('XAF', na=False).any() if 'Symbole' in df.columns else False
    
    if has_xaf:
        st.info("🇨🇲 Le Franc CFA (XAF) est la monnaie du Cameroun, indexée sur l'Euro")
    
    # Sélection des devises
    symbols = sorted(df["Symbole"].unique()) if "Symbole" in df.columns else []
    bases = sorted(df["Base"].unique()) if "Base" in df.columns else []
    
    # Devises prioritaires (XAF en premier si disponible)
    priority_symbols = []
    if "XAF" in symbols:
        priority_symbols.append("XAF")
    priority_symbols.extend(["EUR", "USD", "CNY", "NGN", "GBP"])
    
    default_selection = [s for s in priority_symbols if s in symbols][:4]
    
    cols = st.columns([2, 1, 1])
    with cols[0]:
        selected_symbols = st.multiselect(
            "Devises à afficher", 
            options=symbols, 
            default=default_selection
        )
    
    with cols[1]:
        base_currency = st.selectbox("Devise de base", bases, 
                                   index=bases.index("USD") if "USD" in bases else 0)
    
    with cols[2]:
        st.caption("💹 Données")
        _download_xlsx_button(df, "cours_devises.xlsx")

    # Données filtrées
    dff = df[(df["Base"] == base_currency) & (df["Symbole"].isin(selected_symbols))]
    dff = dff.sort_values(["Symbole", "Date"])
    
    if dff.empty:
        st.warning("Pas de données pour cette sélection")
        return
    
    # Graphique principal (toujours en courbes pour les taux)
    fig = px.line(dff, x="Date", y="Prix", color="Symbole", 
                 title=f"Évolution des taux de change (base {base_currency})",
                 color_discrete_sequence=px.colors.qualitative.Set2)
    
    fig.update_layout(
        title_font_size=16,
        xaxis_title="Date",
        yaxis_title=f"Taux de change ({base_currency})",
        legend_title="Devise",
        hovermode='x'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Taux actuels
    if not dff.empty:
        st.subheader("💱 Taux actuels")
        latest_rates = dff.groupby("Symbole")["Prix"].last().reset_index()
        
        cols = st.columns(min(len(latest_rates), 4))
        for i, (_, row) in enumerate(latest_rates.iterrows()):
            with cols[i % 4]:
                symbol = row["Symbole"]
                rate = row["Prix"]
                
                # Mise en évidence du XAF
                if symbol == "XAF":
                    st.metric(f"🇨🇲 {base_currency}/{symbol}", f"{rate:.2f}", 
                             help="Franc CFA - Monnaie du Cameroun")
                else:
                    st.metric(f"{base_currency}/{symbol}", f"{rate:.4f}")
    
    # Table des données
    st.subheader("📊 Données historiques")
    display_data = dff.tail(50)[["Date", "Symbole", "Prix", "Source"]]
    display_data["Date"] = display_data["Date"].dt.strftime("%Y-%m")
    st.dataframe(display_data, use_container_width=True)

# --- WDI (corrigé) ---
def render_wdi_panel(df):
    st.subheader("🌍 Indicateurs économiques mondiaux (focus Cameroun)")
    
    if _empty(df, "indicateurs WDI"): 
        return
    
    # Pays disponibles
    countries = sorted(df["Pays"].unique()) if "Pays" in df.columns else []
    indicators = sorted(df["Indicateur"].unique()) if "Indicateur" in df.columns else []
    
    # Pays prioritaires (Cameroun en premier)
    priority_countries = ["Cameroun", "Monde"]
    if "Gabon" in countries: priority_countries.append("Gabon")
    if "Congo" in countries: priority_countries.append("Congo")
    if "Nigeria" in countries: priority_countries.append("Nigeria")
    if "France" in countries: priority_countries.append("France")
    
    default_countries = [c for c in priority_countries if c in countries][:3]
    
    # Interface de sélection
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        selected_countries = st.multiselect(
            "Pays à comparer", 
            options=countries, 
            default=default_countries,
            help="Sélectionnez jusqu'à 5 pays pour la comparaison"
        )
    
    with col2:
        selected_indicator = st.selectbox(
            "Indicateur économique", 
            options=indicators,
            help="Choisissez l'indicateur à analyser"
        )
    
    with col3:
        st.caption("📈 Données")
        _download_xlsx_button(df, f"wdi_{selected_indicator[:30]}.xlsx")
    
    # Données filtrées
    dff = df[
        (df["Pays"].isin(selected_countries)) & 
        (df["Indicateur"] == selected_indicator)
    ].sort_values(["Pays", "Year"])
    
    if dff.empty:
        st.warning("Pas de données pour cette sélection")
        return
    
    # Déterminer le type de graphique selon l'indicateur
    is_growth_rate = any(word in selected_indicator.lower() 
                        for word in ["croissance", "inflation", "taux", "%"])
    
    # Graphique principal
    if is_growth_rate:
        # Courbes pour les taux et pourcentages
        fig = px.line(dff, x="Year", y="Valeur", color="Pays",
                     title=f"{selected_indicator}",
                     markers=True)
        
        # CORRECTION: Mise en évidence du Cameroun SEULEMENT pour les graphiques en lignes
        if "Cameroun" in selected_countries:
            fig.for_each_trace(
                lambda trace: trace.update(line=dict(width=4)) if trace.name == "Cameroun" else None
            )
    else:
        # Barres pour les niveaux
        fig = px.bar(dff, x="Year", y="Valeur", color="Pays",
                    title=f"{selected_indicator}",
                    barmode="group")
        
        # CORRECTION: PAS de modification de ligne pour les graphiques en barres
    
    fig.update_layout(
        title_font_size=16,
        xaxis_title="Année",
        yaxis_title="Valeur",
        legend_title="Pays",
        hovermode='x'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Statistiques par pays
    if not dff.empty:
        st.subheader("📊 Statistiques récentes")
        
        latest_year = dff["Year"].max()
        latest_data = dff[dff["Year"] == latest_year]
        
        if not latest_data.empty:
            cols = st.columns(min(len(latest_data), 4))
            
            for i, (_, row) in enumerate(latest_data.iterrows()):
                with cols[i % 4]:
                    country = row["Pays"]
                    value = row["Valeur"]
                    
                    if country == "Cameroun":
                        st.metric(f"🇨🇲 {country} ({latest_year})", f"{value:.2f}",
                                 help="Focus République du Cameroun")
                    else:
                        st.metric(f"{country} ({latest_year})", f"{value:.2f}")
    
    # Table détaillée
    st.subheader("📋 Données détaillées")
    display_cols = ["Pays", "Year", "Valeur", "Source"]
    if all(col in dff.columns for col in display_cols):
        display_data = dff[display_cols].tail(50)
        st.dataframe(display_data, use_container_width=True)

# --- Taux d'intérêt (inchangé) ---
def render_rates_panel(df):
    st.subheader("🏦 Taux d'intérêt (focus Afrique Centrale)")
    
    if _empty(df, "taux d'intérêt"): 
        return
    
    # Focus spécial sur les banques centrales africaines
    african_banks = df[df['Pays'].str.contains('CEMAC|UEMOA|Afrique|Nigeria', na=False)]
    has_african_data = not african_banks.empty
    
    if has_african_data:
        st.info("🌍 Données des banques centrales africaines disponibles (BEAC, BCEAO, etc.)")
    
    # Sélection
    countries = sorted(df["Pays"].unique()) if "Pays" in df.columns else []
    
    # Pays prioritaires (banques centrales africaines en premier)
    priority_countries = []
    for country in countries:
        if any(word in country for word in ["CEMAC", "UEMOA", "Afrique", "Cameroun"]):
            priority_countries.append(country)
    
    # Ajouter autres pays importants
    for country in ["États-Unis", "Zone Euro", "Royaume-Uni"]:
        if country in countries and country not in priority_countries:
            priority_countries.append(country)
    
    cols = st.columns([2, 1])
    with cols[0]:
        selected_country = st.selectbox(
            "Pays / Zone monétaire", 
            options=priority_countries if priority_countries else countries,
            help="Focus sur les banques centrales africaines"
        )
    
    with cols[1]:
        st.caption("🏛️ Données")
        _download_xlsx_button(df, "taux_interet.xlsx")
    
    # Séries disponibles pour le pays sélectionné
    country_data = df[df["Pays"] == selected_country]
    
    if country_data.empty:
        st.warning(f"Pas de données pour {selected_country}")
        return
    
    series_list = sorted(country_data["Serie"].unique())
    
    if len(series_list) > 1:
        selected_series = st.selectbox("Série de taux", series_list)
        series_data = country_data[country_data["Serie"] == selected_series]
    else:
        selected_series = series_list[0] if series_list else "Taux directeur"
        series_data = country_data
    
    series_data = series_data.sort_values("Date")
    
    # Graphique (toujours en courbes pour les taux)
    fig = px.line(series_data, x="Date", y="Valeur",
                 title=f"{selected_country} — {selected_series}",
                 color_discrete_sequence=["#8B0000"])  # Rouge foncé
    
    fig.update_layout(
        title_font_size=16,
        xaxis_title="Date",
        yaxis_title="Taux (%)",
        hovermode='x'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Taux actuel
    if not series_data.empty:
        current_rate = series_data["Valeur"].iloc[-1]
        last_date = series_data["Date"].iloc[-1]
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Taux actuel", f"{current_rate:.2f}%")
        with col2:
            st.metric("Dernière mise à jour", last_date.strftime("%Y-%m"))
        with col3:
            # Contexte pour les taux africains
            if "CEMAC" in selected_country or "Cameroun" in selected_country:
                st.info("🇨🇲 Zone CEMAC (Cameroun)")
            elif "UEMOA" in selected_country:
                st.info("🌍 Zone UEMOA")
    
    # Table des données
    st.subheader("📊 Historique des taux")
    display_data = series_data.tail(30)[["Date", "Valeur", "Source"]]
    display_data["Date"] = display_data["Date"].dt.strftime("%Y-%m")
    st.dataframe(display_data, use_container_width=True)