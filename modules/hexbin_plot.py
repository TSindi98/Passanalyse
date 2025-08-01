import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from .utils import create_football_field, calculate_pass_statistics, display_statistics_grid


def run_analysis(df_data, match_info):
    """
    Hauptfunktion für die Hexbin-Plot-Analyse
    """
    st.header("Hexbin Plot - Startpositionen der Pässe")
    st.markdown("**Visualisierung der Pass-Startpositionen basierend auf Spielerpositionen**")
    st.markdown("---")
    
    # Sidebar-Filter
    st.sidebar.subheader("🎛️ Filter-Optionen")
    
    # Position Filter
    available_positions = sorted(df_data['Position'].dropna().unique())
    if len(available_positions) == 0:
        st.error("❌ Keine Positionsdaten verfügbar")
        return
    
    selected_position = st.sidebar.selectbox(
        "Position auswählen:",
        options=available_positions,
        help="Wählen Sie eine Spielerposition aus"
    )
    
    # Outcome Filter
    available_outcomes = sorted(df_data['outcome'].dropna().unique()) if 'outcome' in df_data.columns else []
    if available_outcomes:
        selected_outcomes = st.sidebar.multiselect(
            "Pass-Outcomes:",
            options=available_outcomes,
            default=available_outcomes,
            help="Wählen Sie die Pass-Ergebnisse aus"
        )
    else:
        selected_outcomes = []
    
    # Halbzeit Filter
    available_halves = sorted(df_data['half'].dropna().unique()) if 'half' in df_data.columns else []
    if len(available_halves) > 1:
        selected_halves = st.sidebar.multiselect(
            "Halbzeit:",
            options=available_halves,
            default=available_halves,
            help="Wählen Sie die Halbzeiten aus"
        )
    else:
        selected_halves = available_halves
    
    # Daten filtern
    filtered_df = df_data[df_data['Position'] == selected_position].copy()
    
    if selected_outcomes and 'outcome' in df_data.columns:
        filtered_df = filtered_df[filtered_df['outcome'].isin(selected_outcomes)]
    
    if selected_halves and 'half' in df_data.columns:
        filtered_df = filtered_df[filtered_df['half'].isin(selected_halves)]
    
    # Entferne Zeilen mit NaN-Koordinaten
    filtered_df = filtered_df.dropna(subset=['X', 'Y'])
    
    if len(filtered_df) == 0:
        st.warning("⚠️ Keine Daten für die ausgewählten Filter vorhanden")
        return
    
    # Statistiken berechnen und anzeigen
    stats = calculate_pass_statistics(filtered_df)
    st.subheader(f"Statistiken für Position: {selected_position}")
    display_statistics_grid(stats)
    
    st.markdown("---")
    
    # Hexbin Plot erstellen
    plot_hexbin_analysis(filtered_df, selected_position, match_info)


