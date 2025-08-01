import matplotlib.pyplot as plt
import matplotlib.patches as patches
import streamlit as st
import pandas as pd
import numpy as np

def create_football_field(fig_width=14):
    """
    Erstellt ein standardisiertes Fußballfeld für Visualisierungen
    
    Args:
        fig_width (float): Breite der Figur
    
    Returns:
        tuple: (fig, ax) - Matplotlib Figure und Axes Objekte
    """
    fig_height = fig_width * (68/105)
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    
    # Spielfeldmaße
    field_width = 105
    field_height = 68
    
    # Zeichne das Spielfeld - BVB Gelb
    ax.add_patch(patches.Rectangle((-field_width/2, -field_height/2), field_width, field_height, 
                                 fill=True, color='#FDE100', alpha=0.8))
    ax.add_patch(patches.Rectangle((-field_width/2, -field_height/2), field_width, field_height, 
                                 fill=False, color='black', linewidth=2))
    
    # Mittellinie
    ax.plot([0, 0], [-field_height/2, field_height/2], 'k-', linewidth=2)
    
    # Mittelfeldkreis
    center_circle_radius = field_width * 0.095
    center_circle = patches.Circle((0, 0), center_circle_radius, fill=False, color='black', linewidth=2)
    ax.add_patch(center_circle)
    
    # Strafräume
    penalty_area_width = field_width * 0.157
    penalty_area_height = field_height * 0.593
    ax.add_patch(patches.Rectangle((-field_width/2, -penalty_area_height/2), penalty_area_width, penalty_area_height, 
                                 fill=False, color='black', linewidth=2))
    ax.add_patch(patches.Rectangle((field_width/2 - penalty_area_width, -penalty_area_height/2), 
                                 penalty_area_width, penalty_area_height, fill=False, color='black', linewidth=2))
    
    # Torräume
    goal_area_width = field_width * 0.057
    goal_area_height = field_height * 0.294
    ax.add_patch(patches.Rectangle((-field_width/2, -goal_area_height/2), goal_area_width, goal_area_height, 
                                 fill=False, color='black', linewidth=2))
    ax.add_patch(patches.Rectangle((field_width/2 - goal_area_width, -goal_area_height/2), 
                                 goal_area_width, goal_area_height, fill=False, color='black', linewidth=2))
    
    # Elfmeterpunkte
    penalty_spot_radius = field_width * 0.004
    penalty_spot_left = patches.Circle([-field_width/2 + field_width * 0.105, 0], penalty_spot_radius, 
                                     fill=True, color='black')
    penalty_spot_right = patches.Circle([field_width/2 - field_width * 0.105, 0], penalty_spot_radius, 
                                      fill=True, color='black')
    ax.add_patch(penalty_spot_left)
    ax.add_patch(penalty_spot_right)
    
    # Mittelpunkt
    center_spot = patches.Circle((0, 0), penalty_spot_radius, fill=True, color='black')
    ax.add_patch(center_spot)
    
    # Achsen konfigurieren
    field_margin = 5
    ax.set_xlim(-field_width/2 - field_margin, field_width/2 + field_margin)
    ax.set_ylim(-field_height/2 - field_margin, field_height/2 + field_margin)
    ax.set_aspect('equal')
    ax.axis('off')
    
    return fig, ax

def get_field_dimensions():
    """
    Gibt die Standardmaße des Fußballfelds zurück
    
    Returns:
        dict: Dictionary mit Feld-Dimensionen
    """
    return {
        'width': 105,
        'height': 68,
        'center_circle_radius': 105 * 0.095,
        'penalty_area_width': 105 * 0.157,
        'penalty_area_height': 68 * 0.593,
        'goal_area_width': 105 * 0.057,
        'goal_area_height': 68 * 0.294,
        'penalty_spot_distance': 105 * 0.105
    }

def filter_dataframe_by_outcome(df, outcomes=['Erfolgreich']):
    """
    Filtert DataFrame nach Pass-Outcomes
    
    Args:
        df (pd.DataFrame): Input DataFrame
        outcomes (list): Liste der gewünschten Outcomes
    
    Returns:
        pd.DataFrame: Gefilterter DataFrame
    """
    if 'outcome' in df.columns:
        return df[df['outcome'].isin(outcomes)]
    return df

