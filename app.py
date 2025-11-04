from flask import Flask, jsonify, send_from_directory

# Die Flask-App initialisieren
# static_folder='static' sagt Flask, wo unsere index.html liegt
app = Flask(__name__, static_folder='static')

# API-ROUTE (Backend)
# Diese Route bleibt genau wie sie war.
@app.route('/api/test')
def hello_world():
    return jsonify(message="Hallo Welt! Die API wurde erfolgreich gerufen!")

# FRONTEND-ROUTE (Startseite)
# Diese Route liefert unsere index.html an den Browser
@app.route('/')
def serve_index():
    # 'static' ist der Ordner, 'index.html' die Datei
    return send_from_directory(app.static_folder, 'index.html')

# (Wir brauchen den 'if __name__' Teil nicht mehr,
# da Gunicorn die App direkt startet. 
# Es schadet aber nicht, ihn für lokales Testen zu lassen.)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)