# 🚀 Installation & Setup

## Schnellstart

### 1. Standard Installation
```bash
pip install -r requirements.txt
```

### 2. Positions-Passnetzwerk (Neu!)
Das neue **Positions-Passnetzwerk** benötigt `mplsoccer` für professionelle Fußballfeld-Darstellungen:

```bash
pip install mplsoccer>=1.3.0
```

### 3. Conda Environment (Empfohlen)
```bash
# Environment erstellen
conda create -n shot-plotter python=3.9
conda activate shot-plotter

# Alle Abhängigkeiten installieren
pip install -r requirements.txt
```

## 🔧 Verifikation

Testen Sie die Installation:
```bash
python -c "import mplsoccer; print('mplsoccer ✓')"
python -c "import networkx; print('networkx ✓')"
python -c "import streamlit; print('streamlit ✓')"
```

## 🏟️ Neue Features

### Positions-Passnetzwerk
- **Was ist neu?** Pass-Verbindungen zwischen Spielerpositionen statt einzelnen Spielern
- **Warum wichtig?** Zeigt taktische Muster und Formationsstrukturen
- **Wie nutzen?** In der Passnetzwerk-Analyse → "Positions-Netzwerk" auswählen

### Vorteile
✅ **Taktische Einblicke:** Sehen Sie, wie Positionen miteinander interagieren  
✅ **Professionelle Darstellung:** Realistische Fußballfeld-Visualisierung  
✅ **Interaktive Filter:** Anpassbare Mindest-Passanzahl und Visualisierungsoptionen  
✅ **Detaillierte Metriken:** Aktivste Positionen und stärkste Verbindungen  

## 🐳 Docker Setup

Das Dockerfile wurde automatisch aktualisiert und installiert alle neuen Abhängigkeiten:

```bash
docker build -t passanalyse .
docker run -p 8502:8502 passanalyse
```

## 🆘 Fehlerbehebung

### mplsoccer Import-Fehler
```bash
# Neuinstallation
pip uninstall mplsoccer
pip install mplsoccer>=1.3.0
```

### Conda Konflikte
```bash
conda install mplsoccer -c conda-forge
```

### Memory Issues
Falls die Visualisierung bei großen Datensätzen langsam ist:
- Reduzieren Sie die Mindest-Passanzahl
- Verwenden Sie Zeitfilter für kleinere Datenmengen 