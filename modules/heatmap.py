import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Optional seaborn import
try:
    import seaborn as sns
    HAS_SEABORN = True
except ImportError:
    HAS_SEABORN = False

from .utils import create_football_field, filter_dataframe_by_outcome, calculate_pass_statistics, display_statistics_grid

def run_analysis(df, match_info):
    """
    Hauptfunktion für die Heatmap-Analyse
    
    Args:
        df (pd.DataFrame): DataFrame mit Pass-Daten
        match_info (dict): Match-Informationen
    """
    st.header("🔥 Heatmap-Analyse")
    st.markdown("Visualisierung der Pass-Häufigkeit nach Spielfeld-Bereichen")
    
    # Warnung anzeigen, wenn seaborn nicht verfügbar ist
    if not HAS_SEABORN:
        st.warning("⚠️ Seaborn nicht verfügbar. Einige erweiterte Visualisierungen sind möglicherweise nicht verfügbar.")
    
    # Sidebar für Filter
    st.sidebar.markdown("---")
    st.sidebar.header("🔥 Heatmap-Optionen")
    
    # Filter-Optionen
    with st.sidebar.expander("⚙️ Heatmap-Einstellungen", expanded=True):
        # Outcome Filter
        outcomes = sorted(df['outcome'].dropna().unique())
        selected_outcomes = st.multiselect(
            "Pass-Outcomes", 
            outcomes, 
            default=['Erfolgreich'] if 'Erfolgreich' in outcomes else outcomes,
            key="heatmap_outcome_filter",
            help="Wählen Sie die zu analysierenden Pass-Outcomes"
        )
        
        # Spieler Filter
        players = sorted(df['player'].dropna().unique())
        selected_players = st.multiselect(
            "Spieler", 
            players, 
            default=players,
            key="heatmap_player_filter",
            help="Wählen Sie die zu analysierenden Spieler"
        )
        
        # Heatmap-Parameter
        bins = st.slider(
            "Auflösung (Bins)",
            min_value=10,
            max_value=50,
            value=25,
            key="heatmap_bins",
            help="Höhere Werte = feinere Auflösung"
        )
        
        colormap = st.selectbox(
            "Farbschema",
            ['YlOrRd', 'hot', 'viridis', 'plasma', 'inferno', 'Blues', 'Reds'],
            index=0,
            key="heatmap_colormap"
        )
        
        alpha = st.slider(
            "Transparenz",
            min_value=0.3,
            max_value=1.0,
            value=0.7,
            step=0.1,
            key="heatmap_alpha"
        )
    
    # Zeitfilter
    with st.sidebar.expander("⏱️ Zeit-Filter"):
        min_timestamp = float(df['timestamp'].min())
        max_timestamp = float(df['timestamp'].max())
        
        if max_timestamp > min_timestamp:
            timestamp_range = st.slider(
                "Timestamp Bereich (Sekunden)",
                min_value=min_timestamp,
                max_value=max_timestamp,
                value=(min_timestamp, max_timestamp),
                step=0.1,
                key="heatmap_timestamp_slider"
            )
        else:
            timestamp_range = (min_timestamp, max_timestamp)
    
    # Erweiterte Filter
    with st.sidebar.expander("🔍 Erweiterte Filter"):
        # Passhöhe Filter
        if 'Passhöhe' in df.columns:
            passhoehe_values = sorted(df['Passhöhe'].dropna().unique())
            selected_passhoehe = st.multiselect(
                "Passhöhe", 
                passhoehe_values, 
                default=passhoehe_values,
                key="heatmap_passhoehe_filter"
            )
        else:
            selected_passhoehe = []
        
        # Gegnerdruck Filter
        if 'Gegnerdruck' in df.columns:
            gegnerdruck_values = sorted(df['Gegnerdruck'].dropna().unique())
            selected_gegnerdruck = st.multiselect(
                "Gegnerdruck", 
                gegnerdruck_values, 
                default=gegnerdruck_values,
                key="heatmap_gegnerdruck_filter"
            )
        else:
            selected_gegnerdruck = []

    # === DATEN FILTERN ===
    df_filtered = df.copy()
    
    # Grundlegende Filter anwenden
    if len(selected_outcomes) < len(outcomes):
        df_filtered = df_filtered[df_filtered['outcome'].isin(selected_outcomes)]
    
    if len(selected_players) < len(players):
        df_filtered = df_filtered[df_filtered['player'].isin(selected_players)]
    
    # Zeitfilter
    df_filtered = df_filtered[
        (df_filtered['timestamp'] >= timestamp_range[0]) & 
        (df_filtered['timestamp'] <= timestamp_range[1])
    ]
    
    # Erweiterte Filter
    if selected_passhoehe and 'Passhöhe' in df.columns:
        df_filtered = df_filtered[df_filtered['Passhöhe'].isin(selected_passhoehe)]
    
    if selected_gegnerdruck and 'Gegnerdruck' in df.columns:
        df_filtered = df_filtered[df_filtered['Gegnerdruck'].isin(selected_gegnerdruck)]
    
    # Entferne Zeilen ohne Koordinaten
    df_filtered = df_filtered.dropna(subset=['X', 'Y'])
    
    # === HEATMAP ERSTELLEN ===
    if len(df_filtered) > 0:
        st.subheader("🔥 Pass-Startpositionen Heatmap")
        
        # Erstelle das Spielfeld
        fig, ax = create_football_field()
        
        # Extrahiere Koordinaten
        x_coords = df_filtered['X'].values
        y_coords = df_filtered['Y'].values
        
        # Erstelle 2D-Histogramm für Heatmap
        field_width = 105
        field_height = 68
        
        # Definiere Bins für das Histogramm
        x_edges = np.linspace(-field_width/2, field_width/2, bins + 1)
        y_edges = np.linspace(-field_height/2, field_height/2, bins + 1)
        
        # Berechne das Histogramm
        hist, x_edges, y_edges = np.histogram2d(x_coords, y_coords, bins=[x_edges, y_edges])
        
        # Erstelle Meshgrid für die Heatmap
        X, Y = np.meshgrid(x_edges[:-1], y_edges[:-1])
        
        # Zeichne die Heatmap
        im = ax.imshow(hist.T, extent=[-field_width/2, field_width/2, -field_height/2, field_height/2],
                      origin='lower', cmap=colormap, alpha=alpha, interpolation='gaussian')
        
        # Füge Colorbar hinzu
        cbar = plt.colorbar(im, ax=ax, shrink=0.6, aspect=30)
        cbar.set_label('Anzahl Pässe', rotation=270, labelpad=15)
        
        # Titel setzen
        plt.title(f'Heatmap: Pass-Startpositionen ({len(df_filtered)} Pässe)', 
                  fontsize=16, fontweight='bold', pad=20)
        
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close()
        
        # === ZUSÄTZLICHE HEATMAP: ENDPOSITIONEN ===
        # Nur wenn Endkoordinaten verfügbar sind
        df_with_end = df_filtered.dropna(subset=['X2', 'Y2'])
        
        if len(df_with_end) > 0:
            st.subheader("🎯 Pass-Endpositionen Heatmap")
            
            # Erstelle zweites Spielfeld
            fig2, ax2 = create_football_field()
            
            # Extrahiere End-Koordinaten
            x2_coords = df_with_end['X2'].values
            y2_coords = df_with_end['Y2'].values
            
            # Berechne das Histogramm für Endpositionen
            hist2, x_edges2, y_edges2 = np.histogram2d(x2_coords, y2_coords, bins=[x_edges, y_edges])
            
            # Zeichne die Heatmap
            im2 = ax2.imshow(hist2.T, extent=[-field_width/2, field_width/2, -field_height/2, field_height/2],
                            origin='lower', cmap=colormap, alpha=alpha, interpolation='gaussian')
            
            # Füge Colorbar hinzu
            cbar2 = plt.colorbar(im2, ax=ax2, shrink=0.6, aspect=30)
            cbar2.set_label('Anzahl Pässe', rotation=270, labelpad=15)
            
            # Titel setzen
            plt.title(f'Heatmap: Pass-Endpositionen ({len(df_with_end)} Pässe)', 
                      fontsize=16, fontweight='bold', pad=20)
            
            plt.tight_layout()
            st.pyplot(fig2, use_container_width=True)
            plt.close()
        
        # === HOTSPOT-ANALYSE ===
        st.subheader("📍 Hotspot-Analyse")
        
        # Finde die aktivsten Bereiche
        hist_flat = hist.flatten()
        sorted_indices = np.argsort(hist_flat)[::-1]
        
        # Top-5 Hotspots
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Top 5 Aktivste Bereiche (Startpositionen):**")
            for i in range(min(5, len(sorted_indices))):
                if hist_flat[sorted_indices[i]] > 0:
                    # Konvertiere flachen Index zurück zu 2D
                    y_idx, x_idx = np.unravel_index(sorted_indices[i], hist.T.shape)
                    x_center = (x_edges[x_idx] + x_edges[x_idx + 1]) / 2
                    y_center = (y_edges[y_idx] + y_edges[y_idx + 1]) / 2
                    count = int(hist_flat[sorted_indices[i]])
                    
                    st.write(f"{i+1}. Position ({x_center:.1f}, {y_center:.1f}): **{count} Pässe**")
        
        with col2:
            if len(df_with_end) > 0:
                st.write("**Top 5 Aktivste Bereiche (Endpositionen):**")
                hist2_flat = hist2.flatten()
                sorted_indices2 = np.argsort(hist2_flat)[::-1]
                
                for i in range(min(5, len(sorted_indices2))):
                    if hist2_flat[sorted_indices2[i]] > 0:
                        y_idx, x_idx = np.unravel_index(sorted_indices2[i], hist2.T.shape)
                        x_center = (x_edges2[x_idx] + x_edges2[x_idx + 1]) / 2
                        y_center = (y_edges2[y_idx] + y_edges2[y_idx + 1]) / 2
                        count = int(hist2_flat[sorted_indices2[i]])
                        
                        st.write(f"{i+1}. Position ({x_center:.1f}, {y_center:.1f}): **{count} Pässe**")
        
        # === SPIELER-HEATMAP ===
        if len(players) > 1:
            st.subheader("👤 Spieler-spezifische Heatmaps")
            
            # Wähle Spieler für Vergleich
            compare_players = st.multiselect(
                "Spieler für Vergleich auswählen (max. 4):",
                players,
                default=players[:min(4, len(players))],
                key="heatmap_compare_players"
            )
            
            if compare_players:
                # Erstelle Subplots
                n_players = len(compare_players)
                cols = min(2, n_players)
                rows = (n_players + 1) // 2
                
                fig, axes = plt.subplots(rows, cols, figsize=(14*cols, 9*rows))
                if n_players == 1:
                    axes = [axes]
                elif rows == 1:
                    axes = axes.reshape(1, -1)
                
                for i, player in enumerate(compare_players):
                    row = i // cols
                    col = i % cols
                    ax = axes[row, col] if rows > 1 else axes[col]
                    
                    # Filtere Daten für diesen Spieler
                    player_data = df_filtered[df_filtered['player'] == player]
                    
                    if len(player_data) > 0:
                        # Erstelle Spielfeld für diesen Spieler
                        field_width = 105
                        field_height = 68
                        
                        # Zeichne Spielfeld
                        ax.add_patch(plt.Rectangle((-field_width/2, -field_height/2), field_width, field_height, 
                                                  fill=True, color='#036602', alpha=0.3))
                        ax.add_patch(plt.Rectangle((-field_width/2, -field_height/2), field_width, field_height, 
                                                  fill=False, color='white', linewidth=2))
                        
                        # Heatmap für diesen Spieler
                        x_player = player_data['X'].values
                        y_player = player_data['Y'].values
                        
                        hist_player, _, _ = np.histogram2d(x_player, y_player, bins=[x_edges, y_edges])
                        
                        im_player = ax.imshow(hist_player.T, 
                                            extent=[-field_width/2, field_width/2, -field_height/2, field_height/2],
                                            origin='lower', cmap=colormap, alpha=alpha, interpolation='gaussian')
                        
                        ax.set_xlim(-field_width/2 - 5, field_width/2 + 5)
                        ax.set_ylim(-field_height/2 - 5, field_height/2 + 5)
                        ax.set_aspect('equal')
                        ax.axis('off')
                        ax.set_title(f'{player}\n({len(player_data)} Pässe)', fontweight='bold')
                
                # Entferne leere Subplots
                if n_players < rows * cols:
                    for i in range(n_players, rows * cols):
                        row = i // cols
                        col = i % cols
                        ax = axes[row, col] if rows > 1 else axes[col]
                        ax.remove()
                
                plt.tight_layout()
                st.pyplot(fig, use_container_width=True)
                plt.close()
        
        # === STATISTIKEN ===
        st.header("📊 Heatmap-Statistiken")
        
        # Berechne Statistiken
        stats = calculate_pass_statistics(df_filtered)
        stats['original_total'] = len(df)
        
        # Zeige Statistiken
        display_statistics_grid(stats)
        
        # Zusätzliche Heatmap-spezifische Statistiken
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Aktive Feldbereiche", f"{np.sum(hist > 0)}")
            
        with col2:
            if len(df_with_end) > 0:
                st.metric("Pässe mit Endkoordinaten", f"{len(df_with_end)}")
        
        with col3:
            max_density = np.max(hist)
            st.metric("Max. Pässe pro Bereich", f"{int(max_density)}")
    
    else:
        st.warning("⚠️ Keine Daten nach Anwendung der Filter verfügbar.")
        st.info("Versuchen Sie, die Filterkriterien zu lockern.") 