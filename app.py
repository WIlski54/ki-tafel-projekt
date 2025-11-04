from flask import Flask, jsonify

# Die Flask-App initialisieren
app = Flask(__name__)

# Dies ist unsere erste "Route" oder "Endpunkt"
# Wenn jemand /api/test aufruft, wird diese Funktion ausgeführt
@app.route('/api/test')
def hello_world():
    # Wir senden eine JSON-Antwort, so wie es eine echte API tun würde
    return jsonify(message="Hallo Welt vom Server!")

# (Wir fügen das hier hinzu, damit es auf Render funktioniert)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)