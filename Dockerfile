FROM python:3.9-slim

WORKDIR /app

# Kopiere requirements.txt zuerst für besseres Caching
COPY requirements.txt .

# Installiere Abhängigkeiten aus requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Kopiere die komplette App-Struktur (inklusive modules/)
COPY . .

# Exponiere Port 8502 (verschiedene Ports für verschiedene Apps)
EXPOSE 8502

# Starte die Pass-Analyse App
CMD ["streamlit", "run", "main.py", "--server.port=8502", "--server.address=0.0.0.0"] 