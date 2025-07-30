# 🏟️ Fußball Pass-Analyse Dashboard

Ein modulares Streamlit-Dashboard zur Analyse von Fußball-Pass-Daten basierend auf JSON-Event-Daten.

## 📁 Projektstruktur

```
├── main.py                     # Haupt-Dashboard
├── modules/                    # Analyse-Module
│   ├── __init__.py
│   ├── utils.py               # Gemeinsame Hilfsfunktionen
│   ├── app_coordinates.py     # Koordinaten-Analyse
│   ├── heatmap.py            # Heatmap-Analyse
│   └── passnetzwerk.py       # Passnetzwerk-Analyse
├── requirements.txt           # Python-Abhängigkeiten
└── README_Dashboard.md        # Projektdokumentation
```

## 🚀 Installation

1. **Repository klonen:**
```bash
git clone <repository-url>
cd shot-plotter
```

2. **Abhängigkeiten installieren:**
```bash
pip install -r requirements.txt
```

3. **Dashboard starten:**
```bash
streamlit run main.py
```

## 📊 Verfügbare Analyse-Module

### 🎯 Koordinaten-Analyse (`app_coordinates.py`)
- **Zweck:** Detaillierte Pass-Visualisierung auf einem Fußballfeld
- **Features:**
  - Umfassende Filter-Optionen (Spieler, Outcomes, technische Details)
  - Farbkodierung nach verschiedenen Kriterien
  - Unterscheidung zwischen hohen und flachen Pässen
  - Zeit-basierte Filter
  - Detaillierte Statistiken

### 🔥 Heatmap-Analyse (`heatmap.py`)
- **Zweck:** Visualisierung der Pass-Häufigkeit nach Spielfeld-Bereichen
- **Features:**
  - Start- und Endpositionen-Heatmaps
  - Spieler-spezifische Heatmaps
  - Hotspot-Analyse
  - Anpassbare Auflösung und Farbschemata
  - Fokus auf erfolgreiche Pässe

### 🕸️ Passnetzwerk-Analyse (`passnetzwerk.py`)
- **Zweck:** Analyse der Spieler-Verbindungen und Pass-Netzwerke
- **Features:**
  - **Spieler-Netzwerk:** Interaktive Netzwerk-Diagramme zwischen einzelnen Spielern
  - **Positions-Netzwerk:** 🏟️ Neue taktische Analyse zwischen Spielerpositionen
  - Verschiedene Layout-Algorithmen
  - Netzwerk-Metriken (Dichte, Zentralität, Clustering)
  - Pass-Matrix Heatmap
  - Top Pass-Verbindungen
  - **Professionelle Felddarstellung:** Mit `mplsoccer` für realistische Visualisierung
  - **Taktische Einblicke:** Ideal für Formations- und Spielsystem-Analyse

## 🔧 Gemeinsame Hilfsfunktionen (`utils.py`)

- **`create_football_field()`:** Standardisiertes Fußballfeld erstellen
- **`calculate_pass_statistics()`:** Grundlegende Pass-Statistiken berechnen
- **`display_statistics_grid()`:** Statistiken in Grid-Layout anzeigen
- **`filter_dataframe_by_outcome()`:** DataFrame nach Outcomes filtern
- **`create_color_mapping()`:** Farb-Zuordnungen erstellen

## 📋 Datenformat

Das Dashboard erwartet JSON-Dateien mit folgender Struktur:

```json
{
  "events_by_match": {
    "match_id": {
      "match_info": {
        "match_id": "...",
        "team": "...",
        "date": "...",
        "opponent": "...",
        "venue": "...",
        "youth_level": "..."
      },
      "events": [
        {
          "action_type": "PASS",
          "start_x": 10.5,
          "start_y": 15.2,
          "end_x": 25.3,
          "end_y": 20.1,
          "player": "Spielername",
          "outcome": "Erfolgreich",
          "timestamp": 123.45,
          "additional_data": {
            "Passhöhe": "Flach",
            "Gegnerdruck": "Niedrig",
            "Time to Release": 1.2
          },
          "passing_network": {
            "passed_from": "Spieler A",
            "passed_to": "Spieler B"
          }
        }
      ]
    }
  }
}
```

## 🎮 Verwendung

1. **Dashboard starten:** `streamlit run main.py`
2. **JSON-Datei hochladen** über die Sidebar
3. **Match auswählen** aus den verfügbaren Optionen
4. **Analyse-Modul wählen** über die Navigation
5. **Filter anpassen** für detaillierte Analysen

## 🔄 Erweiterbarkeit

### Neues Modul hinzufügen:

1. **Modul erstellen:** `modules/neues_modul.py`
```python
import streamlit as st
from .utils import create_football_field

def run_analysis(df, match_info):
    st.header("🆕 Neues Modul")
    # Implementierung...
```

2. **In main.py registrieren:**
```python
from modules import neues_modul

analysis_modules = {
    # ... bestehende Module
    "Neues Modul": {
        "module": neues_modul,
        "description": "Beschreibung des neuen Moduls"
    }
}
```

## 📦 Abhängigkeiten

- **streamlit:** Web-Interface
- **pandas:** Datenverarbeitung
- **numpy:** Numerische Berechnungen
- **matplotlib:** Grundlegende Visualisierungen
- **seaborn:** Erweiterte Visualisierungen
- **networkx:** Netzwerk-Analyse

## 🐛 Troubleshooting

### Häufige Probleme:

1. **Import-Fehler:** Überprüfen Sie, ob alle Abhängigkeiten installiert sind
2. **JSON-Format-Fehler:** Stellen Sie sicher, dass die JSON-Struktur korrekt ist
3. **Keine Pass-Daten:** Überprüfen Sie die Filter-Einstellungen
4. **Visualisierung nicht sichtbar:** Überprüfen Sie die Browser-Kompatibilität

### Debug-Modus:

Jedes Modul enthält einen Debug-Bereich mit:
- Anzahl gefilterter Datensätze
- Angewendete Filter-Bereiche
- Datenvorschau

## 🤝 Beitragen

1. Fork das Repository
2. Erstellen Sie einen Feature-Branch
3. Implementieren Sie Ihre Änderungen
4. Testen Sie gründlich
5. Erstellen Sie einen Pull Request

## 📄 Lizenz

Siehe [LICENSE](LICENSE) für Details.

---

**🎯 Entwickelt für die professionelle Fußball-Datenanalyse** 