def calculate_pass_statistics(df):
    """
    Berechnet grundlegende Pass-Statistiken
    
    Args:
        df (pd.DataFrame): Input DataFrame mit Pass-Daten
    
    Returns:
        dict: Dictionary mit Statistiken
    """
    stats = {}
    
    if len(df) == 0:
        return stats
    
    # Grundlegende Zahlen
    stats['total_passes'] = len(df)
    
    # Erfolgsquote
    if 'outcome' in df.columns:
        successful_passes = len(df[df['outcome'] == 'Erfolgreich'])
        stats['success_rate'] = (successful_passes / len(df)) * 100 if len(df) > 0 else 0
        stats['successful_passes'] = successful_passes
    
    # Durchschnittliche Time to Release
    if 'Time to Release' in df.columns:
        time_to_release_clean = df['Time to Release'].dropna()
        if len(time_to_release_clean) > 0:
            stats['avg_time_to_release'] = time_to_release_clean.mean()
    
    # Durchschnittliche Passdistanz
    valid_passes = df.dropna(subset=['X', 'Y', 'X2', 'Y2'])
    if len(valid_passes) > 0:
        distances = np.sqrt(
            (valid_passes['X2'] - valid_passes['X'])**2 + 
            (valid_passes['Y2'] - valid_passes['Y'])**2
        )
        stats['avg_pass_distance'] = distances.mean()
        stats['total_distance'] = distances.sum()
    
    # Spieler-Statistiken
    if 'player' in df.columns:
        player_counts = df['player'].value_counts()
        stats['most_active_player'] = player_counts.index[0] if len(player_counts) > 0 else None
        stats['most_active_player_passes'] = player_counts.iloc[0] if len(player_counts) > 0 else 0
        stats['unique_players'] = len(player_counts)
    
    return stats

def create_color_mapping(df, column, default_colors=None):
    """
    Erstellt ein Farb-Mapping für eine Spalte
    
    Args:
        df (pd.DataFrame): Input DataFrame
        column (str): Spaltenname für Farb-Zuordnung
        default_colors (dict): Standard-Farben für bekannte Werte
    
    Returns:
        dict: Farb-Mapping
    """
    if default_colors is None:
        default_colors = {
            'Erfolgreich': '#00CD00',
            'Nicht Erfolgreich': '#FF0000', 
            'Flach': '#0000FF',
            'Hoch': '#FFFF00',
            'Multiple-Touch': '#FF8C00',
            'One-Touch': '#9932CC'
        }
    
    color_mapping = {}
    if column in df.columns:
        unique_values = sorted(df[column].dropna().unique())
        
        for value in unique_values:
            if str(value) in default_colors:
                color_mapping[value] = default_colors[str(value)]
            else:
                # Generiere eine konsistente Farbe basierend auf dem Hash
                color_mapping[value] = f'#{hash(str(value)) % 0xFFFFFF:06x}'
    
    return color_mapping

def display_match_info(match_info):
    """
    Zeigt Match-Informationen in einer schönen Formatierung an
    
    Args:
        match_info (dict): Dictionary mit Match-Informationen
    """
    if not match_info:
        return
    
    st.subheader("📋 Match-Informationen")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Match ID", match_info.get('match_id', 'N/A'))
        st.metric("Team", match_info.get('team', 'N/A'))
        
    with col2:
        st.metric("Datum", match_info.get('date', 'N/A'))
        st.metric("Gegner", match_info.get('opponent', 'N/A'))
        
    with col3:
        st.metric("Venue", match_info.get('venue', 'N/A'))
        st.metric("Jugendklasse", match_info.get('youth_level', 'N/A'))

def display_statistics_grid(stats):
    """
    Zeigt Statistiken in einem Grid-Layout an
    
    Args:
        stats (dict): Dictionary mit Statistiken
    """
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if 'total_passes' in stats:
            st.metric("Gesamt Pässe", stats['total_passes'])
        if 'successful_passes' in stats:
            st.metric("Erfolgreiche Pässe", stats['successful_passes'])
    
    with col2:
        if 'success_rate' in stats:
            st.metric("Erfolgsquote", f"{stats['success_rate']:.1f}%")
        if 'unique_players' in stats:
            st.metric("Aktive Spieler", stats['unique_players'])
    
    with col3:
        if 'avg_time_to_release' in stats:
            st.metric("Ø Time to Release", f"{stats['avg_time_to_release']:.2f}s")
        if 'most_active_player' in stats and stats['most_active_player']:
            st.metric("Aktivster Spieler", stats['most_active_player'])
    
    with col4:
        if 'avg_pass_distance' in stats:
            st.metric("Ø Passdistanz", f"{stats['avg_pass_distance']:.1f} Einheiten")
        if 'total_distance' in stats:
            st.metric("Gesamtdistanz", f"{stats['total_distance']:.0f} Einheiten") 