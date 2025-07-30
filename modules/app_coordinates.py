import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from .utils import create_football_field, calculate_pass_statistics, display_statistics_grid

def run_analysis(df, match_info):
    """
    Hauptfunktion für die Koordinaten-Analyse
    
    Args:
        df (pd.DataFrame): DataFrame mit Pass-Daten
        match_info (dict): Match-Informationen
    """
    st.header("🎯 Koordinaten-Analyse")
    st.markdown("Detaillierte Pass-Visualisierung mit umfassenden Filter-Optionen")
    
    # Sidebar für Filter
    st.sidebar.markdown("---")
    st.sidebar.header("🎯 Filter-Optionen")
    
    # === SPIELER & ERGEBNIS FILTER ===
    with st.sidebar.expander("👤 Spieler & Ergebnis", expanded=False):
        # Player Filter
        players = sorted(df['player'].dropna().unique())
        selected_players = st.multiselect(
            "Spieler", players, default=players, key="coord_player_filter"
        )
        
        # Outcome Filter  
        outcomes = sorted(df['outcome'].dropna().unique())
        selected_outcomes = st.multiselect(
            "Outcome", outcomes, default=outcomes, key="coord_outcome_filter"
        )
    
    # === PASS-EIGENSCHAFTEN FILTER ===
    with st.sidebar.expander("⚽ Pass-Eigenschaften"):
        # Possession Type Filter
        possession_types = sorted(df['Possession Type'].dropna().unique())
        selected_possession_types = st.multiselect(
            "Possession Type", possession_types, default=possession_types, key="coord_possession_filter"
        )
        
        # Passhöhe Filter
        passhoehe_values = sorted(df['Passhöhe'].dropna().unique())
        selected_passhoehe = st.multiselect(
            "Passhöhe", passhoehe_values, default=passhoehe_values, key="coord_passhoehe_filter"
        )
        
        # Gegnerdruck Filter
        gegnerdruck_values = sorted(df['Gegnerdruck'].dropna().unique())
        selected_gegnerdruck = st.multiselect(
            "Gegnerdruck", gegnerdruck_values, default=gegnerdruck_values, key="coord_gegnerdruck_filter"
        )
        
        # Situation Filter
        situation_values = sorted(df['Situation'].dropna().unique())
        selected_situation = st.multiselect(
            "Situation", situation_values, default=situation_values, key="coord_situation_filter"
        )
    
    # === TECHNISCHE DETAILS FILTER ===
    with st.sidebar.expander("🦶 Technische Details"):
        # Receiving Leg Filter
        receiving_leg_values = sorted(df['Receiving Leg'].dropna().unique())
        selected_receiving_leg = st.multiselect(
            "Receiving Leg", receiving_leg_values, default=receiving_leg_values, key="coord_receiving_leg_filter"
        )
        
        # Release Foot Zone Filter
        release_foot_zone_values = sorted(df['Release Foot Zone'].dropna().unique())
        selected_release_foot_zone = st.multiselect(
            "Release Foot Zone", release_foot_zone_values, default=release_foot_zone_values, key="coord_release_foot_zone_filter"
        )
        
        # Releasing Leg Filter
        releasing_leg_values = sorted(df['Releasing Leg'].dropna().unique())
        selected_releasing_leg = st.multiselect(
            "Releasing Leg", releasing_leg_values, default=releasing_leg_values, key="coord_releasing_leg_filter"
        )
    
    # === PASSNETZWERK FILTER ===
    with st.sidebar.expander("🔗 Passnetzwerk"):
        # Passed From Filter
        passed_from_values = sorted([x for x in df['passed_from'].dropna().unique() if x != ''])
        if len(passed_from_values) == 0:
            passed_from_values = ['Keine Daten']
        selected_passed_from = st.multiselect(
            "Passed From", passed_from_values, default=passed_from_values, key="coord_passed_from_filter"
        )
        
        # Passed To Filter
        passed_to_values = sorted([x for x in df['passed_to'].dropna().unique() if x != ''])
        if len(passed_to_values) == 0:
            passed_to_values = ['Keine Daten']
        selected_passed_to = st.multiselect(
            "Passed To", passed_to_values, default=passed_to_values, key="coord_passed_to_filter"
        )
    
    # === ZEIT-FILTER ===
    with st.sidebar.expander("⏱️ Zeit-Filter"):
        # Timestamp Slider
        min_timestamp = float(df['timestamp'].min())
        max_timestamp = float(df['timestamp'].max())
        
        if max_timestamp > min_timestamp:
            timestamp_range = st.slider(
                "Timestamp Bereich (Sekunden)",
                min_value=min_timestamp,
                max_value=max_timestamp,
                value=(min_timestamp, max_timestamp),
                step=0.1,
                key="coord_timestamp_slider"
            )
        else:
            timestamp_range = (min_timestamp, max_timestamp)
        
        # Time to Release Slider
        time_to_release_values = df['Time to Release'].dropna()
        if len(time_to_release_values) > 0:
            min_time_to_release = float(time_to_release_values.min())
            max_time_to_release = float(time_to_release_values.max())
            
            if max_time_to_release > min_time_to_release:
                time_to_release_range = st.slider(
                    "Time to Release Bereich (Sekunden)",
                    min_value=min_time_to_release,
                    max_value=max_time_to_release,
                    value=(min_time_to_release, max_time_to_release),
                    step=0.01,
                    key="coord_time_to_release_slider"
                )
            else:
                time_to_release_range = (min_time_to_release, max_time_to_release)
        else:
            time_to_release_range = (0, 0)
    
    # === FARB-ZUORDNUNG ===
    with st.sidebar.expander("🎨 Farb-Zuordnung"):
        color_column = st.selectbox(
            "Spalte für Farb-Zuordnung",
            ['outcome', 'Passhöhe', 'player', 'Possession Type', 'Gegnerdruck', 'Situation'],
            index=0,
            key="coord_color_column"
        )
        
        # Farb-Mapping erstellen
        color_mapping = {}
        if color_column and color_column in df.columns:
            unique_values = sorted(df[color_column].dropna().unique())
            
            # Standard-Farben für häufige Werte
            default_colors = {
                'Erfolgreich': '#00CD00',
                'Nicht Erfolgreich': '#FF0000', 
                'Flach': '#0000FF',
                'Hoch': '#FFFF00',
                'Multiple-Touch': '#FF8C00',
                'One-Touch': '#9932CC'
            }
            
            for i, value in enumerate(unique_values):
                default_color = default_colors.get(str(value), f'#{hash(str(value)) % 0xFFFFFF:06x}')
                color = st.color_picker(
                    f"Farbe für '{value}'",
                    value=default_color,
                    key=f"coord_color_{color_column}_{i}"
                )
                color_mapping[value] = color

    # === DATEN FILTERN ===
    df_filtered = df.copy()
    
    # Dropdown Filter anwenden
    if len(selected_players) < len(players):
        df_filtered = df_filtered[df_filtered['player'].isin(selected_players)]
    
    if len(selected_outcomes) < len(outcomes):
        df_filtered = df_filtered[df_filtered['outcome'].isin(selected_outcomes)]
    
    if len(selected_possession_types) < len(possession_types):
        df_filtered = df_filtered[df_filtered['Possession Type'].isin(selected_possession_types)]
    
    if len(selected_gegnerdruck) < len(gegnerdruck_values):
        df_filtered = df_filtered[df_filtered['Gegnerdruck'].isin(selected_gegnerdruck)]
    
    if len(selected_passhoehe) < len(passhoehe_values):
        df_filtered = df_filtered[df_filtered['Passhöhe'].isin(selected_passhoehe)]
    
    if len(selected_situation) < len(situation_values):
        df_filtered = df_filtered[df_filtered['Situation'].isin(selected_situation)]
    
    if len(selected_receiving_leg) < len(receiving_leg_values):
        df_filtered = df_filtered[df_filtered['Receiving Leg'].isin(selected_receiving_leg)]
    
    if len(selected_release_foot_zone) < len(release_foot_zone_values):
        df_filtered = df_filtered[df_filtered['Release Foot Zone'].isin(selected_release_foot_zone)]
    
    if len(selected_releasing_leg) < len(releasing_leg_values):
        df_filtered = df_filtered[df_filtered['Releasing Leg'].isin(selected_releasing_leg)]
    
    # Spezielle Behandlung für passed_from/passed_to Felder
    if 'Keine Daten' not in passed_from_values and len(selected_passed_from) < len(passed_from_values):
        df_filtered = df_filtered[df_filtered['passed_from'].isin(selected_passed_from)]
    
    if 'Keine Daten' not in passed_to_values and len(selected_passed_to) < len(passed_to_values):
        df_filtered = df_filtered[df_filtered['passed_to'].isin(selected_passed_to)]
    
    # Slider Filter anwenden
    df_filtered = df_filtered[
        (df_filtered['timestamp'] >= timestamp_range[0]) & 
        (df_filtered['timestamp'] <= timestamp_range[1])
    ]
    
    if len(time_to_release_values) > 0:
        df_filtered = df_filtered[
            (df_filtered['Time to Release'] >= time_to_release_range[0]) & 
            (df_filtered['Time to Release'] <= time_to_release_range[1])
        ]

    # === SPIELFELD ZEICHNEN ===
    st.subheader("🏟️ Passvisualisierung")
    
    # Erstelle das Spielfeld
    fig, ax = create_football_field()
    
    # === PÄSSE ZEICHNEN ===
    pass_count = 0
    for _, row in df_filtered.iterrows():
        start_x = row['X']
        start_y = row['Y']
        
        # Farbe bestimmen
        color = '#0000FF'  # Standard blau
        if color_column and color_column in row and row[color_column] in color_mapping:
            color = color_mapping[row[color_column]]
        
        # Pass-Eigenschaften prüfen
        is_high_pass = str(row.get('Passhöhe', '')).lower() == 'hoch'
        
        # Größen
        start_point_size = 6
        end_point_size = 8
        line_width = 2
        alpha = 0.7
        
        # Startpunkt zeichnen
        ax.plot(start_x, start_y, 'o', color=color, markersize=start_point_size, alpha=alpha)
        
        # Endkoordinaten prüfen
        has_end_coords = (not pd.isna(row['X2']) and not pd.isna(row['Y2']))
        
        if has_end_coords:
            end_x = row['X2']
            end_y = row['Y2']
            
            if is_high_pass:
                # Hohe Pässe: gebogene Linie
                ax.annotate("",
                           xy=(end_x, end_y), xycoords='data',
                           xytext=(start_x, start_y), textcoords='data',
                           arrowprops=dict(arrowstyle="-|>", color=color,
                                         linewidth=line_width, alpha=alpha,
                                         connectionstyle="arc3,rad=0.3",
                                         mutation_scale=20))
            else:
                # Normale Pässe: gerade Linie mit Pfeil
                ax.annotate("",
                           xy=(end_x, end_y), xycoords='data',
                           xytext=(start_x, start_y), textcoords='data',
                           arrowprops=dict(arrowstyle="-|>", color=color,
                                         linewidth=line_width, alpha=alpha,
                                         mutation_scale=15))
            
            # Endpunkt zeichnen
            ax.plot(end_x, end_y, 'o', color=color, markersize=end_point_size, alpha=alpha)
        
        pass_count += 1

    # Titel mit Anzahl Pässe
    plt.title(f'Passnetzwerk-Analyse - {pass_count} Pässe dargestellt', 
              fontsize=16, fontweight='bold', pad=20)
    
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close()
    
    # === STATISTIKEN ===
    st.header("📊 Statistiken")
    
    # Berechne Statistiken
    stats = calculate_pass_statistics(df_filtered)
    stats['original_total'] = len(df)
    
    # Zeige Statistiken
    display_statistics_grid(stats)
    
    # Detaillierte Statistiken
    if len(df_filtered) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            if 'outcome' in df_filtered.columns:
                st.subheader("Pass-Outcomes")
                outcome_counts = df_filtered['outcome'].value_counts()
                st.bar_chart(outcome_counts)
        
        with col2:
            if 'Passhöhe' in df_filtered.columns:
                st.subheader("Passhöhen-Verteilung")
                height_counts = df_filtered['Passhöhe'].value_counts()
                st.bar_chart(height_counts)
    
    # Debug-Informationen
    with st.expander("🔧 Debug-Informationen"):
        st.write(f"**Anzahl Zeilen nach Filterung:** {len(df_filtered)}")
        st.write(f"**Timestamp-Bereich:** {timestamp_range[0]:.2f} - {timestamp_range[1]:.2f}")
        if len(time_to_release_values) > 0:
            st.write(f"**Time to Release-Bereich:** {time_to_release_range[0]:.3f} - {time_to_release_range[1]:.3f}")
        if len(df_filtered) > 0:
            st.write("**Erste 5 gefilterte Zeilen:**")
            st.dataframe(df_filtered.head()) 