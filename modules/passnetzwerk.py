import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Optional mplsoccer import
try:
    from mplsoccer import Pitch
    HAS_MPLSOCCER = True
except ImportError:
    HAS_MPLSOCCER = False
    Pitch = None

from .utils import create_football_field, calculate_pass_statistics, display_statistics_grid

def generate_position_passing_graph(position_players, position_passes, team_name, title):
    """
    Erstellt ein Positions-Passnetzwerk mit dem eigenen Spielfeld
    
    Args:
        position_players (pd.DataFrame): DataFrame mit Positionsdaten (x, y, label, etc.)
        position_passes (pd.DataFrame): DataFrame mit Pass-Daten (x_source, y_source, x_target, y_target, Weight)
        team_name (str): Name des Teams
        title (str): Titel für die Visualisierung
    """
    # Verwende das eigene Spielfeld aus utils.py
    fig, ax = create_football_field(fig_width=16)
    
    # Setze dunklen Hintergrund wie im Beispielcode
    fig.patch.set_facecolor('#22312b')
    ax.set_facecolor('#22312b')
    
    # Zeichne die Pfeile (Pässe) mit matplotlib
    for index, row in position_passes.iterrows():
        ax.annotate('', xy=(row.x_target, row.y_target), xytext=(row.x_source, row.y_source),
                   arrowprops=dict(arrowstyle='->', color='grey', lw=row.Weight, alpha=0.7))
    
    # Zeichne die Positionen (Spieler/Positionen)
    scatter = ax.scatter(position_players.x, position_players.y, 
                        s=position_players.nodesize,
                        c='red', edgecolors='white', linewidth=2, alpha=0.8, zorder=5)
    
    # Füge Labels hinzu
    for index, row in position_players.iterrows():
        ax.text(row.x, row.y, row.label, color='white', va='center',
               ha='center', size=10, fontweight='bold', zorder=6)
    
    # Titel
    ax.set_title(title, color='white', fontsize=20, fontweight='bold', pad=20)
    
    plt.tight_layout()
    return fig

def prepare_position_data(df):
    """
    Bereitet die Daten für das Positions-Passnetzwerk vor
    
    Args:
        df (pd.DataFrame): Rohe Pass-Daten
        
    Returns:
        tuple: (position_players, position_passes)
    """
    # Prüfe verfügbare Spalten
    if 'Position' not in df.columns:
        st.error("❌ 'Position' Spalte nicht gefunden!")
        st.info("Verfügbare Spalten: " + ", ".join(df.columns.tolist()))
        return None, None
    
    # Filtere Daten mit Positionsinformationen
    position_data = df.dropna(subset=['Position', 'X', 'Y'])
    position_data = position_data[position_data['Position'] != '']
    
    if len(position_data) == 0:
        st.warning("⚠️ Keine Daten mit Position und Koordinaten gefunden")
        return None, None
    
    # Debug: Zeige gefundene Positionen
    unique_positions = position_data['Position'].unique()
    st.info(f"📍 Gefundene Positionen: {', '.join(unique_positions[:10])}" + 
            (f" (und {len(unique_positions)-10} weitere)" if len(unique_positions) > 10 else ""))
    
    # Berechne durchschnittliche Koordinaten für jede Position (ohne Transformation)
    position_coords = position_data.groupby('Position').agg({
        'X': 'mean',
        'Y': 'mean'
    }).reset_index()
    
    # Erstelle position_players DataFrame
    position_players_data = []
    for _, row in position_coords.iterrows():
        pos = row['Position']
        
        # Berechne Anzahl Pässe für diese Position
        total_passes = len(position_data[position_data['Position'] == pos])
        
        position_players_data.append({
            'label': pos,
            'x': row['X'],
            'y': row['Y'],
            'nodesize': total_passes * 20  # Skalierung für Darstellung
        })
    
    position_players = pd.DataFrame(position_players_data)
    
    # Erstelle position_passes DataFrame basierend nur auf passed_to_Position
    # Um Doppelzählungen zu vermeiden (jeder Pass wird sonst 2x gezählt)
    if 'passed_to_Position' in df.columns:
        pass_data = df.dropna(subset=['Position', 'passed_to_Position'])
        pass_data = pass_data[
            (pass_data['Position'] != '') & 
            (pass_data['passed_to_Position'] != '')
        ]
        
        if len(pass_data) > 0:
            # Berechne Pass-Verbindungen: von aktueller Position zu Zielposition
            pass_connections = pass_data.groupby(['Position', 'passed_to_Position']).size().reset_index(name='count')
            
            # Erstelle Mapping von Position zu Koordinaten
            pos_coord_dict = {}
            for _, row in position_coords.iterrows():
                pos_coord_dict[row['Position']] = {'x': row['X'], 'y': row['Y']}
            
            position_passes_data = []
            for _, row in pass_connections.iterrows():
                from_pos = row['Position']  # Aktuelle Position
                to_pos = row['passed_to_Position']  # Zielposition
                
                # Prüfe ob beide Positionen in unseren Koordinaten vorhanden sind
                if from_pos in pos_coord_dict and to_pos in pos_coord_dict:
                    position_passes_data.append({
                        'x_source': pos_coord_dict[from_pos]['x'],
                        'y_source': pos_coord_dict[from_pos]['y'],
                        'x_target': pos_coord_dict[to_pos]['x'],
                        'y_target': pos_coord_dict[to_pos]['y'],
                        'Weight': row['count'] * 0.5,  # Skalierung für Pfeil-Breite
                        'from_position': from_pos,
                        'to_position': to_pos,
                        'pass_count': row['count']
                    })
            
            position_passes = pd.DataFrame(position_passes_data)
        else:
            position_passes = pd.DataFrame()
    else:
        # Falls keine passed_to_Position Spalte vorhanden, leeres DataFrame
        st.warning("⚠️ 'passed_to_Position' Spalte nicht gefunden - keine Pass-Verbindungen möglich")
        position_passes = pd.DataFrame()
    
    return position_players, position_passes