def plot_hexbin_analysis(df, position, match_info):
    """
    Erstellt ein Hexbin-Plot der Pass-Startpositionen
    """
    # Custom Colormap erstellen - von grau zu schwarz
    grayscale_cmap = LinearSegmentedColormap.from_list(
        "GrayScale", 
        ['#a2a2a2', '#777777', '#4e4e4e', '#292929', '#000000'], 
        N=256
    )
    
    # Figure mit schwarzem Hintergrund erstellen
    fig, ax = plt.subplots(figsize=(14, 10))
    fig.patch.set_facecolor('black')  # Schwarzer Hintergrund
    ax.set_facecolor('black')  # Schwarzer Hintergrund für Achsen
    
    # Spielfeld manuell zeichnen (zentriert)
    field_width = 105
    field_height = 68
    
    # BVB-gelbes Spielfeld
    field_rect = patches.Rectangle((-field_width/2, -field_height/2), 
                                  field_width, field_height, 
                                  fill=True, color='#FDE100', alpha=0.9)
    ax.add_patch(field_rect)
    
    # Spielfeld-Linien (schwarz)
    field_outline = patches.Rectangle((-field_width/2, -field_height/2), 
                                     field_width, field_height, 
                                     fill=False, color='black', linewidth=2)
    ax.add_patch(field_outline)
    
    # Mittellinie
    ax.plot([0, 0], [-field_height/2, field_height/2], 'k-', linewidth=2)
    
    # Mittelfeldkreis
    center_circle_radius = field_width * 0.095
    center_circle = patches.Circle((0, 0), center_circle_radius, fill=False, color='black', linewidth=2)
    ax.add_patch(center_circle)
    
    # Strafräume
    penalty_area_width = field_width * 0.157
    penalty_area_height = field_height * 0.593
    ax.add_patch(patches.Rectangle((-field_width/2, -penalty_area_height/2), 
                                  penalty_area_width, penalty_area_height, 
                                  fill=False, color='black', linewidth=2))
    ax.add_patch(patches.Rectangle((field_width/2 - penalty_area_width, -penalty_area_height/2), 
                                  penalty_area_width, penalty_area_height, 
                                  fill=False, color='black', linewidth=2))
    
    # Titel setzen (gelbe Schrift)
    if isinstance(match_info, dict) and 'match_count' in match_info:
        # Multiple Matches
        title = f"Hexbin Plot: Position {position}\n({match_info['match_count']} Matches kombiniert)"
    else:
        # Single Match
        team = match_info.get('team', 'Team') if match_info else 'Team'
        opponent = match_info.get('opponent', 'Gegner') if match_info else 'Gegner'
        title = f"Hexbin Plot: Position {position}\n{team} vs {opponent}"
    
    ax.set_title(title, fontsize=18, fontweight='bold', pad=30, color='#FDE100')
    
    # Hexbin Plot
    if len(df) > 0:
        # Koordinaten für Hexbin (mit Anpassung an das Spielfeld-Koordinatensystem)
        x_coords = df['X'].values
        y_coords = df['Y'].values
        
        # Hexbin erstellen mit Extent-Parameter um auf Spielfeld zu begrenzen
        hexbin = ax.hexbin(x_coords, y_coords, 
                          gridsize=15, 
                          cmap=grayscale_cmap,
                          alpha=0.9,
                          edgecolors='black',
                          linewidths=0.3,
                          mincnt=1,
                          extent=[-field_width/2, field_width/2, -field_height/2, field_height/2])
        
        # Clipping-Rechteck erstellen um Hexagone auf Spielfeld zu begrenzen
        clip_rect = patches.Rectangle((-field_width/2, -field_height/2), 
                                     field_width, field_height, 
                                     transform=ax.transData)
        hexbin.set_clip_path(clip_rect)
        
        # Colorbar hinzufügen mit schwarzem Hintergrund und gelber Schrift
        cbar = plt.colorbar(hexbin, ax=ax, shrink=0.6, aspect=20, pad=0.02)
        cbar.set_label('Anzahl Pässe', rotation=270, labelpad=20, fontsize=12, color='#FDE100', fontweight='bold')
        cbar.ax.tick_params(colors='#FDE100', labelsize=10)  # Gelbe Tick-Labels
        # Schwarzer Hintergrund für Colorbar mit gelbem Rahmen
        cbar.ax.set_facecolor('black')
        cbar.outline.set_edgecolor('#FDE100')
        cbar.outline.set_linewidth(2)
        
        # Pass-Informationen unterhalb des Spielfelds
        info_text = f"Gesamt: {len(df)} Pässe"
        if 'outcome' in df.columns:
            successful = len(df[df['outcome'] == 'Erfolgreich'])
            success_rate = (successful / len(df)) * 100 if len(df) > 0 else 0
            info_text += f" | Erfolgsquote: {success_rate:.1f}%"
        
        # Text unterhalb des Spielfelds platzieren
        ax.text(0, -field_height/2 - 15, info_text, 
               ha='center', va='top',
               fontsize=14, fontweight='bold',
               color='#FDE100',
               bbox=dict(boxstyle='round,pad=0.5', facecolor='black', edgecolor='#FDE100', linewidth=2))
    
    # Achsen konfigurieren für zentriertes Spielfeld
    margin = 25
    ax.set_xlim(-field_width/2 - margin, field_width/2 + margin)
    ax.set_ylim(-field_height/2 - margin, field_height/2 + margin)
    ax.set_aspect('equal')
    ax.axis('off')  # Achsen verstecken
    
    # Plot in Streamlit anzeigen
    st.pyplot(fig)
    plt.close()
    
    # Zusätzliche Analyse-Optionen
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Detaillierte Heatmap zeigen", key="show_detailed_heatmap"):
            plot_detailed_heatmap(df, position)
    
    with col2:
        if len(df) > 0 and st.button("Daten-Export", key="export_data"):
            st.download_button(
                label="CSV herunterladen",
                data=df.to_csv(index=False),
                file_name=f"hexbin_data_{position}.csv",
                mime="text/csv"
            )


