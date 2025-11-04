import os
from flask import Flask, jsonify, send_from_directory, request
from dotenv import load_dotenv # Lädt .env-Dateien für lokales Testen
import google.generativeai as genai # Für die KI-Logik (Gemini)
from googleapiclient.discovery import build # Für die Google Bildsuche

# --- 1. Initialisierung und Laden der API-Schlüssel ---

# Lade die .env-Datei, wenn wir lokal entwickeln
# (Auf Render passiert das automatisch über die Environment-Variablen)
load_dotenv()

# Lese die API-Schlüssel aus der Umgebung
# os.environ.get() funktioniert lokal (.env) UND auf Render
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
SEARCH_API_KEY = os.environ.get("CUSTOM_SEARCH_API_KEY")
SEARCH_CX = os.environ.get("CUSTOM_SEARCH_CX")

# --- 2. API-Clients konfigurieren ---

# Gemini (Sprachmodell)
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash') # Verwende das schnelle Flash-Modell

# Google Bildsuche (Custom Search)
# Wir erstellen eine Funktion, um den Service bei Bedarf zu bauen
def get_google_search_service():
    return build("customsearch", "v1", developerKey=SEARCH_API_KEY)

# --- 3. Flask-App einrichten ---

app = Flask(__name__, static_folder='static')

# --- 4. KI-HELFERFUNKTIONEN (Das Gehirn) ---

def get_search_query_from_gemini(user_question):
    """
    Nimmt die Frage des Schülers und bittet die KI, einen
    präzisen, FAKTISCHEN Google-Bildsuchbegriff zu erstellen.
    """
    prompt = f"""
    Ein Schüler hat folgende Frage: "{user_question}"
    Ich brauche einen präzisen, FAKTISCHEN Suchbegriff für die Google-Bildsuche,
    um das beste Diagramm oder Schema zu dieser Frage zu finden.
    Gib mir NUR den Suchbegriff und absolut keinen anderen Text.
    
    Beispiel-Frage: Wie sieht ein Erlenmeyerkolben aus?
    Antwort: Erlenmeyerkolben Diagramm
    
    Beispiel-Frage: Wie ist ein DNA-Molekül aufgebaut?
    Antwort: Aufbau DNA-Molekül Doppelhelix Schema
    
    Beispiel-Frage: was ist die mitose
    Antwort: Phasen der Mitose Diagramm
    
    Deine Aufgabe: "{user_question}"
    Antwort:
    """
    
    try:
        response = model.generate_content(prompt)
        # Wir bereinigen die Antwort, um sicherzustellen, dass es nur der Suchbegriff ist
        search_query = response.text.strip().replace('"', '')
        print(f"[Gemini] Frage '{user_question}' -> Suchbegriff '{search_query}'")
        return search_query
    except Exception as e:
        print(f"Fehler bei Gemini API: {e}")
        return user_question # Im Notfall die Originalfrage verwenden

def search_google_for_image(search_query):
    """
    Ruft die Google Custom Search API auf und gibt die URL des ersten Bildes zurück.
    """
    try:
        service = get_google_search_service()
        # Wir suchen nach 'searchType': 'image' und 'safe': 'active' (sehr wichtig!)
        result = service.cse().list(
            q=search_query,
            cx=SEARCH_CX,
            searchType='image',
            safe='active',
            num=1 # Wir brauchen nur das EINE beste Ergebnis
        ).execute()
        
        # Die URL des ersten Bildes extrahieren
        if 'items' in result and len(result['items']) > 0:
            image_url = result['items'][0]['link']
            print(f"[Google Search] Suchbegriff '{search_query}' -> Bild-URL gefunden.")
            return image_url
        else:
            print(f"[Google Search] Keine Bilder gefunden für: {search_query}")
            return None
    except Exception as e:
        print(f"Fehler bei Google Search API: {e}")
        return None

# --- 5. API-ROUTEN (Die Endpunkte) ---

# Der NEUE Endpunkt, der die Logik enthält
@app.route('/api/ask', methods=['POST'])
def ask_ki():
    # 1. Die Frage des Nutzers aus der Anfrage holen
    data = request.json
    if not data or 'question' not in data:
        return jsonify(error="Keine Frage (question) im JSON-Body gefunden."), 400
    
    user_question = data['question']
    
    # --- Unser Workflow ausführen ---
    # Schritt 1: KI fragen, was gesucht werden soll
    search_query = get_search_query_from_gemini(user_question)
    
    # Schritt 2: Google nach dem Bild fragen
    image_url = search_google_for_image(search_query)
    
    # 3. Eine Antwort erstellen
    response_data = {
        'text': f"Hier sind die Ergebnisse für: '{search_query}'",
        'imageUrl': image_url
    }
    
    # 4. Die Antwort an das Frontend zurücksenden
    return jsonify(response_data)


# Die FRONTEND-ROUTE (Startseite)
# Diese Route liefert unsere index.html an den Browser
@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

# (Den if __name__ Teil für lokales Testen behalten)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)