def run_analysis(df, match_info):
    """
    Hauptfunktion für die Passnetzwerk-Analyse
    
    Args:
        df (pd.DataFrame): DataFrame mit Pass-Daten
        match_info (dict): Match-Informationen
    """
    st.header("🏟️ Positions-Passnetzwerk")
    st.markdown("Analyse der Pass-Verbindungen zwischen Spielerpositionen")
    
    # Sidebar Optionen
    st.sidebar.header("🏟️ Positions-Netzwerk Einstellungen")
    
    with st.sidebar.expander("⚙️ Filter-Optionen", expanded=True):
        # Outcome Filter
        outcomes = sorted(df['outcome'].dropna().unique())
        selected_outcomes = st.multiselect(
            "Pass-Outcomes", 
            outcomes, 
            default=['Erfolgreich'] if 'Erfolgreich' in outcomes else outcomes,
            key="position_outcome_filter"
        )
        
        # Minimum Anzahl Pässe
        min_passes = st.slider(
            "Min. Pässe zwischen Positionen",
            min_value=1,
            max_value=20,
            value=3,
            key="min_position_passes"
        )
        
        # Zeitfilter
        min_timestamp = float(df['timestamp'].min())
        max_timestamp = float(df['timestamp'].max())
        
        if max_timestamp > min_timestamp:
            timestamp_range = st.slider(
                "Zeitbereich (Sekunden)",
                min_value=min_timestamp,
                max_value=max_timestamp,
                value=(min_timestamp, max_timestamp),
                step=0.1,
                key="position_timestamp_slider"
            )
        else:
            timestamp_range = (min_timestamp, max_timestamp)
    
    # === DATEN FILTERN ===
    df_filtered = df.copy()
    
    # Filter anwenden
    if len(selected_outcomes) < len(outcomes):
        df_filtered = df_filtered[df_filtered['outcome'].isin(selected_outcomes)]
    
    df_filtered = df_filtered[
        (df_filtered['timestamp'] >= timestamp_range[0]) & 
        (df_filtered['timestamp'] <= timestamp_range[1])
    ]
    
    # === DATEN VORBEREITEN ===
    position_players, position_passes = prepare_position_data(df_filtered)
    
    if position_players is None or position_passes is None:
        st.warning("⚠️ Keine Positionsdaten verfügbar.")
        st.info("""
        **Mögliche Ursachen:**
        - Keine `passed_from_Position` oder `passed_to_Position` Daten verfügbar
        - Alle Daten wurden durch Filter ausgeschlossen
        """)
        return
    
    # Debug-Info für Positionen
    with st.expander("🔍 Debug: Positions-Info"):
        x_range = (df_filtered['X'].min(), df_filtered['X'].max())
        y_range = (df_filtered['Y'].min(), df_filtered['Y'].max())
        st.write(f"**X-Koordinaten Bereich:** {x_range[0]:.1f} bis {x_range[1]:.1f}")
        st.write(f"**Y-Koordinaten Bereich:** {y_range[0]:.1f} bis {y_range[1]:.1f}")
        st.write(f"**Positionen gefunden:** {len(position_players)}")
        st.write(f"**Pass-Verbindungen:** {len(position_passes)}")
        
        if len(position_players) > 0:
            st.write("**Positions-Koordinaten:**")
            for _, row in position_players.iterrows():
                st.write(f"- {row['label']}: ({row.x:.1f}, {row.y:.1f}) - {int(row.nodesize/20)} Pässe")
        
        if 'Position' in df_filtered.columns:
            unique_positions = df_filtered['Position'].value_counts()
            st.write("**Datenverteilung nach Position:**")
            for pos, count in unique_positions.head(10).items():
                if pos and pos != '':  # Nur nicht-leere Positionen zeigen
                    st.write(f"- {pos}: {count} Einträge")
    
    # Filter nach Mindestanzahl Pässe
    if len(position_passes) > 0 and 'pass_count' in position_passes.columns:
        position_passes = position_passes[position_passes['pass_count'] >= min_passes]
    
    if len(position_passes) == 0:
        st.warning(f"⚠️ Keine Pass-Verbindungen mit mindestens {min_passes} Pässen gefunden.")
        return
    
    # === VISUALISIERUNG ===
    team_name = match_info.get('team', 'Team')
    title = f"Positions-Passnetzwerk: {team_name}"
    
    fig = generate_position_passing_graph(position_players, position_passes, team_name, title)
    
    if fig:
        st.pyplot(fig, use_container_width=True)
        plt.close()
    
    # === STATISTIKEN ===
    st.subheader("📊 Netzwerk-Statistiken")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Aktive Positionen", len(position_players))
        st.metric("Pass-Verbindungen", len(position_passes))
    
    with col2:
        if len(position_players) > 0:
            most_active = position_players.loc[position_players['nodesize'].idxmax()]
            st.metric("Aktivste Position", most_active['label'])
            st.metric("Anzahl Pässe", int(most_active['nodesize'] / 20))
    
    with col3:
        if len(position_passes) > 0 and 'pass_count' in position_passes.columns:
            avg_passes = position_passes['pass_count'].mean()
            st.metric("Ø Pässe/Verbindung", f"{avg_passes:.1f}")
            
            strongest = position_passes.loc[position_passes['pass_count'].idxmax()]
            st.metric("Stärkste Verbindung", f"{int(strongest['pass_count'])} Pässe")
    
    with col4:
        if len(position_passes) > 0 and 'pass_count' in position_passes.columns:
            total_passes = position_passes['pass_count'].sum()
            st.metric("Gesamt-Netzwerkpässe", f"{int(total_passes)}")
        else:
            st.metric("Gesamt-Netzwerkpässe", "0")
        
        unique_positions = len(position_players)
        st.metric("Verschiedene Positionen", unique_positions)
    
    # === TOP VERBINDUNGEN ===
    st.subheader("🔗 Top Pass-Verbindungen")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Häufigste Verbindungen:**")
        if len(position_passes) > 0 and 'from_position' in position_passes.columns:
            # Verwende die bereits berechneten Pass-Verbindungen (ohne Doppelzählung)
            top_connections = position_passes.nlargest(10, 'pass_count')
            
            for _, row in top_connections.iterrows():
                if row['pass_count'] >= min_passes:
                    st.write(f"**{row['from_position']}** → **{row['to_position']}**: {int(row['pass_count'])} Pässe")
        elif 'passed_to_Position' in df_filtered.columns:
            # Fallback für den Fall, dass position_passes leer ist
            pass_data = df_filtered.dropna(subset=['Position', 'passed_to_Position'])
            pass_connections = pass_data.groupby(['Position', 'passed_to_Position']).size().reset_index(name='count')
            pass_connections = pass_connections[pass_connections['count'] >= min_passes]
            top_connections = pass_connections.nlargest(10, 'count')
            
            for _, row in top_connections.iterrows():
                st.write(f"**{row['Position']}** → **{row['passed_to_Position']}**: {row['count']} Pässe")
        else:
            st.write("Keine Pass-Verbindungsdaten verfügbar (benötigt 'passed_to_Position' Spalte)")
    
    with col2:
        st.write("**Positions-Aktivität:**")
        sorted_positions = position_players.sort_values('nodesize', ascending=False)
        for _, row in sorted_positions.head(10).iterrows():
            st.write(f"**{row['label']}**: {int(row['nodesize'] / 20)} Pässe")
    
    # === GESAMTSTATISTIKEN ===
    st.subheader("📊 Gesamt-Statistiken")
    stats = calculate_pass_statistics(df_filtered)
    display_statistics_grid(stats)