def plot_detailed_heatmap(df, position):
    """
    Erstellt eine detailliertere Heatmap-Analyse
    """
    st.subheader(f"Detaillierte Heatmap für Position: {position}")
    
    # Zwei Spalten für verschiedene Visualisierungen
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Startpositionen**")
        # BVB-Design für Startpositionen
        fig1, ax1 = plt.subplots(figsize=(8, 6))
        fig1.patch.set_facecolor('black')
        ax1.set_facecolor('black')
        
        # Spielfeld zeichnen
        field_width, field_height = 105, 68
        field_rect = patches.Rectangle((-field_width/2, -field_height/2), 
                                      field_width, field_height, 
                                      fill=True, color='#FDE100', alpha=0.9)
        ax1.add_patch(field_rect)
        
        if len(df) > 0:
            # Scatter Plot mit gelber Färbung
            scatter = ax1.scatter(df['X'], df['Y'], 
                                c='#FDE100', 
                                alpha=0.8, 
                                s=40,
                                edgecolors='black',
                                linewidth=1)
            
            ax1.set_title(f"Startpositionen - {position}", fontsize=14, fontweight='bold', color='#FDE100', pad=20)
        
        # Achsen konfigurieren
        margin = 15
        ax1.set_xlim(-field_width/2 - margin, field_width/2 + margin)
        ax1.set_ylim(-field_height/2 - margin, field_height/2 + margin)
        ax1.set_aspect('equal')
        ax1.axis('off')
        
        st.pyplot(fig1)
        plt.close()
    
    with col2:
        st.markdown("**Endpositionen**")
        # BVB-Design für Endpositionen
        fig2, ax2 = plt.subplots(figsize=(8, 6))
        fig2.patch.set_facecolor('black')
        ax2.set_facecolor('black')
        
        # Spielfeld zeichnen
        field_rect2 = patches.Rectangle((-field_width/2, -field_height/2), 
                                       field_width, field_height, 
                                       fill=True, color='#FDE100', alpha=0.9)
        ax2.add_patch(field_rect2)
        
        if len(df) > 0 and 'X2' in df.columns and 'Y2' in df.columns:
            valid_end_positions = df.dropna(subset=['X2', 'Y2'])
            if len(valid_end_positions) > 0:
                scatter2 = ax2.scatter(valid_end_positions['X2'], valid_end_positions['Y2'], 
                                     c='#FDE100', 
                                     alpha=0.8, 
                                     s=40,
                                     edgecolors='black',
                                     linewidth=1)
                
                ax2.set_title(f"Endpositionen - {position}", fontsize=14, fontweight='bold', color='#FDE100', pad=20)
            else:
                ax2.text(0, 0, "Keine Endpositions-Daten verfügbar", 
                        ha='center', va='center', fontsize=12, color='#FDE100', fontweight='bold')
        else:
            ax2.text(0, 0, "Keine Endpositions-Daten verfügbar", 
                    ha='center', va='center', fontsize=12, color='#FDE100', fontweight='bold')
        
        # Achsen konfigurieren
        ax2.set_xlim(-field_width/2 - margin, field_width/2 + margin)
        ax2.set_ylim(-field_height/2 - margin, field_height/2 + margin)
        ax2.set_aspect('equal')
        ax2.axis('off')
        
        st.pyplot(fig2)
        plt.close()


def plot_position_comparison(df_data):
    """
    Vergleicht mehrere Positionen in einem Grid
    """
    st.subheader("🔄 Positions-Vergleich")
    
    available_positions = sorted(df_data['Position'].dropna().unique())
    
    if len(available_positions) < 2:
        st.warning("⚠️ Mindestens 2 Positionen erforderlich für Vergleich")
        return
    
    selected_positions = st.multiselect(
        "Positionen für Vergleich auswählen:",
        options=available_positions,
        default=available_positions[:4] if len(available_positions) >= 4 else available_positions
    )
    
    if len(selected_positions) < 2:
        st.warning("⚠️ Bitte wählen Sie mindestens 2 Positionen aus")
        return
    
    # Grid erstellen mit schwarzem Hintergrund
    cols = min(2, len(selected_positions))
    rows = (len(selected_positions) + cols - 1) // cols
    
    fig, axes = plt.subplots(rows, cols, figsize=(14, 7*rows))
    fig.patch.set_facecolor('black')  # Schwarzer Hintergrund
    
    if rows == 1:
        axes = [axes] if cols == 1 else axes
    else:
        axes = axes.flatten()
    
    for i, position in enumerate(selected_positions):
        if i < len(axes):
            ax = axes[i]
            ax.set_facecolor('black')  # Schwarzer Hintergrund für jede Achse
            position_data = df_data[df_data['Position'] == position].dropna(subset=['X', 'Y'])
            
            if len(position_data) > 0:
                # Mini-Spielfeld zeichnen - BVB Gelb
                field_width, field_height = 105, 68
                ax.add_patch(patches.Rectangle((-field_width/2, -field_height/2), 
                                             field_width, field_height, 
                                             fill=True, color='#FDE100', alpha=0.9))
                
                # Hexbin mit Graustufen und Spielfeld-Begrenzung
                grayscale_cmap = LinearSegmentedColormap.from_list(
                    "GrayScale", 
                    ['#a2a2a2', '#777777', '#4e4e4e', '#292929', '#000000'], 
                    N=256
                )
                hexbin = ax.hexbin(position_data['X'], position_data['Y'], 
                                 gridsize=8, 
                                 cmap=grayscale_cmap,
                                 alpha=0.9,
                                 extent=[-field_width/2, field_width/2, -field_height/2, field_height/2])
                
                # Clipping auf Spielfeld begrenzen
                clip_rect = patches.Rectangle((-field_width/2, -field_height/2), 
                                            field_width, field_height, 
                                            transform=ax.transData)
                hexbin.set_clip_path(clip_rect)
                
                ax.set_title(f"{position} ({len(position_data)} Pässe)", 
                           fontweight='bold', color='#FDE100', fontsize=12, pad=10)
                ax.set_xlim(-field_width/2-5, field_width/2+5)
                ax.set_ylim(-field_height/2-5, field_height/2+5)
                ax.set_aspect('equal')
                ax.axis('off')
    
    # Leere Subplots verstecken
    for i in range(len(selected_positions), len(axes)):
        axes[i].set_visible(False)
        axes[i].set_facecolor('black')
    
    plt.tight_layout()
    st.pyplot(fig)
    plt.close() 