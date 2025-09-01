# app.py - Wersja z poprawionym, niezawodnym zamykaniem

import os
import json
import sys
import webview
from flask import Flask, jsonify, abort, send_from_directory, render_template, request, Response
from flask_cors import CORS

# Dodajemy główny folder projektu do ścieżki, aby znaleźć moduły
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Importujemy nasz parser
from pyctbparser.__main__ import parse_ctb_file
from pyctbparser.parser import decompress_ctb

# --- Konfiguracja Aplikacji ---
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

def get_base_path():
    """Zwraca bazową ścieżkę do zasobów, działającą zarówno dla skryptu, jak i dla wersji .exe."""
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # Uruchomiono z paczki PyInstaller - zasoby są w tym samym folderze co .exe
        return os.path.dirname(sys.executable)
    else:
        # Uruchomiono jako zwykły skrypt .py - zasoby są w folderze nadrzędnym
        return os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Ustalenie ścieżki bazowej
BASE_DIR = get_base_path()
STYLES_JSON_PATH = os.path.join(BASE_DIR, "styles.json")
STYLES_DIR = os.path.join(BASE_DIR, "Styles")

# --- Endpointy Aplikacji Webowej ---
@app.route('/')
def index():
    """Serwuje główny plik HTML."""
    return render_template('index.html')

# --- Definicja Punktów API (Endpointów) ---

@app.route('/api/styles', methods=['GET'])
def get_all_styles():
    """Zwraca zawartość pliku styles.json."""
    try:
        with open(STYLES_JSON_PATH, 'r', encoding='utf-8') as f:
            return jsonify(json.load(f))
    except FileNotFoundError:
        abort(440, description="Plik styles.json nie znaleziony. Uruchom `python scripts/merger_ctb.py`.")
    except json.JSONDecodeError:
        abort(500, description="Błąd w parsowaniu pliku styles.json.")

@app.route('/api/style/<path:library_path>', methods=['GET'])
def get_style_details(library_path):
    """Parsuje konkretny plik .ctb i zwraca jego zawartość jako JSON."""
    full_ctb_path = os.path.join(STYLES_DIR, library_path.replace("/", os.sep))
    if not os.path.exists(full_ctb_path):
        abort(404, description=f"Plik .ctb nie istnieje: {library_path}")

    parsed_data = parse_ctb_file(full_ctb_path)
    if "error" in parsed_data:
        abort(500, description=parsed_data['error'])

    return jsonify(parsed_data)

@app.route('/api/raw-style/<path:library_path>')
def get_raw_style(library_path):
    """Dekoduje plik .ctb i zwraca jego surową zawartość tekstową."""
    full_ctb_path = os.path.join(STYLES_DIR, library_path.replace("/", os.sep))
    if not os.path.exists(full_ctb_path):
        abort(404, description=f"Plik .ctb nie istnieje: {library_path}")

    try:
        decompressed_bytes = decompress_ctb(full_ctb_path)
        raw_text = decompressed_bytes.decode('cp1250', errors='replace')
        return Response(raw_text, mimetype='text/plain')
    except Exception as e:
        abort(500, description=f"Błąd podczas dekompresji pliku: {str(e)}")


@app.route('/api/download/<path:library_path>')
def download_file(library_path):
    """Bezpiecznie udostępnia plik do pobrania."""
    directory = os.path.join(STYLES_DIR, os.path.dirname(library_path))
    filename = os.path.basename(library_path)
    try:
        return send_from_directory(directory, filename, as_attachment=True)
    except FileNotFoundError:
        abort(404)

# --- Uruchomienie Serwera ---

if __name__ == '__main__':
    class Api:
        def get_api_url(self):
            # Expose the server's URL to the Javascript layer
            return webview.windows[0].real_url

    api = Api()

    # Umożliwienie pobierania plików
    webview.settings['ALLOW_DOWNLOADS'] = True

    window = webview.create_window(
        'Przeglądarka stylów CTB',
        app,
        js_api=api,
        width=1200,
        height=800,
        resizable=True
    )
    webview.start(debug=False)
