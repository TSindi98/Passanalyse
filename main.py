import streamlit as st
import pandas as pd
import json
import sys
import os

# Füge den modules Pfad hinzu
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

# Importiere die Module
from modules import app_coordinates, heatmap, passnetzwerk, hexbin_plot

st.set_page_config(
    page_title="Fußball Pass-Analyse Dashboard", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# BVB-Design: Schwarzer Hintergrund mit gelber Schrift
st.markdown("""
<style>
    /* Haupthintergrund */
    .stApp {
        background-color: #000000;
        color: #FDE100;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background-color: #1a1a1a;
    }
    
    /* Alle Texte */
    .stMarkdown, .stText, .stWrite, p, h1, h2, h3, h4, h5, h6, span, div {
        color: #FDE100 !important;
    }
    
    /* Titel */
    .main-header {
        color: #FDE100 !important;
        font-weight: bold !important;
    }
    
    /* Buttons */
    .stButton > button {
        background-color: #000000;
        color: #FDE100;
        border: 2px solid #FDE100;
        font-weight: bold;
    }
    
    .stButton > button:hover {
        background-color: #FDE100;
        color: #000000;
        border: 2px solid #FDE100;
    }
    
    /* Selectboxen */
    .stSelectbox > div > div {
        background-color: #1a1a1a;
        color: #FDE100;
    }
    
    .stSelectbox input {
        background-color: #1a1a1a !important;
        color: #FDE100 !important;
    }
    
    /* Multiselect */
    .stMultiSelect > div > div {
        background-color: #1a1a1a;
        color: #FDE100;
    }
    
    /* Multiselect ausgewählte Elemente - dunkelgrau statt rot */
    .stMultiSelect [data-baseweb="tag"] {
        background-color: #404040 !important;
        color: #FDE100 !important;
        border: 1px solid #FDE100 !important;
    }
    
    /* Multiselect Dropdown */
    .stMultiSelect [role="listbox"] {
        background-color: #1a1a1a !important;
        color: #FDE100 !important;
    }
    
    /* Multiselect Optionen */
    .stMultiSelect [role="option"] {
        background-color: #1a1a1a !important;
        color: #FDE100 !important;
    }
    
    .stMultiSelect [role="option"]:hover {
        background-color: #404040 !important;
        color: #FDE100 !important;
    }
    
    /* Metriken */
    .metric-container {
        background-color: #1a1a1a;
        padding: 10px;
        border-radius: 5px;
        border: 1px solid #FDE100;
    }
    
    /* Info-Boxen */
    .stInfo {
        background-color: #1a1a1a;
        color: #FDE100;
        border: 1px solid #FDE100;
    }
    
    /* Success-Boxen */
    .stSuccess {
        background-color: #1a4a1a;
        color: #FDE100;
        border: 1px solid #FDE100;
    }
    
    /* Warning-Boxen */
    .stWarning {
        background-color: #4a4a1a;
        color: #FDE100;
        border: 1px solid #FDE100;
    }
    
    /* Error-Boxen */
    .stError {
        background-color: #4a1a1a;
        color: #FDE100;
        border: 1px solid #FDE100;
    }
    
    /* Sidebar Texte */
    .sidebar .stMarkdown, .sidebar .stText, .sidebar p, .sidebar h1, .sidebar h2, .sidebar h3 {
        color: #FDE100 !important;
    }
    
    /* File Uploader */
    .stFileUploader {
        background-color: #1a1a1a;
        border: 1px solid #FDE100;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #1a1a1a;
        color: #FDE100 !important;
    }
    
    /* Checkbox */
    .stCheckbox {
        color: #FDE100 !important;
    }
    
    /* Download Button */
    .stDownloadButton > button {
        background-color: #000000;
        color: #FDE100;
        border: 2px solid #FDE100;
        font-weight: bold;
    }
    
    .stDownloadButton > button:hover {
        background-color: #FDE100;
        color: #000000;
        border: 2px solid #FDE100;
    }
    
    /* Sidebar Buttons */
    .css-1kyxreq .stButton > button {
        background-color: #000000;
        color: #FDE100;
        border: 2px solid #FDE100;
    }
    
    /* Specific für ausgewählte Tags in Multiselect */
    .css-1wa3eu0-placeholder, .css-12jo7m5 {
        color: #FDE100 !important;
    }
    
    /* Input Fields */
    .stTextInput > div > div > input {
        background-color: #1a1a1a !important;
        color: #FDE100 !important;
        border: 1px solid #FDE100 !important;
    }
    
    /* Number Input */
    .stNumberInput > div > div > input {
        background-color: #1a1a1a !important;
        color: #FDE100 !important;
        border: 1px solid #FDE100 !important;
    }
</style>
""", unsafe_allow_html=True)

def load_data_from_json(uploaded_file):
    """
    Lädt JSON-Daten und konvertiert sie zu einem DataFrame
    """
    try:
        json_data = json.load(uploaded_file)
        
        if "events_by_match" not in json_data:
            st.error("JSON-Format nicht erkannt. Erwartete Struktur: {'events_by_match': {...}}")
            return None, None, None
        
        matches = list(json_data["events_by_match"].keys())
        return json_data, matches, None
        
    except json.JSONDecodeError as e:
        st.error(f"Fehler beim Laden der JSON-Datei: {e}")
        return None, None, None
    except Exception as e:
        st.error(f"Unbekannter Fehler: {e}")
        return None, None, None

def convert_match_to_dataframe(match_data):
    """
    Konvertiert Match-Daten zu einem DataFrame
    """
    events = match_data.get("events", [])
    pass_events = [event for event in events if event.get("action_type") == "PASS"]
    
    if not pass_events:
        return None
    
    rows = []
    for event in pass_events:
        additional_data = event.get('additional_data', {})
        passing_network = event.get('passing_network', {})
        
        row = {
            # Koordinaten
            'X': event.get('start_x'),
            'Y': event.get('start_y'),
            'X2': event.get('end_x'),
            'Y2': event.get('end_y'),
            
            # Basis Event-Daten
            'player': event.get('player', ''),
            'outcome': event.get('outcome', ''),
            'timestamp': event.get('timestamp', 0),
            'team': event.get('team', ''),
            'half': event.get('half', ''),
            'event_id': event.get('event_id', ''),
            
            # Position Information
            'Position': event.get('position', '') or additional_data.get('Position', ''),
            
            # Additional Data
            'Possession Type': additional_data.get('Possession Type', ''),
            'Gegnerdruck': additional_data.get('Gegnerdruck', ''),
            'Passhöhe': additional_data.get('Passhöhe', ''),
            'Situation': additional_data.get('Situation', ''),
            'Receiving Leg': additional_data.get('Receiving Leg', ''),
            'Release Foot Zone': additional_data.get('Release Foot Zone', ''),
            'Releasing Leg': additional_data.get('Releasing Leg', ''),
            'Release Velocity': additional_data.get('Release Velocity', ''),
            'Time to Release': additional_data.get('Time to Release', 0),
            
            # Passing Network
            'passed_from': passing_network.get('passed_from', ''),
            'passed_to': passing_network.get('passed_to', ''),
            'passed_from_Position': passing_network.get('passed_from_Position', ''),
            'passed_to_Position': passing_network.get('passed_to_Position', '')
        }
        rows.append(row)
    
    df = pd.DataFrame(rows)
    df_cleaned = df.dropna(subset=['X', 'Y']).replace('', pd.NA)
    
    return df_cleaned

def load_match_data(match_id):
    """
    Lädt die Daten für ein spezifisches Match
    """
    if st.session_state.json_data and match_id in st.session_state.json_data["events_by_match"]:
        match_data = st.session_state.json_data["events_by_match"][match_id]
        match_info = match_data.get("match_info", {})
        df_data = convert_match_to_dataframe(match_data)
        
        if df_data is not None and len(df_data) > 0:
            st.session_state.df_data = df_data
            st.session_state.match_info = match_info
            st.session_state.current_match = match_id
            st.session_state.selected_matches = [match_id]  # Reset zu single match
            return True
    return False

def load_multiple_matches(match_ids):
    """
    Lädt und kombiniert Daten für mehrere Matches
    """
    if not st.session_state.json_data or not match_ids:
        return False
    
    all_dfs = []
    all_match_info = []
    
    for match_id in match_ids:
        if match_id in st.session_state.json_data["events_by_match"]:
            match_data = st.session_state.json_data["events_by_match"][match_id]
            match_info = match_data.get("match_info", {})
            df_data = convert_match_to_dataframe(match_data)
            
            if df_data is not None and len(df_data) > 0:
                # Füge Match-ID zu jedem Pass hinzu
                df_data['match_id'] = match_id
                df_data['match_team'] = match_info.get('team', 'N/A')
                df_data['match_opponent'] = match_info.get('opponent', 'N/A')
                df_data['match_date'] = match_info.get('date', 'N/A')
                df_data['match_youth_level'] = match_info.get('youth_level', 'N/A')
                
                all_dfs.append(df_data)
                all_match_info.append(match_info)
    
    if all_dfs:
        # Kombiniere alle DataFrames
        combined_df = pd.concat(all_dfs, ignore_index=True)
        
        # Erstelle kombinierte Match-Info
        combined_match_info = {
            'match_count': len(all_match_info),
            'matches': match_ids,
            'teams': [info.get('team', 'N/A') for info in all_match_info],
            'opponents': [info.get('opponent', 'N/A') for info in all_match_info],
            'dates': [info.get('date', 'N/A') for info in all_match_info],
            'youth_levels': list(set([info.get('youth_level', 'N/A') for info in all_match_info]))
        }
        
        st.session_state.df_data = combined_df
        st.session_state.match_info = combined_match_info
        st.session_state.selected_matches = match_ids
        st.session_state.current_match = None  # Kein einzelnes Match
        return True
    
    return False

def get_available_youth_levels():
    """
    Extrahiert verfügbare Jugend-Levels aus den JSON-Daten
    """
    if not st.session_state.json_data:
        return ["Alle"]
    
    youth_levels = set()
    for match_id, match_data in st.session_state.json_data["events_by_match"].items():
        match_info = match_data.get("match_info", {})
        youth_level = match_info.get('youth_level', 'N/A')
        if youth_level and youth_level != 'N/A':
            youth_levels.add(youth_level)
    
    return ["Alle"] + sorted(list(youth_levels))

def get_match_display_name(match_id):
    """
    Erstellt einen lesbaren Display-Namen für ein Match
    """
    if not st.session_state.json_data or match_id not in st.session_state.json_data["events_by_match"]:
        return match_id
    
    match_info = st.session_state.json_data["events_by_match"][match_id].get("match_info", {})
    team = match_info.get('team', 'Team')
    opponent = match_info.get('opponent', 'Gegner')
    date = match_info.get('date', 'N/A')
    youth_level = match_info.get('youth_level', '')
    
    # Erstelle lesbaren Namen: "Team vs Gegner (U15) - 2024-01-15"
    display_name = f"{team} vs {opponent}"
    if youth_level and youth_level != 'N/A':
        display_name += f" ({youth_level})"
    if date and date != 'N/A':
        display_name += f" - {date}"
    
    return display_name

def create_match_options_dict(matches):
    """
    Erstellt ein Dictionary mit lesbaren Namen als Keys und Match-IDs als Values
    """
    options = {}
    for match_id in matches:
        display_name = get_match_display_name(match_id)
        options[display_name] = match_id
    return options

def filter_matches_by_youth_level(matches, youth_level):
    """
    Filtert Matches nach Jugend-Level
    """
    if youth_level == "Alle" or not st.session_state.json_data:
        return matches
    
    filtered_matches = []
    for match_id in matches:
        if match_id in st.session_state.json_data["events_by_match"]:
            match_info = st.session_state.json_data["events_by_match"][match_id].get("match_info", {})
            if match_info.get('youth_level') == youth_level:
                filtered_matches.append(match_id)
    
    return filtered_matches

def main():
    st.markdown('<h1 class="main-header">Fußball Pass-Analyse Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<hr style="border-color: #FDE100;">', unsafe_allow_html=True)
    
    # Grundlegende Session State für Daten
    if 'df_data' not in st.session_state:
        st.session_state.df_data = None
    if 'match_info' not in st.session_state:
        st.session_state.match_info = None
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "startseite"
    if 'available_matches' not in st.session_state:
        st.session_state.available_matches = []
    if 'json_data' not in st.session_state:
        st.session_state.json_data = None
    if 'current_match' not in st.session_state:
        st.session_state.current_match = None
    if 'selected_matches' not in st.session_state:
        st.session_state.selected_matches = []
    if 'youth_filter' not in st.session_state:
        st.session_state.youth_filter = "Alle"
    
    # Navigation über Selectbox (ohne Startseite)
    page_options = {
        "Koordinaten-Analyse": "koordinaten", 
        "Heatmap": "heatmap",
        "Passnetzwerk": "passnetzwerk",
        "Hexbin Plot": "hexbin_plot"
    }
    
    # Nur Analyse-Module in der Hauptnavigation
    if st.session_state.current_page != "startseite":
        selected_page = st.selectbox(
            "Analyse-Modul:",
            options=list(page_options.keys()),
            index=list(page_options.values()).index(st.session_state.current_page) if st.session_state.current_page in page_options.values() else 0,
            key="page_selector"
        )
        st.session_state.current_page = page_options[selected_page]
    else:
        # Wenn auf Startseite, zeige Info
        st.markdown('<div style="background-color: #1a1a1a; color: #FDE100; padding: 10px; border-radius: 5px; border: 1px solid #FDE100;">🏠 Sie befinden sich auf der Startseite. Wählen Sie ein Analyse-Modul aus der Sidebar oder laden Sie Daten hoch.</div>', unsafe_allow_html=True)
    
    # Dynamische Sidebar basierend auf aktueller Seite
    def setup_sidebar(page):
        # Startseite-Button in jeder Sidebar
        if st.sidebar.button("🏠 Zur Startseite", key="home_button"):
            st.session_state.current_page = "startseite"
            st.rerun()
        
        st.sidebar.markdown("---")
        
        if page == "startseite":
            st.sidebar.header("🏠 Dashboard-Info")
            
            if st.session_state.df_data is not None:
                st.sidebar.success("✅ Daten geladen!")
                st.sidebar.metric("Geladene Pässe", len(st.session_state.df_data))
                
                if st.session_state.match_info:
                    st.sidebar.markdown("**Aktuelles Match:**")
                    st.sidebar.write(f"🏟️ {st.session_state.match_info.get('team', 'N/A')} vs {st.session_state.match_info.get('opponent', 'N/A')}")
                    st.sidebar.write(f"📅 {st.session_state.match_info.get('date', 'N/A')}")
            else:
                st.sidebar.info("📁 Noch keine Daten geladen")
                st.sidebar.markdown("""
                **Nächste Schritte:**
                1. JSON-Datei hochladen
                2. Match auswählen
                3. Analyse starten
                """)
            
            st.sidebar.markdown("---")
            st.sidebar.markdown("""
            **💡 Hilfe:**
            - **Navigation**: Wählen Sie oben die gewünschte Seite
            - **Filter**: Jede Analyse-Seite hat eigene Filter hier
            - **Daten**: Laden Sie neue Daten auf der Startseite hoch
            """)
            
        else:
            # Match-Auswahl für alle Analyse-Seiten
            if st.session_state.df_data is not None and st.session_state.match_info:
                st.sidebar.success("✅ Daten geladen")
                
                # Erweiterte Match-Auswahl
                if len(st.session_state.available_matches) > 1:
                    st.sidebar.subheader("🎯 Erweiterte Match-Auswahl")
                    
                    # Jugend-Filter
                    available_youth_levels = get_available_youth_levels()
                    if len(available_youth_levels) > 1:
                        youth_filter = st.sidebar.selectbox(
                            "Jugend-Level Filter:",
                            options=available_youth_levels,
                            index=available_youth_levels.index(st.session_state.youth_filter) if st.session_state.youth_filter in available_youth_levels else 0,
                            key="youth_filter_selector"
                        )
                        st.session_state.youth_filter = youth_filter
                    else:
                        youth_filter = "Alle"
                    
                    # Filtere verfügbare Matches nach Jugend-Level
                    filtered_matches = filter_matches_by_youth_level(st.session_state.available_matches, youth_filter)
                    
                    # Multi-Match-Auswahl
                    if filtered_matches:
                        # "Alle auswählen" Checkbox
                        select_all = st.sidebar.checkbox(
                            f"Alle {len(filtered_matches)} Matches auswählen",
                            key="select_all_matches"
                        )
                        
                        if select_all:
                            selected_matches = filtered_matches
                        else:
                            # Multiselect mit lesbaren Namen - kompakte Darstellung
                            st.sidebar.markdown("**🎯 Matches auswählen:**")
                            
                            # Erstelle Optionen mit lesbaren Namen
                            match_options = create_match_options_dict(filtered_matches)
                            
                            # Aktuelle Auswahl für Default-Werte
                            current_selection = [m for m in st.session_state.selected_matches if m in filtered_matches]
                            if not current_selection and st.session_state.current_match in filtered_matches:
                                current_selection = [st.session_state.current_match]
                            
                            # Erstelle Default-Auswahl mit Display-Namen
                            current_display_names = [get_match_display_name(match_id) for match_id in current_selection]
                            
                            # Multiselect mit kompakter Darstellung
                            selected_display_names = st.sidebar.multiselect(
                                label="",  # Kein Label, da wir schon einen Titel haben
                                options=list(match_options.keys()),
                                default=current_display_names,
                                key="match_multiselect_sidebar",
                                help="Wählen Sie mehrere Matches für kombinierte Analyse"
                            )
                            
                            # Konvertiere zurück zu Match-IDs
                            selected_matches = [match_options[display_name] for display_name in selected_display_names]
                        
                        # Anwenden-Button nur zeigen wenn Auswahl geändert wurde
                        current_match_set = set(st.session_state.selected_matches)
                        new_match_set = set(selected_matches)
                        
                        if current_match_set != new_match_set:
                            if st.sidebar.button("🔄 Auswahl anwenden", key="apply_match_selection", type="primary"):
                                if selected_matches:
                                    if len(selected_matches) == 1:
                                        # Einzelnes Match laden
                                        if load_match_data(selected_matches[0]):
                                            st.rerun()
                                    else:
                                        # Multiple Matches laden
                                        if load_multiple_matches(selected_matches):
                                            st.rerun()
                                else:
                                    st.sidebar.warning("Bitte wählen Sie mindestens ein Match aus.")
                        elif len(selected_matches) > 0:
                            st.sidebar.success(f"✅ {len(selected_matches)} Match(es) ausgewählt")
                    
                    st.sidebar.markdown("---")
                
                # Aktuelle Auswahl anzeigen
                if len(st.session_state.selected_matches) > 1:
                    st.sidebar.markdown("**Ausgewählte Matches:**")
                    st.sidebar.write(f"📊 {len(st.session_state.selected_matches)} Matches kombiniert")
                    total_passes = len(st.session_state.df_data)
                    st.sidebar.metric("Gesamt Pässe", total_passes)
                    
                    # Zeige Details in Expander
                    with st.sidebar.expander("📋 Match-Details"):
                        for i, match_id in enumerate(st.session_state.selected_matches, 1):
                            if match_id in st.session_state.json_data["events_by_match"]:
                                match_info = st.session_state.json_data["events_by_match"][match_id].get("match_info", {})
                                st.write(f"**{i}. {match_info.get('team', 'N/A')} vs {match_info.get('opponent', 'N/A')}**")
                                st.write(f"📅 {match_info.get('date', 'N/A')}")
                elif st.session_state.current_match:
                    st.sidebar.markdown("**Aktuelles Match:**")
                    st.sidebar.write(f"🏟️ {st.session_state.match_info.get('team', 'N/A')} vs {st.session_state.match_info.get('opponent', 'N/A')}")
                    st.sidebar.write(f"📅 {st.session_state.match_info.get('date', 'N/A')}")
                    st.sidebar.metric("Geladene Pässe", len(st.session_state.df_data))
                
                # Neues Match laden Button
                st.sidebar.markdown("---")
                if st.sidebar.button("🔄 Neue Daten laden", key="load_new_match"):
                    st.session_state.current_page = "startseite"
                    st.rerun()
            else:
                st.sidebar.warning("⚠️ Keine Daten geladen")
                if st.sidebar.button("📁 Daten hochladen", key="load_data"):
                    st.session_state.current_page = "startseite"
                    st.rerun()
    
    # Sidebar für aktuelle Seite einrichten
    setup_sidebar(st.session_state.current_page)
    
    # Seiteninhalt anzeigen
    if st.session_state.current_page == "startseite":
        show_startseite()
    elif st.session_state.current_page == "koordinaten":
        if st.session_state.df_data is not None:
            st.markdown("**Detaillierte Pass-Visualisierung mit umfassenden Filter-Optionen**")
            app_coordinates.run_analysis(st.session_state.df_data, st.session_state.match_info)
        else:
            st.markdown('<div style="background-color: #1a1a1a; color: #FDE100; padding: 10px; border-radius: 5px; border: 1px solid #FDE100;">📁 Bitte laden Sie zunächst Daten hoch, um diese Analyse zu verwenden.</div>', unsafe_allow_html=True)
    elif st.session_state.current_page == "heatmap":
        if st.session_state.df_data is not None:
            st.markdown("**Visualisierung der Pass-Häufigkeit nach Spielfeld-Bereichen**")
            heatmap.run_analysis(st.session_state.df_data, st.session_state.match_info)
        else:
            st.markdown('<div style="background-color: #1a1a1a; color: #FDE100; padding: 10px; border-radius: 5px; border: 1px solid #FDE100;">📁 Bitte laden Sie zunächst Daten hoch, um diese Analyse zu verwenden.</div>', unsafe_allow_html=True)
    elif st.session_state.current_page == "passnetzwerk":
        if st.session_state.df_data is not None:
            st.markdown("**Analyse der Spieler-Verbindungen und Pass-Netzwerke**")
            passnetzwerk.run_analysis(st.session_state.df_data, st.session_state.match_info)
        else:
            st.markdown('<div style="background-color: #1a1a1a; color: #FDE100; padding: 10px; border-radius: 5px; border: 1px solid #FDE100;">📁 Bitte laden Sie zunächst Daten hoch, um diese Analyse zu verwenden.</div>', unsafe_allow_html=True)
    elif st.session_state.current_page == "hexbin_plot":
        if st.session_state.df_data is not None:
            hexbin_plot.run_analysis(st.session_state.df_data, st.session_state.match_info)
        else:
            st.markdown('<div style="background-color: #1a1a1a; color: #FDE100; padding: 10px; border-radius: 5px; border: 1px solid #FDE100;">📁 Bitte laden Sie zunächst Daten hoch, um diese Analyse zu verwenden.</div>', unsafe_allow_html=True)

def show_startseite():
    st.markdown('<h2 style="color: #FDE100;">Willkommen zum Fußball Pass-Analyse Dashboard!</h2>', unsafe_allow_html=True)
    st.markdown('<hr style="border-color: #FDE100;">', unsafe_allow_html=True)
    
    # Zeige bereits geladene Daten, falls vorhanden
    if st.session_state.df_data is not None and st.session_state.match_info is not None:
        st.success("Daten bereits geladen!")
        
        # Erweiterte Match-Auswahl wenn mehrere verfügbar
        if len(st.session_state.available_matches) > 1:
            st.subheader("Erweiterte Match-Auswahl")
            
            # Jugend-Filter
            available_youth_levels = get_available_youth_levels()
            if len(available_youth_levels) > 1:
                youth_filter = st.selectbox(
                    "Jugend-Level Filter:",
                    options=available_youth_levels,
                    index=available_youth_levels.index(st.session_state.youth_filter) if st.session_state.youth_filter in available_youth_levels else 0,
                    key="youth_filter_home"
                )
                st.session_state.youth_filter = youth_filter
            else:
                youth_filter = "Alle"
            
            # Filtere verfügbare Matches nach Jugend-Level
            filtered_matches = filter_matches_by_youth_level(st.session_state.available_matches, youth_filter)
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                # Multi-Match-Auswahl
                if filtered_matches:
                    # "Alle auswählen" Checkbox
                    select_all = st.checkbox(
                        f"Alle {len(filtered_matches)} Matches auswählen",
                        key="select_all_matches_home"
                    )
                    
                    if select_all:
                        selected_matches = filtered_matches
                    else:
                        # Erstelle Optionen mit lesbaren Namen
                        match_options = create_match_options_dict(filtered_matches)
                        
                        # Aktuelle Auswahl für Default-Werte
                        current_selection = [m for m in st.session_state.selected_matches if m in filtered_matches]
                        if not current_selection and st.session_state.current_match in filtered_matches:
                            current_selection = [st.session_state.current_match]
                        
                        # Erstelle Default-Auswahl mit Display-Namen
                        current_display_names = [get_match_display_name(match_id) for match_id in current_selection]
                        
                        # Multiselect mit lesbaren Namen
                        selected_display_names = st.multiselect(
                            "Matches auswählen:",
                            options=list(match_options.keys()),
                            default=current_display_names,
                            key="match_multiselect_home"
                        )
                        
                        # Konvertiere zurück zu Match-IDs
                        selected_matches = [match_options[display_name] for display_name in selected_display_names]
            
            with col2:
                st.write("")  # Spacer
                st.write("")  # Spacer
                # Anwenden-Button
                if st.button("🔄 Auswahl anwenden", key="apply_match_selection_home", type="secondary"):
                    if selected_matches:
                        if len(selected_matches) == 1:
                            # Einzelnes Match laden
                            if load_match_data(selected_matches[0]):
                                st.rerun()
                        else:
                            # Multiple Matches laden
                            if load_multiple_matches(selected_matches):
                                st.rerun()
                    else:
                        st.warning("Bitte wählen Sie mindestens ein Match aus.")
            
            st.markdown("---")
        
        # Match-Informationen anzeigen
        if len(st.session_state.selected_matches) > 1:
            st.subheader("📋 Kombinierte Match-Auswahl")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Anzahl Matches", len(st.session_state.selected_matches))
                st.metric("Gesamt Pass-Events", len(st.session_state.df_data))
                
            with col2:
                youth_levels = st.session_state.match_info.get('youth_levels', [])
                st.metric("Jugend-Level", ", ".join(youth_levels) if youth_levels else "N/A")
                unique_teams = set(st.session_state.match_info.get('teams', []))
                st.metric("Teams", len(unique_teams))
                
            with col3:
                dates = st.session_state.match_info.get('dates', [])
                if dates:
                    min_date = min(dates)
                    max_date = max(dates)
                    if min_date == max_date:
                        st.metric("Datum", min_date)
                    else:
                        st.metric("Zeitraum", f"{min_date} - {max_date}")
                else:
                    st.metric("Datum", "N/A")
            
            # Details in Expander
            with st.expander("📋 Detaillierte Match-Liste"):
                for i, match_id in enumerate(st.session_state.selected_matches, 1):
                    if match_id in st.session_state.json_data["events_by_match"]:
                        match_info = st.session_state.json_data["events_by_match"][match_id].get("match_info", {})
                        st.write(f"**{i}. {match_info.get('team', 'N/A')} vs {match_info.get('opponent', 'N/A')}**")
                        st.write(f"📅 {match_info.get('date', 'N/A')} | 🏆 {match_info.get('youth_level', 'N/A')}")
                        st.write("---")
                        
        else:
            # Einzelnes Match anzeigen
            st.subheader("📋 Aktuell geladenes Match")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Match ID", st.session_state.match_info.get('match_id', 'N/A'))
                st.metric("Team", st.session_state.match_info.get('team', 'N/A'))
                
            with col2:
                st.metric("Datum", st.session_state.match_info.get('date', 'N/A'))
                st.metric("Gegner", st.session_state.match_info.get('opponent', 'N/A'))
                
            with col3:
                st.metric("Venue", st.session_state.match_info.get('venue', 'N/A'))
                st.metric("Jugendklasse", st.session_state.match_info.get('youth_level', 'N/A'))
        
        st.metric("Geladene Pass-Events", len(st.session_state.df_data))
        
        st.markdown("---")
        st.markdown('<div style="background-color: #1a1a1a; color: #FDE100; padding: 10px; border-radius: 5px; border: 1px solid #FDE100;">🚀 <strong>Bereit für die Analyse!</strong> Wählen Sie ein Analyse-Modul aus der Navigation oben.</div>', unsafe_allow_html=True)
        
        # Button zur Analyse - immer verfügbar wenn Daten geladen sind
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("🚀 Zur Koordinaten-Analyse", type="primary", key="to_analysis_loaded"):
                st.session_state.current_page = "koordinaten"
                st.rerun()
        
        # Option für neue Daten
        st.markdown("---")
        with st.expander("🔄 Neue Daten laden"):
            st.markdown('<div style="background-color: #4a4a1a; color: #FDE100; padding: 10px; border-radius: 5px; border: 1px solid #FDE100;">⚠️ Das Laden neuer Daten überschreibt die aktuell geladenen Daten.</div>', unsafe_allow_html=True)
            show_upload_section()
    else:
        # Keine Daten geladen - zeige Upload-Bereich
        show_upload_section()
        
        # Anleitung und Dashboard-Beschreibung (nur wenn keine Daten geladen)
        st.markdown("""
        ## 📊 Verfügbare Analyse-Module:
        
        **🎯 Koordinaten-Analyse**
        - Detaillierte Pass-Visualisierung auf einem Fußballfeld
        - Umfassende Filter-Optionen (Spieler, Outcomes, technische Details)
        - Verschiedene Pass-Typen und Farb-Kodierungen
        - Zeit-basierte Filter
        
        **🔥 Heatmap**
        - Visualisierung der Pass-Häufigkeit nach Spielfeld-Bereichen
        - Start- und Endpositionen-Heatmaps
        - Spieler-spezifische Vergleiche
        - Hotspot-Analyse
        
        **🕸️ Passnetzwerk**
        - Analyse der Spieler-Verbindungen
        - Interaktive Netzwerk-Diagramme
        - Netzwerk-Metriken (Dichte, Zentralität, Clustering)
        - Pass-Matrix Visualisierung
        
        ## So funktioniert's:
        
        1. **JSON-Datei hochladen** - Laden Sie Ihre Pass-Daten hoch
        2. **Match auswählen** - Wählen Sie das zu analysierende Spiel
        3. **Analysieren** - Nutzen Sie die verschiedenen Module für Ihre Auswertung
        4. **Filtern** - Passen Sie die Analysen mit den verfügbaren Filtern an
        
        ## Unterstützte Datenformate:
        
        Das Dashboard erwartet JSON-Dateien mit Event-Daten in folgendem Format:
        ```json
        {
          "events_by_match": {
            "match_id": {
              "match_info": { ... },
              "events": [ ... ]
            }
          }
        }
        ```
        
        ---
        💡 **Tipp:** Laden Sie zunächst Ihre Daten hoch, um alle Analyse-Funktionen freizuschalten!
        """)

def show_upload_section():
    """Zeigt den Upload-Bereich für JSON-Dateien"""
    st.markdown('<h3 style="color: #FDE100;">📁 Daten-Upload</h3>', unsafe_allow_html=True)
    
    uploaded_json = st.file_uploader(
        "JSON-Datei mit Pass-Daten auswählen", 
        type=['json'],
        help="Wählen Sie eine JSON-Datei mit Event-Daten aus",
        key="json_uploader"
    )
    
    if uploaded_json is not None:
        json_data, matches, error = load_data_from_json(uploaded_json)
        
        if json_data and matches:
            # Speichere JSON-Daten und verfügbare Matches im Session State
            st.session_state.json_data = json_data
            st.session_state.available_matches = matches
            
            st.success("✅ JSON-Datei erfolgreich geladen!")
            
            # Match-Auswahl
            st.markdown('<h3 style="color: #FDE100;">🎯 Match-Auswahl</h3>', unsafe_allow_html=True)
            
            # Erstelle Optionen mit lesbaren Namen
            match_options = create_match_options_dict(matches)
            
            selected_display_name = st.selectbox(
                "Match auswählen:", 
                options=list(match_options.keys()),
                key="match_selector"
            )
            
            if selected_display_name:
                selected_match = match_options[selected_display_name]
                match_data = json_data["events_by_match"][selected_match]
                match_info = match_data.get("match_info", {})
                
                # DataFrame erstellen
                df_data = convert_match_to_dataframe(match_data)
                
                if df_data is not None and len(df_data) > 0:
                    # Daten in Session State speichern
                    st.session_state.df_data = df_data
                    st.session_state.match_info = match_info
                    st.session_state.current_match = selected_match
                    st.session_state.selected_matches = [selected_match]  # Setze auch selected_matches
                    
                    st.success(f"✅ {len(df_data)} Pass-Events erfolgreich geladen und bereit zur Analyse!")
                    
                    # Automatisch zur Koordinaten-Analyse wechseln
                    if st.button("🚀 Zur Analyse", type="primary"):
                        st.session_state.current_page = "koordinaten"
                        st.rerun()
                    
                else:
                    st.error("❌ Keine verwertbaren Pass-Daten in der JSON-Datei gefunden")

if __name__ == "__main__":
    main() 